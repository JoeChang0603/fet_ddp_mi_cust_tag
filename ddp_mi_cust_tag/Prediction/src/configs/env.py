import json
from enum import Enum
from utilts.spark import get_dbutils

result = get_dbutils().notebook.run("../../utilts/uc_env_loader", 0, {})
uc_env = json.loads(result)

class UcEnv(str, Enum):
    """
    UC 環境設定列舉類別。

    屬性說明：
      domain                   — 系統網域名稱
      env                      — 執行環境 (dev, bst, prod)
      ml_bipt_group            — BIPT 群組名稱
      prod_catalog             — 正式 catalog
      others_catalog           — 其他 catalog
      ml_catalog               — 機器學習 catalog
      ml_catalog_w             — 機器學習寫入 catalog
      prod_catalog_w           — 正式寫入 catalog
      stagedb                  — stage 資料庫
      datadb                   — data 資料庫
      martdb                   — mart 資料庫
      tempdb                   — temp 資料庫
      tagdb                    — tag 資料庫
      oth_pmart                — 其他 pmart 資料庫
      oth_pdata                — 其他 pdata 資料庫
      mldb                     — 機器學習資料庫
      ml_tempdb                — 機器學習暫存資料庫
      mldb_w                   — 機器學習寫入資料庫
      ml_tempdb_w              — 機器學習暫存寫入資料庫
      martdb_w                 — mart 寫入資料庫
      datadb_w                 — data 寫入資料庫
      file_upstream_location   — 上游檔案儲存路徑
      file_downstream_location — 下游檔案儲存路徑
      nb_execute_export_file   — 匯出檔案之 notebook 執行路徑
    """

    # 基本設定參數
    domain                      = {
        "ml_develop_catalog": "STAGING",
        "ml_bst_catalog":     "STAGING",
        "ml_prod_catalog":    "PRODUCTION",
    }.get(uc_env.get("ml_catalog_w"), "STAGING")
    # 依 ml_catalog_w 決定執行環境，預設為 'prod'
    env                      = {
        "ml_develop_catalog": "dev",
        "ml_bst_catalog":     "bst",
        "ml_prod_catalog":    "prod",
    }.get(uc_env.get("ml_catalog_w"), "prod")
    ml_bipt_group            = uc_env["ml_bipt_group"]
    prod_catalog             = uc_env["prod_catalog"]
    others_catalog           = uc_env["others_catalog"]
    ml_catalog               = uc_env["ml_catalog"]
    ml_catalog_w             = uc_env["ml_catalog_w"]
    prod_catalog_w           = uc_env["prod_catalog_w"]
    stagedb                  = uc_env["stagedb"]
    datadb                   = uc_env["datadb"]
    martdb                   = uc_env["martdb"]
    tempdb                   = uc_env["tempdb"]
    tagdb                    = uc_env["tagdb"]
    oth_pmart                = uc_env["oth_pmart"]
    oth_pdata                = uc_env["oth_pdata"]
    mldb                     = uc_env["mldb"]
    ml_tempdb                = uc_env["ml_tempdb"]
    mldb_w                   = uc_env["mldb_w"]
    ml_tempdb_w              = uc_env["ml_tempdb_w"]
    martdb_w                 = uc_env["martdb_w"]
    datadb_w                 = uc_env["datadb_w"]
    file_upstream_location   = uc_env["fileUpstreamLocation"]
    file_downstream_location = uc_env["fileDownstreamLocation"]
    nb_execute_export_file   = uc_env["nb_execute_export_file"]

    def __str__(self) -> str:
        """
        返回列舉值的字串表示，方便直接在 f-string 中使用。
        """
        return self.value
