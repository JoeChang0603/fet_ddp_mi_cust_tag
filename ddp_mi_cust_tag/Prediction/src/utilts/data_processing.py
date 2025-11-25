import pandas as pd
import pyspark.sql.functions as F
import re
from functools import reduce
from pyspark.sql.column import Column
from pyspark.sql.functions import col
from pyspark.sql import DataFrame
from typing import List, Optional, Union, Literal
from operator import or_ as OR
from .spark import create_spark_session
from .logger import get_logger

spark = create_spark_session()
logger = get_logger(__name__)

def sql(query: str):
    """
    執行一段 Spark SQL 查詢，並在日誌中記錄查詢語句及預覽結果。
    """
    logger.info("執行 SQL：\n%s", query.lstrip())
    result = spark.sql(query)
    result.show()
    return result

def sql_to_pandas_df(query: str) -> pd.DataFrame:
    """
    執行一段 Spark SQL 查詢，顯示查詢結果，並回傳 Pandas DataFrame。
    """
    # 因 sql() 已 show()，這裡直接轉換
    df = sql(query).toPandas()
    logger.debug("已將 Spark DataFrame 轉為 Pandas DataFrame，共 %d 筆資料", len(df))
    return df

def sql_to_spark_df(query: str) -> DataFrame:
    """
    執行一段 Spark SQL 查詢，顯示查詢結果，並回傳 Spark DataFrame。
    """
    df = sql(query)
    #logger.debug("已執行 Spark SQL 查詢，返回 Spark DataFrame，共 %d 筆資料", df.count())
    return df

def sql_to_temp_view(
    query: str, 
    view_name: str
):
    """
    執行 SQL 查詢，並將結果註冊為暫存檢視表（Temp View）。
    """
    df = sql_to_spark_df(query)
    df.createOrReplaceTempView(view_name)
    logger.info("已註冊暫存檢視表 '%s'", view_name)

def pandas_df_to_spark_df(df: pd.DataFrame) -> DataFrame:
    """
    將 Pandas DataFrame 轉換為 Spark DataFrame。
    """
    sdf = spark.createDataFrame(df)
    #logger.debug("已將 Pandas DataFrame 轉為 Spark DataFrame，共 %d 筆資料", sdf.count())
    return sdf

def spark_df_to_pandas_df(df: DataFrame) -> pd.DataFrame:
    """
    將 Spark DataFrame 轉換為 Pandas DataFrame。
    """
    pdf = df.toPandas()
    logger.debug("已將 Spark DataFrame 轉為 Pandas DataFrame，共 %d 筆資料", len(pdf))
    return pdf

def spark_df_to_delta_table(
    df: DataFrame, 
    table_name: str, 
    mode: str = "append"
):
    """
    將 Spark DataFrame 寫入 Delta 表格。
    """
    df.write.format("delta").mode(mode).saveAsTable(table_name)
    logger.info("%s 資料寫入 Delta 表 %s 成功", mode.capitalize(), table_name)

def spark_df_build_filter_expr(
    col_name: str, 
    kw_list: List[str],
    match_type: Literal["contains", "equals", "endswith", "rlike"] = "contains",
    chunk: int = 512,
) -> Column:
    """
    根據條件清單建立 OR 條件的 filter 表達式。

    :param col_name: 欄位名稱
    :param kw_list: 關鍵字清單
    :param match_type: 比對類型：contains / equals / endswith / rlike
    :return: Spark Column filter 條件
    """
    if not kw_list:
        return lit(False)

    c = col(col_name)
    
    def _pat_contains(k: str) -> str:
        # 若是副檔名（以 '.' 起），做成路徑/參數值兩種匹配
        if k.startswith('.'):
            ext = re.escape(k.lstrip('.').lower())
            # path 分支：/something.ext 後接結尾或 ?/#（不誤中網域）
            path_branch  = rf"(?:^|/)[^/?#]+\.(?:{ext})(?=$|[?#])"
            # query 值分支：?key=something.ext 或 &key=something.ext
            query_branch = rf"[?&][^=#&]*=[^/?#&]+\.(?:{ext})(?=$|[&#])"
            return rf"(?:{path_branch}|{query_branch})"
        # 一般 substring：escape 後交給外層 (?i)
        return re.escape(k)

    def _pat_endswith(k: str) -> str:
        if k.startswith('.'):
            ext = re.escape(k.lstrip('.').lower())
            return rf"(?:^|/)[^/?#]+\.(?:{ext})(?=$|[?#])"
        return re.escape(k) + r"$"

    exprs: List[Column] = []

    if match_type == "equals":
        lowered = [k.lower() for k in kw_list]
        for i in range(0, len(lowered), 10_000):
            exprs.append(lower(c).isin(lowered[i:i+10_000]))

    elif match_type == "contains":
        for i in range(0, len(kw_list), chunk):
            patterns = [_pat_contains(k) for k in kw_list[i:i+chunk]]
            exprs.append(c.rlike("(?i)(?:" + "|".join(patterns) + ")"))

    elif match_type == "endswith":
        for i in range(0, len(kw_list), chunk):
            patterns = [_pat_endswith(k) for k in kw_list[i:i+chunk]]
            exprs.append(c.rlike("(?i)(?:" + "|".join(patterns) + ")"))

    elif match_type == "rlike":
        # 原生正則，直接加 (?i) 做大小寫不敏感
        for i in range(0, len(kw_list), chunk):
            patterns = [f"(?:{p})" for p in kw_list[i:i+chunk]]
            exprs.append(c.rlike("(?i)(?:" + "|".join(patterns) + ")"))
    else:
        raise ValueError(f"Unsupported match_type: {match_type}")

    return reduce(OR, exprs)

def get_table_column_value(
    tables: List[str], 
    select_columns: List[str],
) -> DataFrame:
    """
    從多個 Delta 表中選取指定欄位並合併（union），回傳包含目標欄位的 Spark DataFrame。

    :param tables: 欲處理的表名列表（List[str]）
    :param select_columns: 欲選取的欄位名稱列表（List[str]）
    :return: union 後的 DataFrame，僅包含 select_columns 欄位
    """
    df_list = []

    for t in tables:
        logger.info("讀取表 %s，選取欄位 %s", t, select_columns)
        df_list.append(spark.table(t).select(*select_columns))

    # 將多個 DataFrame union 成一個
    df = reduce(lambda x, y: x.union(y), df_list)
    logger.info("完成 union %d 張表", len(tables))

    return df
    