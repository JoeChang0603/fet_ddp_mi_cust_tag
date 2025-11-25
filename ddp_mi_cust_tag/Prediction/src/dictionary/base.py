import pyspark.sql.functions as F
import re
import pandas as pd
import json
from functools import reduce
from typing import List, Dict, Optional, Any, DefaultDict
from collections import defaultdict
from pyspark.sql import DataFrame
from pyspark.sql.functions import from_json, col, regexp_replace, lit, concat_ws, broadcast, isnan
from pyspark.sql.types import StructType, StructField, StringType, IntegerType

from configs.topics import Topics, TopicNumber
from configs.table_name import TableNames
from configs.date import Dates
from configs.env import UcEnv
from utilts.data_processing import (
    sql,
    sql_to_spark_df,
    sql_to_pandas_df,
    get_table_column_value,
    spark_df_build_filter_expr,
    pandas_df_to_spark_df,
    spark_df_to_delta_table,
    sql_to_temp_view
)
from utilts.data_check import DataCheck
from utilts.jinja2 import jinja2_client
from utilts.spark import create_spark_delta_session, get_dbutils
from utilts.logger import get_logger

logger = get_logger(__name__) 


class MiDictionary:
    """
    MI 字典處理類別：負責從爬蟲資料過濾、預測、標籤，
    並將結果寫入 Delta 表或暫存檢視。
    """
    
    def __init__(
        self, 
        dic_tag: str, 
        predict_threshold: float,
        txdate: str
    ):
        """
        初始化 MiDictionary。

        :param dic_tag:           詞典標籤（例如 'shopping'）
        :param predict_threshold: 預測分數閾值
        :param txdate:            執行日期
        """
        self.dic_tag =  dic_tag
        self.threshold = predict_threshold
        dates = json.loads(get_dbutils().notebook.run("../../utilts/date_loader", 0, {"txdate" : txdate}))
        self.dates =  Dates(**dates)

        self.tables = TableNames(year_month= self.dates.year_month, dic_tag= self.dic_tag)
        self.df = None
        self.jinja2 = jinja2_client()

        logger.info("MI %s字典 初始化 : dic_tag=%s, threshold=%.2f, txdate=%s", 
                    Topics[self.dic_tag], dic_tag, predict_threshold, txdate)
    
    def create_all_tables(self):
        """
        依序建立所有需要的 Delta 表（DDL），並設定 owner。
        """
        logger.info("開始建立所有目標表格")
        jobs = [
            # 人物貼標標籤表：瀏覽 DOMAIN 的 MI 標籤資料
            ("ddl/create_character_label_table.sql", {
                "table_name": self.tables.character_label_table.name,
                "table_comment": self.tables.character_label_table.comment
            }),
            # MI 標籤目錄表（模型專用）
            ("ddl/create_tag_ctlg_table.sql", {
                "table_name": self.tables.tag_ctlg_table.name,
                "table_comment": self.tables.tag_ctlg_table.comment
            }),
            # 字典Domain白名單對照表
            ("ddl/create_rf_mesh_domain_ref_table.sql", {
                "table_name": self.tables.tp_mesh_domain_ref.name,
                "table_comment": self.tables.tp_mesh_domain_ref.comment
            }),
            # URL貼標目錄表
            ("ddl/create_normal_label_table.sql", {
                "table_name": self.tables.normal_label_table.name,
                "table_comment": self.tables.normal_label_table.comment
            }),
            # 臨時URL貼標目錄表（階段性存放）
            ("ddl/create_temp_normal_label_table.sql", {
                "table_name": self.tables.tp_normal_label_table.name
            }),
            # MI 標籤目錄映射表
            ("ddl/create_rf_bu_target_table.sql", {
                "table_name": self.tables.rf_bu_target_table.name,
                "table_comment": self.tables.rf_bu_target_table.comment
            }),
            # 低分預測結果表
            ("ddl/create_low_score_table.sql", {
                "table_name": self.tables.low_score_table.name,
                "table_comment": self.tables.low_score_table.comment
            }),
            # 爬蟲成功結果表
            ("ddl/create_crawler_succ_table.sql", {
                "table_name": self.tables.mi_url_2xx_table.name,
                "table_comment": self.tables.mi_url_2xx_table.comment
            }),
            # 爬蟲 Client 錯誤結果表
            ("ddl/create_crawler_failed_table.sql", {
                "table_name": self.tables.mi_url_4xx_table.name,
                "table_comment": self.tables.mi_url_4xx_table.comment
            }),
            # 爬蟲 Server 錯誤結果表
            ("ddl/create_crawler_failed_table.sql", {
                "table_name": self.tables.mi_url_5xx_table.name,
                "table_comment": self.tables.mi_url_5xx_table.comment
            }),
            # 篩選後的 URL 臨時表
            ("ddl/create_tp_filter_urls.sql", {
                "table_name": self.tables.tp_filter_urls.name
            }),
            # 模型預測URL貼標結果臨時表
            ("ddl/create_model_tag_table.sql", {
                "table_name": self.tables.model_tag_table.name
            }),
            # 新預測 URL 臨時表
            ("ddl/create_tp_new_predicted_urls_table.sql", {
                "table_name": self.tables.tp_new_predicted_urls_table.name
            })
        ]

        set_owner_path = "dcl/set_owner.sql"
        for sql_path, ctx in jobs:
            logger.info("執行 %s", sql_path)
            sql (self.jinja2.get_template(sql_path).render(**ctx))
            logger.info("執行 %s", set_owner_path)
            sql(
                self.jinja2.get_template(set_owner_path).render(
                        table_name=ctx['table_name'],
                        owner = UcEnv.ml_bipt_group
                )
            )
        logger.info("所有表格建立完成")
    
    def build_tag_ctlg(
        self,
        tag_list: List[Dict[str, object]]
    ):
        """
        重建 MI 標籤目錄表與 RF_Bu 目標表內容。

        :param tag_list: 包含各層標籤資訊的列表
        :return: None
        """
        logger.info("開始重建標籤目錄與 RF_Bu 目標表")
        jobs = [
            ("dml/delete_by_single_column_value.sql", {
                "table_name": self.tables.tag_ctlg_table.name,
                "where_clause": f"mi_tag_ctlg1  = {TopicNumber[self.dic_tag]}",
            }),
            ("dml/insert_tag_ctlg_table.sql", {
                "target_table": self.tables.tag_ctlg_table.name,
                "dic_tag_num": TopicNumber[self.dic_tag],
                "mi_tags_data": tag_list,
            }),
            ("dml/delete_by_single_column_value.sql", {
                "table_name": self.tables.rf_bu_target_table.name,
                "where_clause": f"src_tbl_nm = 'mns_ml_217991_p_mi_tag_{self.dic_tag}'",
            }),
            ("dml/insert_rf_bu_target_table.sql", {
                "target_table": self.tables.rf_bu_target_table.name,
                "dic_tag": self.dic_tag,
                "dic_tag_num": TopicNumber[self.dic_tag],
                "last_level_column": "mi_tag_ctlg3",
                "source_table": self.tables.tag_ctlg_table.name,
            })
        ]

        for sql_path, ctx in jobs:
            sql (self.jinja2.get_template(sql_path).render(**ctx))
            logger.info("執行 %s", sql_path)
        logger.info("標籤目錄重建完成")
    
    def build_domain_whitelist(
        self,
        filter_clause: str
    ):
        """
        更新 MI 標籤Domain白名單內容。

        :param filter_clause: 各主題字典Filter條件
        :return: None
        """
        logger.info("開始更新MI Domain白名單目標表")
        jobs = [
            ("dml/merge_mesh_domain_ref.sql", {
                "target_table": self.tables.tp_mesh_domain_ref.name,
                "dic_tag": self.dic_tag,
                "source_table": self.tables.mi_mesh_domain_ref.name,
                "where_clause": filter_clause,
            })
        ]

        for sql_path, ctx in jobs:
            sql (self.jinja2.get_template(sql_path).render(**ctx))
            logger.info("執行 %s", sql_path)
        logger.info("MI Domain白名單更新完成")

    def fetch_filter_mi_brsw_data(
            self
    )  -> DataFrame:
        """
        以 Jinja2 渲染 SQL，抓取指定 end_date 的 MI 瀏覽資料；套用 (dic_tag, domain) 對照與 4xx/5xx/低分名單過濾。
        回傳 Spark DataFrame，並同步指派至 self.df。

        參數（取自 self 與全域常數）:
            - self.tables.mi_url_brwsr_table.name : 瀏覽來源表
            - self.tables.tp_mesh_domain_ref.name : 網域對照表（依 dic_tag + domain）
            - self.tables.mi_url_4xx_table.name   : 4xx 黑名單表
            - self.tables.mi_url_5xx_table.name   : 5xx 黑名單表
            - self.tables.low_score_table.name    : 人工標注/低分名單表
            - self.dic_tag                        : 標籤群組（用於 join 與過濾）
            - self.dates.last02txdate                  : 查詢日期（end_date）
            - self.jinja2                         : Jinja2 模板環境

        回傳:
            pyspark.sql.DataFrame
            欄位：imsi(k1), domain(org_domain→domain), weburl(url), brws_tm(end_time)
        """
        logger.info("開始抓取 MI 瀏覽資料 (end_date=%s)", self.dates.last02txdate)
        DataCheck().data_check_with_str_filter(
            table = self.tables.mi_url_brwsr_table.name,
            filter_column = "end_date",
            value = self.dates.last02txdate
        )
        DataCheck().data_check(
            table = self.tables.tp_mesh_domain_ref.name
        )
        sql_path = "dml/fetch_filter_mi_url_browse.sql"
        fetch_sql = self.jinja2.get_template(sql_path).render(
            mi_url_brwsr_table = self.tables.mi_url_brwsr_table.name,
            tp_mesh_domain_ref = self.tables.tp_mesh_domain_ref.name,
            dic_tag = self.dic_tag,
            end_date = self.dates.last02txdate,
            mi_url_4XX_table = self.tables.mi_url_4xx_table.name,
            mi_url_5XX_table = self.tables.mi_url_5xx_table.name,
            human_labeling_table = self.tables.low_score_table.name
        )
        logger.info("執行 :%s", sql_path)
        self.df = sql_to_spark_df(fetch_sql)

        return self.df
    
    def data_filter_by_whitelist(
        self, 
        filter_dict: Dict[str, Dict[str, Any]] ,
        df:  Optional[DataFrame] = None
    )  -> DataFrame:
        """
        根據提供的多組條件（白名單或黑名單）對 DataFrame 進行多層過濾。
        每組條件可指定欄位名稱、關鍵字清單、過濾方式（包含或排除)。
        所有過濾條件執行完畢後會統一 persist 並記錄最終筆數。

        :param filter_dict: 一個字典，格式如下：
                            {
                                "條件名稱": {
                                    "column": 欄位名稱 (str),
                                    "list": 關鍵字清單 (List[str]),
                                    "exclude": 是否為黑名單 (bool)
                                }
                            }
        :param df:          要處理的 Spark DataFrame；若為 None，則使用 self.df
        """
        df_w = self.df if df is None else df
        if not filter_dict:
            logger.info("filter_dict 為空，不做任何過濾")
            return df_w
        
        for item_name, item_config in filter_dict.items():
            col_name = item_config["column"]
            kw_list = item_config["list"]
            exclude = item_config["exclude"]
            match_type =  item_config["match_type"]

            expr = spark_df_build_filter_expr(col_name, kw_list, match_type)
            df_w = df_w.filter(~expr) if exclude else df_w.filter(expr)

        #df_w = df_w.persist()
        logger.info(f"完成所有過濾，筆數：{df_w.count():,}")

        if df is None:
            self.df = df_w
        return df_w
    
    def check_url(
        self,
        df:  Optional[DataFrame] = None
        )  -> DataFrame:
        """
        驗證並補全 URL：加入 http://，並標記 Valid/Invalid。
        """
        df_w = self.df if df is None else df
        logger.info("開始檢查並補全 URL")
        df_w = (
            df_w
            .withColumn(
                "crawl_weburl",
                F.when(~F.col("weburl").rlike(r"(?i)^https?://"),
                    F.concat(F.lit("http://"), F.col("weburl"))
                )
                .otherwise(F.col("weburl"))
            )
            .withColumn(
                "validity",
                F.when(F.expr("try_parse_url(crawl_weburl, 'HOST')").isNotNull(), F.lit("Valid"))
                .otherwise(F.lit("Invalid"))
            )
        )
        logger.info("完成檢查並補全 URL")
        self.df = df_w

        return df_w
    
    def filted_urls_processing(
            self,
            df:  Optional[DataFrame] = None
        ):
        """
        將過濾後的 URL 寫入暫存表，並顯示分布統計。
        """
        df_w = self.df if df is None else df

        spark_df_to_delta_table(
            df= df_w, 
            table_name= self.tables.tp_table_0100.name, 
            mode= "overwrite"
        )

        sql_path = "dml/insert_tp_filter_urls.sql"
        insert_sql = self.jinja2.get_template(sql_path).render(
            target_table = self.tables.tp_filter_urls.name,
            txdate = self.dates.txdate,
            temp_table  = self.tables.tp_table_0100.name,
            normal_label_table = self.tables.normal_label_table.name,
            rf_bu_target_table = self.tables.rf_bu_target_table.name
        )
        logger.info("執行 :%s", sql_path)
        sql(insert_sql)
  

        # 統計展示
        for title, tpl in [
            ("資料總筆數", "dml/fetch_count_tp_filter_urls.sql"),
            ("貼標狀況分布", "dml/fetch_count_tp_filter_urls_group_by_status.sql")
        ]:
            logger.info("%s:", title)
            q = self.jinja2.get_template(tpl).render(
                tp_mi_url_table=self.tables.tp_filter_urls.name,
                txdate = self.dates.txdate
            )
            logger.info("執行 :%s", tpl)
            sql(q)
    
    def insert_labeling_data(self):
        """
        將已過濾的 URL 資料插入到人工標註表中。
        
        :return: None
        """
        logger.info("開始插入標註資料到 %s", self.tables.character_label_table.name)
        sql_path = "dml/insert_labeling_data.sql"
        insert_sql = self.jinja2.get_template(sql_path).render(
            character_label_table = self.tables.character_label_table.name,
            tp_mi_url_table  = self.tables.tp_filter_urls.name,
            txdate = self.dates.txdate
        )
        logger.info("執行 :%s", sql_path)
        sql(insert_sql)
        logger.info("標註資料插入完成")
    
    def generate_files_for_crawler(self):
        """
        產生給爬蟲使用的 URL 清單檔案，並呼叫 notebook 進行匯出。
        
        :return: None
        """
        logger.info("產生爬蟲匯出檔參數")
        sql_path = "dml/fetch_url_for_crawler.sql"
        fetch_sql = self.jinja2.get_template(sql_path).render(
            tp_mi_url_table  = self.tables.tp_filter_urls.name,
            txdate = self.dates.txdate
        )
        logger.info("執行 :%s", sql_path)
        source_filename = "mi_crawler_{topic_number}_{txdate1}".format(topic_number= TopicNumber[self.dic_tag], txdate1= self.dates.txdate1)

        data_para = {
            "exp_sql" : "%s"%(fetch_sql),
            "source_filename" : "%s"%(source_filename),
            "source_filename_extension" : "%s"%("csv"),
            "header" : "%s"%("true"),
            "file_path" : "%s"%("mi_cat"),
            "DOMAIN" : "%s"%(UcEnv.domain)
        }  
        logger.info("crawler 檔案參數：%s", data_para)
        get_dbutils().notebook.run(UcEnv.nb_execute_export_file, 9999, data_para) 
        logger.info("爬蟲 URL 文件已產生：%s.csv", source_filename)

    def get_cralwer_result(self):
        """
        讀取爬蟲成功結果 CSV，解析 JSON 結果，並依狀態碼寫入對應表格。
        """
        logger.info("開始讀取爬蟲結果")
        # 組成檔案名稱與完整路徑
        target_file_name = "succ_mi_crawler_{topic_number}_{txdate1}.csv".format(topic_number= TopicNumber[self.dic_tag], txdate1= self.dates.last01txdate1)
        path = "/Volumes/{ml_catalog_w}/ml_upstream/mi_cat/{dic_tag}/{target_file_name}".format(ml_catalog_w= "ml_develop_catalog" if UcEnv.ml_catalog_w == "ml_bst_catalog" else UcEnv.ml_catalog_w, dic_tag = self.dic_tag, target_file_name=target_file_name)
        logger.info("爬蟲結果路徑：%s", path)

        # 初始化帶 Delta Lake 支援的 SparkSession
        spark = create_spark_delta_session()
        # 定義要解析的 JSON schema
        json_schema = StructType([
            StructField("url", StringType(), True),
            StructField("status_code", IntegerType(), True),
            StructField("title", StringType(), True),
            StructField("body", StringType(), True),
            StructField("page_source", StringType(), True)
        ])
        # 讀取 CSV，展開 JSON，並過濾出有效 URL
        df = (spark.read
                     .option("multiLine", True)
                     .option("escape", "\"")
                     .csv(path, header=True)
                     .withColumn("parsed_result", from_json("result", json_schema))
                     .select("parsed_result.*")
                     .filter(col("url").isNotNull())
        )
        logger.info("解析完成，總共 %d 筆有效 URL", df.count())
        
        # 依狀態碼分別寫入各表
        jobs = [
            (self.tables.mi_url_4xx_table.name, 4),
            (self.tables.mi_url_5xx_table.name, 5),
            (self.tables.mi_url_2xx_table.name, 2),
        ]
        for table_name, code in jobs:
            # 刪除今日既有資料
            sql_path = "dml/delete_by_single_column_value.sql"
            delete_sql = self.jinja2.get_template(sql_path).render(
                table_name=table_name,
                where_clause=f"data_dt = '{self.dates.last01txdate}'" if code != 2 else ""
            )
            logger.info("執行 :%s\n 執行刪除舊資料 SQL (%dxx):", sql_path, code)
            sql(delete_sql)

            # 6.2 過濾並重整欄位
            subset = df.filter((col("status_code") / 100).cast("int") == code)
            if code == 2:
                out_df = subset.selectExpr(
                    "url AS url",
                    "CAST(status_code AS BIGINT) AS status_code",
                    "title AS prod_title",
                    "body AS content",
                    f"'{self.dates.last01txdate}' AS etl_date"
                )
            else:
                sql_path = "dml/fetch_tp_filter_urls.sql"
                fetch_sql = self.jinja2.get_template(sql_path).render(
                    tp_mi_url_table  = self.tables.tp_filter_urls.name,
                    txdate = self.dates.last01txdate
                )
                orig_url_df = sql_to_spark_df(fetch_sql)
                subset = subset.join(
                    orig_url_df,
                    on=subset.url == orig_url_df.crawl_weburl,
                    how="inner"
                )
                out_df = subset.selectExpr(
                    "domain       AS domain",
                    "weburl               AS weburl",
                    "CAST(status_code AS STRING) AS crawler_resp_stat_cde",
                    f"'{self.dic_tag}' AS mi_tag_grp",
                    f"data_dt AS data_dt"
                ).distinct()
                
            # 寫入 Delta 表
            count = out_df.count()
            out_df.write.format("delta").mode("append").saveAsTable(table_name)
            logger.info("已將 %d 筆 %dxx 資料寫入 %s", count, code, table_name)
    
    def load_categories(
        self,
        tag_ctlg: List[Dict[str, Any]],
        level: int,
        ctlg_column: str
    ):
        """
        依指定層級篩選目錄標籤。

        :param tag_ctlg:   標籤目錄列表
        :param level:      想要的層級編號
        :param ctlg_column:欄位名稱
        :return:           符合層級的標籤值列表
        """
        logger.info("載入層級 %d 標籤，欄位 %s", level, ctlg_column)
        return [
            ctlg[ctlg_column]
            for ctlg in tag_ctlg
            if ctlg['lvl'] == level
        ]

    def nlp_predict(
        self,
        config: object,
        categories: List,
        dns_tag: DefaultDict[str, List[str]] = defaultdict(list),
        df:  Optional[DataFrame] = None
        ):
        """
        對 URL 內容進行 NLP 分類預測，並將高於閾值結果寫入 model_tag_table，
        回傳低於閾值的 Spark DataFrame。

        :param config:     模型設定物件，需包含 exp_path、model_name、token_length、run_id、level
        :param categories: 分類標籤列表
        :param df:         可選的 Spark DataFrame；若 None 則從 succ_urls 重新讀取
        :return:           Spark DataFrame，僅含預測分數低於 threshold 的資料
        """
        logger.info("開始 Level %d NLP 預測，閾值 = %.2f", config.level, self.threshold)
        # 準備資料表
        df_w = self.df if df is None else df
        
        # 檢查資料框完整性
        required_cols = {"title", "content"}
        if df_w is None or not required_cols.issubset(df_w.columns):
            logger.warning("資料框不完整，重新讀取 succ_urls")
            query = self.jinja2.get_template("dml/fetch_succ_urls.sql").render(
                source_table = self.tables.mi_url_2xx_table.name,
                txdate1 = self.dates.last01txdate,
            )
            df_w = sql_to_pandas_df(query)

        # 載入模型
        from nlp.xlmroberta import XlmRoberta
        from nlp.jieba import extract_and_filter_keywords
        model = XlmRoberta(
            experiment_path= config.exp_path, 
            uc_db= UcEnv.mldb_w, 
            model_name= config.model_name, 
            token_max_length= config.token_length
        )
        model.run_id = config.run_id
        logger.info("Loading Level %d Model: %s", config.level, model.run_id)

        model.model_loading(
            model_type = "nlp",
            model_name = config.model_name,
        )

        # 進行預測並擷取關鍵字
        predicted_categories = []
        predicted_scores = []
        extracted_keywords =[]

        for i in range(len(df_w)):
            text = df_w['title'].iloc[i] + " " + df_w['content'].iloc[i]

            probs, predicted_class, predicted_score = model.predict(text)
            predicted_label = categories[predicted_class]
            predicted_categories.append(predicted_label)
            predicted_scores.append(predicted_score)

            # 提取關鍵字
            extracted_keywords.append(extract_and_filter_keywords(text = text, topK = 10))
        logger.debug("完成 %d 筆資料之預測與關鍵字擷取", len(df_w))
        
        # 組成 pandas DataFrame 再轉 Spark
        df_info = {
            'predicted_label': predicted_categories,
            'predicted_scores': predicted_scores,
            'label': df_w['label'],
            'title': df_w['title'],
            'content': df_w['content'],
            'prod_url': df_w['prod_url'],
            'model_nm': [config.model_name] * len(df_w),
            'web': df_w['web'],
            'key_word': extracted_keywords,
            'level': [str(config.level)] * len(df_w)
        }
        df_w = pd.DataFrame(df_info)
        web = df_w["web"].unique()[0]
        level_type = df_w["level"].unique()[0]
        df_w['predicted_label'] = df_w['predicted_label'].astype(str)

        if dns_tag:
            logger.info("DNS Tagging Start")
            sql_path = "dml/fetch_tp_filter_urls.sql"
            fetch_sql = self.jinja2.get_template(sql_path).render(
                tp_mi_url_table  = self.tables.tp_filter_urls.name,
                txdate = self.dates.last01txdate
            )
            domain_df = sql_to_pandas_df(fetch_sql)

            df_w = df_w.merge(domain_df[["weburl", "domain"]],
                            left_on = "prod_url",
                            right_on = "weburl",
                            how = "inner")

            df_w["predicted_label"] = df_w["domain"].map(
                lambda d: str(dns_tag.get(d, [None])[0])
            )
            df_w.loc[df_w["domain"].isin(dns_tag.keys()), "predicted_scores"] = 1.0

            df_w = df_w.drop(["domain", "weburl"], axis=1)

        df_w = pandas_df_to_spark_df(df_w)
        logger.debug("轉換為 Spark DataFrame，共 %d 筆", df_w.count())

        # 清理預測結果表，再寫入高於閾值資料
        query = self.jinja2.get_template("dml/delete_by_single_column_value.sql").render(
            table_name = self.tables.model_tag_table.name,
            where_clause = f"level = {config.level}",
        )
        sql(query)
        high_df  = df_w.filter((col("predicted_scores") >= self.threshold) &
                        (col("web") == f"{self.dates.last01txdate}_predict"))
        logger.info("寫入 %d 筆高於閾值之預測結果到 %s",
                    high_df .count(), self.tables.model_tag_table.name)
        spark_df_to_delta_table(
            df = high_df ,
            table_name = self.tables.model_tag_table.name,
            mode = "append"
        )

        # 回傳低於閾值資料
        low_df = df_w.filter((col("predicted_scores") < self.threshold) &
                    (col("web") == f"{self.dates.last01txdate}_predict"))
        logger.info("預測分數低於閾值資料共 %d 筆", low_df.count())
        low_df.createOrReplaceTempView("temp_view")
        logger.info("註冊臨時檢視 temp_view")
        low_score_urls = [row.prod_url for row in low_df.select("prod_url").distinct().collect()]
        if low_score_urls:
            jobs = [
                ("dml/delete_low_score_table.sql", {
                    "target_table": self.tables.low_score_table.name,
                    "txdate1": self.dates.last01txdate,
                    "prod_urls": low_score_urls
                }),
                ("dml/insert_low_score_table.sql", {
                    "target_table": self.tables.low_score_table.name,
                    "dic_tag": self.dic_tag,
                    "tp_mi_url_table": self.tables.tp_filter_urls.name,
                    "txdate": self.dates.last01txdate,
                    "source_table": "temp_view"
                })
            ]
            for sql_path, ctx in jobs:
                rendered = self.jinja2.get_template(sql_path).render(**ctx)
                logger.info("執行 %s:", sql_path)
                sql(rendered)
        else:
            logger.info("無低預測分數網址")
        
 
        self.df = df_w.join(
                high_df.select("prod_url"),  
                on="prod_url",
                how="left_anti"
            ).toPandas()

        return self.df
    
    async def llama_predict(
        self,
        model: str,
        system_prompt: str,
        prompt: str,
        df:  Optional[DataFrame] = None
    ):
        logger.info("開始 LLAMA3 預測，使用模型 = {}".format(model))
        # 準備資料表
        df_w = self.df if df is None else df
        
        # 檢查資料框完整性
        required_cols = {"title", "content"}
        if df_w is None or not required_cols.issubset(df_w.columns):
            logger.debug("資料框不完整，重新讀取 succ_urls")
            query = self.jinja2.get_template("dml/fetch_succ_urls.sql").render(
                source_table = self.tables.mi_url_2xx_table.name,
                txdate1 = self.dates.last01txdate,
            )
            df_w = sql_to_pandas_df(query)
        
        # 取得mi_tag對照表
        query = self.jinja2.get_template("dml/fetch_mi_tag_ctlg.sql").render(
                rf_bu_target_table = self.tables.rf_bu_target_table.name,
                dic_tag = self.dic_tag,
            )
        ref_mi_tag_ctlg_df = sql_to_pandas_df(query)
        

        #開始模型預測
        from nlp.llama import Llama3
        from databricks.sdk import WorkspaceClient

        try:
            host = WorkspaceClient().config.host
        except Exception:
            host = "https://southeastasia.azuredatabricks.net"
        api_key = get_dbutils().notebook.entry_point.getDbutils().notebook().getContext().apiToken().get()
        
        model = Llama3(
            host = host,
            api_key = api_key,
            model= model,
            system_prompt = system_prompt,
        )

        prompts = [
            f"{prompt}\n標題: {row['title']}\n內容: {row['content']}"
            for _, row in df_w.iterrows()
        ]
        
        result = await model.run_in_batches(prompts, delay = 3)
        # Merge預測結果
        df_w['predict'] = [msg.content for msg in result]
        # Mapping字典貼標
        df_w = df_w.merge(ref_mi_tag_ctlg_df, left_on = "predict", right_on= "mi_tag_ctlg_nm", how="left")
        df_w = df_w.where(pd.notna(df_w), None)

        # 關鍵字提取
        from nlp.jieba import extract_and_filter_keywords
        extracted_keywords =[]
        for i in range(len(df_w)):
                text = df_w['title'].iloc[i] + " " + df_w['content'].iloc[i]
                extracted_keywords.append(extract_and_filter_keywords(text = text, topK = 10))

        df_info = {
            'predicted_label': df_w['mi_tag_ctlg'],
            'predicted_scores': 0.8,
            'label': df_w['mi_tag_ctlg'],
            'title': df_w['title'],
            'content': df_w['content'],
            'prod_url': df_w['prod_url'],
            'model_nm': f"mi_{self.dic_tag}_model",
            'web': f"{self.dates.last01txdate}_predict",
            'key_word': extracted_keywords,
            'level': df_w['mi_tag_ctlg_lvl']
        }
        df_w = pd.DataFrame(df_info)
        df_w["predicted_label"] = df_w["predicted_label"].astype(str)
        df_w["label"] = df_w["label"].astype(str)

        df_w = pandas_df_to_spark_df(df_w)
        logger.debug("轉換為 Spark DataFrame，共 %d 筆", df_w.count())

         # 清理預測結果表，再寫入高於閾值資料
        query = self.jinja2.get_template("dml/delete_by_single_column_value.sql").render(
            table_name = self.tables.model_tag_table.name,
        )
        sql(query)
        high_df  = df_w.filter(~isnan(col("predicted_label")) &
                        (col("web") == f"{self.dates.last01txdate}_predict"))
        logger.info("寫入 %d 筆高於閾值之預測結果到 %s",
                    high_df .count(), self.tables.model_tag_table.name)
        spark_df_to_delta_table(
            df = high_df ,
            table_name = self.tables.model_tag_table.name,
            mode = "append"
        )

        # 回傳低於閾值資料
        low_df = df_w.filter(isnan(col("predicted_label")) &
                    (col("web") == f"{self.dates.last01txdate}_predict"))
        logger.info("預測分數低於閾值資料共 %d 筆", low_df.count())
        low_df.createOrReplaceTempView("temp_view")
        logger.info("註冊臨時檢視 temp_view")
        low_score_urls = [row.prod_url for row in low_df.select("prod_url").distinct().collect()]
        if low_score_urls:
            jobs = [
                ("dml/delete_low_score_table.sql", {
                    "target_table": self.tables.low_score_table.name,
                    "txdate1": self.dates.last01txdate,
                    "prod_urls": low_score_urls
                }),
                ("dml/insert_low_score_table.sql", {
                    "target_table": self.tables.low_score_table.name,
                    "dic_tag": self.dic_tag,
                    "tp_mi_url_table": self.tables.tp_filter_urls.name,
                    "txdate": self.dates.last01txdate,
                    "source_table": "temp_view"
                })
            ]
            for sql_path, ctx in jobs:
                rendered = self.jinja2.get_template(sql_path).render(**ctx)
                logger.info("執行 %s:", sql_path)
                sql(rendered)
        else:
            logger.info("無低預測分數網址")
        
 
        self.df = df_w.join(
                high_df.select("prod_url"),  
                on="prod_url",
                how="left_anti"
            ).toPandas()

        return low_df
    
    def dispatch_predicted_urls(
        self
    ):
        """
        清理並插入最新預測結果到 low_score_table 與 tp_new_predicted_urls 表，
        隨後更新 normal_label_table。

        :param df: 可選的 Spark DataFrame；若 None 則使用 self.df
        :return: None
        """
        logger.info("開始分派預測 URL")

        jobs = [
            ("dml/delete_by_single_column_value.sql", {
                "table_name": self.tables.tp_new_predicted_urls_table.name,
                "where_clause": f"web = '{self.dates.last01txdate}_predict'",
            }),
            ("dml/insert_tp_new_predicted_urls_table.sql", {
                "target_table": self.tables.tp_new_predicted_urls_table.name,
                "mi_url_2XX_table": self.tables.mi_url_2xx_table.name,
                "model_tag_table": self.tables.model_tag_table.name,
                "score_threshold": self.threshold,
                "txdate": self.dates.last01txdate,
            }),
            ("dml/update_tp_new_predicted_urls_table.sql", {
                "target_table": self.tables.tp_new_predicted_urls_table.name,
                "predicted_label": TopicNumber[self.dic_tag],
                "predicted_scores": "0.9",
                "dic_tag": self.dic_tag,
                "txdate": self.dates.last01txdate,
            }),
            ("dml/delete_by_single_column_value.sql", {
                "table_name": self.tables.tp_normal_label_table.name,
            }),
            ("dml/insert_tp_normal_label_table.sql", {
                "target_table": self.tables.tp_normal_label_table.name,
                "txdate": self.dates.last01txdate,
                "source_table": self.tables.tp_new_predicted_urls_table.name,
                "threshold": self.threshold,
                #"txdate1": Dates.last01txdate1,
            }),
            ("dml/delete_by_single_column_value.sql", {
                "table_name": self.tables.normal_label_table.name,
                "where_clause": f"data_dt = '{self.dates.last01txdate}'",
            }),
            ("dml/insert_normal_label_table.sql", {
                "target_table": self.tables.normal_label_table.name,
                "source_table": self.tables.tp_normal_label_table.name,
                "txdate": self.dates.last01txdate,
            })
        ]

        for sql_path, ctx in jobs:
            rendered = self.jinja2.get_template(sql_path).render(**ctx)
            logger.info("執行 %s:", sql_path)
            sql(rendered)
        
        logger.info("預測 URL 分派完成")

    def insert_2nd_labeling_data(self):
        """
        對尚未標註的 URL 進行第二輪插入到 character_label_table。
        
        :return: None
        """
        logger.info("開始第二輪標註資料插入")
        sql_path = "dml/fetch_unlabled_urls.sql"
        fetch_sql = self.jinja2.get_template(sql_path).render(
            tp_filter_urls  = self.tables.tp_filter_urls.name,
            txdate = self.dates.last01txdate,
            normal_label_table = self.tables.normal_label_table.name,
            rf_bu_target_table = self.tables.rf_bu_target_table.name,
        )
        logger.info("執行 %s:", sql_path)
        sql_to_temp_view(fetch_sql, "temp_view")
        logger.info("已註冊 temp_view")

        sql_path = "dml/insert_labeling_data.sql"
        insert_sql = self.jinja2.get_template(sql_path).render(
            character_label_table = self.tables.character_label_table.name,
            tp_mi_url_table  = "temp_view",
            txdate = self.dates.last01txdate
        )
        logger.info("執行 %s:", sql_path)
        sql(insert_sql)

        sql_path = "dml/insert_dns_data.sql"
        insert_sql = self.jinja2.get_template(sql_path).render(
            character_label_table = self.tables.character_label_table.name,
            tp_filter_urls  = self.tables.tp_filter_urls.name,
            #mi_url_brwsr_table = self.tables.mi_url_brwsr_table.name,
            tp_mesh_domain_ref = self.tables.tp_mesh_domain_ref.name,
            dic_tag = self.dic_tag,
            dic_number = TopicNumber[self.dic_tag],
            end_date = self.dates.last03txdate,
            txdate = self.dates.last01txdate
        )
        logger.info("執行 %s:", sql_path)
        sql(insert_sql)

        sql_path = "dml/merge_dns_data.sql"
        insert_sql = self.jinja2.get_template(sql_path).render(
            character_label_table = self.tables.character_label_table.name,
            tp_filter_urls  = self.tables.tp_filter_urls.name,
            mi_url_4xx_table = self.tables.mi_url_4xx_table.name,
            mi_url_5xx_table = self.tables.mi_url_5xx_table.name,
            tp_mesh_domain_ref = self.tables.tp_mesh_domain_ref.name,
            dic_tag = self.dic_tag,
            dic_number = TopicNumber[self.dic_tag],
            end_date = self.dates.last03txdate,
            txdate = self.dates.last01txdate
        )
        logger.info("執行 %s:", sql_path)
        sql(insert_sql)

        logger.info("第二輪標註資料插入完成")









        


    