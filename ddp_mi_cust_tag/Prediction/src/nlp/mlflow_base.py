import mlflow
from mlflow import pyfunc
from mlflow.models.signature import infer_signature
from utilts.logger import get_logger

logger = get_logger(__name__)

class MlflowBase:
    """
    主要用於管理與操作 MLflow 實驗、註冊模型到 Databricks Unity Catalog (UC)，
    並提供載入模型與查詢等功能的基礎類別。

    屬性：
      exp_path (str)          — MLflow 實驗路徑
      client (MlflowClient)   — MLflow 追蹤客戶端
      uc_db (str)             — Unity Catalog 資料庫定位
      model_name (str)        — 簡短模型名稱
      uc_model_name (str)     — UC 中的完整模型註冊名稱
      experiment_id (str)     — 取得或建立的實驗 ID
      run_id (str)            — 本次 run 的唯一 ID
      loaded_model (object)   — 載入之模型實例
    """

    def __init__(
        self,
        experiment_path: str,
        uc_db: str,
        model_name: str
    ):
        """
        初始化 MlflowBase 類別。

        :param experiment_path: MLflow 實驗名稱或路徑
        :param uc_db:           Unity Catalog DB 全名 (catalog.db)
        :param model_name:      模型名稱，UC 註冊時會加上前綴
        :return:                None
        """
        self.exp_path = experiment_path
        self.client = mlflow.tracking.MlflowClient()
        self.uc_db = uc_db
        self.model_name = model_name
        self.uc_model_name = f"{self.uc_db}.mns_ml_217991_m_{self.model_name}"
        self.experiment_id = None
        self.run_id = None
        self.loaded_model = None

        # 設定並取得 Experiment
        experiment_name = f"{self.exp_path}/{self.model_name}"
        experiment = mlflow.get_experiment_by_name(experiment_name)
        if experiment is None:
            try:
                self.experiment_id = mlflow.create_experiment(experiment_name)
                logger.info("已建立新 Experiment：%s (ID=%s)", experiment_name, self.experiment_id)
            except Exception:
                # 若已被其他執行緒建立，改為取回
                experiment = mlflow.get_experiment_by_name(experiment_name)
                self.experiment_id = experiment.experiment_id
                logger.warning("Experiment 已存在，使用現有 ID：%s", self.experiment_id)
        else:
            self.experiment_id = experiment.experiment_id
            logger.info("找到既有 Experiment：%s (ID=%s)", experiment_name, self.experiment_id)

    def mlflow_start_run(
        self, 
        run_name: str = None
    ):
        """
        在 MLflow 啟動一個新 Run，並記錄 run_id。

        :param run_name: 可選的 Run 名稱
        :return:         mlflow.entities.run.Run 物件
        """
        # 結束先前未結束的 run（若有）
        try:
            mlflow.end_run()
            logger.debug("結束先前 Run 成功")
        except Exception as e:
            logger.debug("沒有先前 Run 可結束：%s", e)

        run = mlflow.start_run(run_name=run_name, experiment_id=self.experiment_id)
        self.run_id = run.info.run_id
        logger.info("啟動新 Run：name=%s, run_id=%s", run_name or "", self.run_id)
        return run

    def mlflow_end_run(self):
        """
        結束當前 MLflow Run，並回傳提示訊息。

        :return: run 結束確認訊息 (str)
        """
        mlflow.end_run()
        logger.info("Run 結束：run_id=%s", self.run_id)
        return f"{self.run_id} 已結束"

    def get_signature(
        self, 
        train_data, 
        train_target
    ):
        """
        根據訓練資料與目標，推斷模型輸入輸出結構 (signature)。

        :param train_data:   訓練輸入數據（DataFrame 或 array-like）
        :param train_target: 訓練目標數據（Series 或 array-like）
        :return:             mlflow.models.signature.ModelSignature 物件
        """
        sig = infer_signature(train_data, train_target)
        logger.debug("推斷 signature：%s", sig)
        return sig

    def uc_model_registry(
        self, 
        tags: dict = None, 
        model_name: str = "model"
    ):
        """
        將目前 Run 的模型註冊到 Databricks Unity Catalog。

        :param tags:       附加於模型版本的 tag 字典
        :param model_name: 模型在 Run 底下的名稱（預設 "model"）
        :return:           None
        """
        mlflow.set_registry_uri("databricks-uc")
        model_uri = f"runs:/{self.run_id}/{model_name}"
        logger.info("註冊模型至 UC：uri=%s, target=%s, tags=%s",
                    model_uri, self.uc_model_name, tags)
        mlflow.register_model(model_uri, self.uc_model_name, tags=tags)

    def uc_model_registry_set_alias(
        self, 
        model_uc_version: int, 
        alias_name: str
    ):
        """
        為指定的 UC 模型版本設置 alias。

        :param model_uc_version: 模型版本號
        :param alias_name:       要設定的別名
        :return:                 mlflow.entities.model_registry.ModelVersion 物件
        """
        logger.info("設定模型別名：%s@%s → %s",
                    self.uc_model_name, alias_name, model_uc_version)
        self.client.set_registered_model_alias(
            self.uc_model_name, alias_name, model_uc_version
        )
        info = self.client.get_model_version_by_alias(
            self.uc_model_name, alias_name
        )
        logger.debug("別名設定完成，回傳版本資訊：%s", info)
        return info

    def model_loading(
        self,
        model_type: str,
        model_name: str = None,
        uc_model_version: int = None,
        alias_name: str = None
    ):
        """
        載入指定類型的 MLflow 模型。

        :param model_type:        模型類型 ('xgboost','sklearn','lgb','nlp'...)
        :param model_name:        Run 底下模型名稱（預設使用初始化的 model_name）
        :param uc_model_version:  UC 模型版本號（優先使用）
        :param alias_name:        UC 模型別名（次於版本號）
        :return:                  已載入的模型物件
        """
        key = model_name or self.model_name
        if uc_model_version:
            uri = f"models:/{key}/{uc_model_version}"
        elif alias_name:
            uri = f"models:/{key}@{alias_name}"
        else:
            uri = f"runs:/{self.run_id}/{key}"

        logger.info("載入模型：type=%s, uri=%s", model_type, uri)
        if model_type == "xgboost":
            import mlflow.xgboost
            self.loaded_model = mlflow.xgboost.load_model(uri)
        elif model_type in ("logistic", "sklearn"):
            import mlflow.sklearn
            self.loaded_model = mlflow.sklearn.load_model(uri)
        elif model_type == "lgb":
            import mlflow.lgb
            self.loaded_model = mlflow.lgb.load_model(uri)
        elif model_type == "nlp":
            import mlflow.pytorch
            self.loaded_model = mlflow.pytorch.load_model(uri)
        else:
            logger.error("不支援的模型類型：%s", model_type)
            raise ValueError(f"Unsupported model type: {model_type}")

        logger.debug("模型載入完成：%s", self.loaded_model)
        return self.loaded_model

    def search_run(
        self, 
        max_results: int = None
    ):
        """
        查詢當前實驗底下的 Run 列表。

        :param max_results: 最大回傳筆數（不指定則回傳全部）
        :return:            pandas.DataFrame，包含各 run 的資訊
        """
        logger.debug("搜尋 runs：experiment_id=%s, max_results=%s",
                     self.experiment_id, max_results)
        runs_df = mlflow.search_runs(
            experiment_ids=[self.experiment_id],
            max_results=max_results
        )
        logger.info("搜尋完成，回傳 %d 筆 Run", len(runs_df))
        return runs_df

    def get_model_registry_info(self):
        """
        取得 UC 模型註冊表中，所有與本類別 uc_model_name 相關的版本資訊。

        :return: list of mlflow.entities.model_registry.ModelVersion 物件
        """
        logger.debug("查詢模型註冊資訊：%s", self.uc_model_name)
        infos = self.client.search_model_versions(
            f"name = '{self.uc_model_name}'"
        )
        logger.info("共取得 %d 個模型版本資訊", len(infos))
        return infos

    def get_latest_model_version(self):
        """
        取得 uc_model_name 底下最新（最大編號）的模型版本號。

        :return: 最新模型版本號 (int)
        """
        infos = self.get_model_registry_info()
        latest = max(int(v.version) for v in infos)
        logger.info("最新模型版本號：%d", latest)
        return latest