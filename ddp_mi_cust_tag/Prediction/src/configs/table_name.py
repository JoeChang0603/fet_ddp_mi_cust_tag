from .env import UcEnv
from dataclasses import dataclass
from typing import Optional
from configs.topics import Topics

@dataclass(frozen=True)
class TableInfo:
    """
    表格資訊封裝：包含表格名稱與可選的註解說明。
    """
    name: str              # 完整的資料表名稱（含 schema）
    comment: Optional[str] = None  # 資料表註解（可為 None）

class TableNames:
    """
    根據指定的 year_month 與 dic_tag，自動初始化各類資料表名稱與註解。

    :param year_month: 6 位數字字串，格式為 'YYYYMM'，表示資料年月。
    :param dic_tag:    字典標籤字串，不可為空，用於拼接不同主題的表名。
    """
    def __init__(self, year_month: str, dic_tag: str):
        # 參數檢查：year_month 必須為 6 位純數字
        if not (isinstance(year_month, str) and len(year_month) == 6 and year_month.isdigit()):
            raise ValueError(f"year_month 必須為 'YYYYMM' 格式，收到：{year_month!r}")
        # 參數檢查：dic_tag 不能為空
        if not (isinstance(dic_tag, str) and dic_tag.strip()):
            raise ValueError(f"dic_tag 不能為空字串，收到：{dic_tag!r}")

        self.year_month = year_month
        self.dic_tag = dic_tag

        # 用戶瀏覽紀錄表（來源資料）
        self.mi_url_brwsr_table = TableInfo(
            name=f"{UcEnv.datadb}.srv_usg_mi_k1_domain_brwsr_{self.year_month}"
        )
        # MI Domain記錄表（來源資料）
        self.mi_mesh_domain_ref = TableInfo(
            name=f"{UcEnv.oth_pdata}.mesh_domain_ref"
        )
        # 字典Domain白名單對照表
        self.tp_mesh_domain_ref = TableInfo(
            name=f"{UcEnv.ml_tempdb_w}.mesh_domain_ref",
            comment="MI字典Domain白名單對照表"
        )
        # 人物貼標標籤表：瀏覽 DOMAIN 的 MI 標籤資料
        self.character_label_table = TableInfo(
            name=f"{UcEnv.mldb_w}.srv_usg_mi_k1_domain_brwsr_mi_tag_{self.dic_tag}",
            comment=f"用戶瀏覽 DOMAIN MI 標籤資料 - {Topics[self.dic_tag]} 主題"
        )
        # MI 標籤目錄表（模型專用）
        self.tag_ctlg_table = TableInfo(
            name=f"{UcEnv.mldb_w}.mns_ml_217991_f_mi_tag_ctlg",
            comment="MI 標籤目錄 (模型專用)"
        )
        # URL貼標目錄表
        self.normal_label_table = TableInfo(
            name=f"{UcEnv.mldb_w}.mns_ml_217991_p_mi_tag_{self.dic_tag}",
            comment=f"MI 標籤 {Topics[self.dic_tag]} 主題預測資料"
        )
        # 臨時URL貼標目錄表（階段性存放）
        self.tp_normal_label_table = TableInfo(
            name=f"{UcEnv.ml_tempdb_w}.tp_mns_ml_217991_p_mi_tag_{self.dic_tag}_9999"
        )
        # MI 標籤目錄映射表
        self.rf_bu_target_table = TableInfo(
            name=f"{UcEnv.mldb_w}.mns_ml_ref_mi_tag_ctlg",
            comment="MI 標籤目錄"
        )
        # 低分預測結果表
        self.low_score_table = TableInfo(
            name=f"{UcEnv.mldb_w}.mns_ml_217991_p_mi_tag_low_score",
            comment="MI 標籤各主題低預測分數資料"
        )
        # 爬蟲成功結果表
        self.mi_url_2xx_table = TableInfo(
            name=f"{UcEnv.ml_tempdb_w}.tp_mi_url_{self.dic_tag}_crawler_success",
            comment=f"MI DOMAIN {Topics[self.dic_tag]}爬蟲成功資料"
        )
        # 爬蟲 Client 錯誤結果表
        self.mi_url_4xx_table = TableInfo(
            name=f"{UcEnv.mldb_w}.srv_usg_mi_domain_crawler_clt_err",
            comment="MI DOMAIN 爬蟲 Client 端錯誤資料"
        )
        # 爬蟲 Server 錯誤結果表
        self.mi_url_5xx_table = TableInfo(
            name=f"{UcEnv.mldb_w}.srv_usg_mi_domain_crawler_srv_err",
            comment="MI DOMAIN 爬蟲 Server 端錯誤資料"
        )
        # 篩選後的 URL 臨時表
        self.tp_filter_urls = TableInfo(
            name=f"{UcEnv.ml_tempdb_w}.tp_mi_url_{self.dic_tag}"
        )
        # 模型預測URL貼標結果臨時表
        self.model_tag_table = TableInfo(
            name=f"{UcEnv.ml_tempdb_w}.tp_mi_target_brwsr_log_{self.dic_tag}"
        )
        # 新預測 URL 臨時表
        self.tp_new_predicted_urls_table = TableInfo(
            name=f"{UcEnv.ml_tempdb_w}.tp_mi_{self.dic_tag}_label_prediction_9999"
        )

        # 字典臨時表0100
        self.tp_table_0100 = TableInfo(
            name=f"{UcEnv.ml_tempdb_w}.tp_{self.dic_tag}_0100"
        )