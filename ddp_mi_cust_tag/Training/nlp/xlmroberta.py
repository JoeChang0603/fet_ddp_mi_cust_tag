import pandas as pd
import torch
import mlflow
from .mlflow_base import MlflowBase
from torch.utils.data import DataLoader,Dataset
from transformers import XLMRobertaTokenizerFast,RobertaForSequenceClassification, Trainer, TrainingArguments, EarlyStoppingCallback
from utilts.logger import get_logger

logger = get_logger(__name__)

class XlmRoberta(MlflowBase):
    """
    繼承自 MlflowBase，封裝 XLM-RoBERTa 模型的載入、訓練與預測流程。
    """

    def __init__(
        self,
        experiment_path: str,
        uc_db: str,
        model_name: str,
        model_type: str = "xlm-roberta-base",
        model_path: str = "/Volumes/ml_develop_catalog/ml_upstream/model_pkl/xlm_roberta_base",
        is_download: bool = False,
        token_max_length: int = 64
    ):
        """
        初始化 XLM-RoBERTa 模型。

        :param experiment_path: MLflow 實驗名稱或路徑
        :param uc_db:           Unity Catalog DB 全名 (catalog.db)
        :param model_name:      模型名稱，UC 註冊時會加上前綴
        :param model_type:      HuggingFace 模型識別字串或本地路徑
        :param model_path:      本地 tokenizer 路徑（若非下載模式）
        :param is_download:     是否從網路下載 tokenizer（True 下載，False 讀取本地）
        :param token_max_length:編碼後最大 token 長度
        :return: None
        """
        super().__init__(experiment_path, uc_db, model_name)
        self.model_type = model_type
        if is_download:
            logger.info("下載 tokenizer：%s", self.model_type)
            self.tokenizer = XLMRobertaTokenizerFast.from_pretrained(self.model_type)
        else:
            print(model_path)
            logger.info("載入本地 tokenizer：%s", model_path)
            self.tokenizer = XLMRobertaTokenizerFast.from_pretrained(model_path)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.token_max_length = token_max_length
        logger.info("使用裝置：%s", self.device)
        logger.info("Max Token：%s", self.token_max_length)

    def encoder(
        self,
        text: str,
        encode_plus: bool = True
    ) -> dict:
        """
        將文本編碼為模型輸入格式。

        :param text:          要編碼的文本
        :param encode_plus:   是否使用 encode_plus 方法（含 attention_mask）
        :return: 編碼後字典，通常包含 input_ids 與 attention_mask
        """
        logger.debug("編碼文字 (max_length=%d)：%s", self.token_max_length, text)
        if encode_plus:
            return self.tokenizer.encode_plus(
                text,
                truncation=True,
                padding="max_length",
                max_length=self.token_max_length
            )
        else:
            return self.tokenizer.encode(
                text,
                truncation=True,
                padding="max_length",
                max_length=self.token_max_length
            )

    def torch_transform(
        self, 
        df: pd.DataFrame
    ) -> list[dict]:
        """
        將 Pandas DataFrame 轉成 PyTorch-compatible 格式。

        :param df: 欲轉換的 DataFrame，需包含 input_ids、attention_mask、label 欄
        :return: list of dict，每筆 dict 可直接當作 DataLoader 的 sample
        """
        df = df.reset_index(drop=True)
        logger.debug("將 DataFrame (%d 筆) 轉為 torch tensors", len(df))
        samples = []
        for _, row in df.iterrows():
            samples.append({
                "input_ids":      torch.tensor(row["input_ids"], dtype=torch.long),
                "attention_mask": torch.tensor(row["attention_mask"], dtype=torch.long),
                "labels":         torch.tensor(row["label"], dtype=torch.long)
            })
        return samples

    def train(
        self,
        training_args: dict,
        train_dataset: Dataset,
        test_dataset: Dataset,
        categories: list,
        level: int,
        run_name: str = None,
    ) -> None:
        """
        執行模型訓練流程。

        :param training_args: 自定義 TrainingArguments 參數 dict
        :param train_dataset: 訓練集 Dataset
        :param test_dataset:  驗證集 Dataset
        :param categories:    分類標籤列表
        :param level:         模型層級（整數）
        :param run_name:      MLflow run 名稱（可選）
        :return: None
        """
        logger.info("準備模型與 Trainer 進行訓練")
        model = RobertaForSequenceClassification.from_pretrained(
            self.model_type,
            num_labels=len(categories)
        )
        if isinstance(training_args, dict):
            args = TrainingArguments(**training_args)
        else:
            args = training_args
        trainer = Trainer(
            model=model,
            args=args,
            train_dataset=train_dataset,
            eval_dataset=test_dataset,
            callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
        )

        # 啟動 MLflow run
        run = self.mlflow_start_run(run_name=run_name)
        logger.info("啟動 MLflow run: %s", run.info.run_id)

        # 推斷 signature
        sig_df = self.__tensor_dataset_to_df(train_dataset)
        signature = self.get_signature(
            train_data=sig_df.iloc[:, :-1],
            train_target=sig_df.iloc[:, -1]
        )

        # 訓練
        logger.info("開始訓練")
        trainer.train()

        # 記錄模型
        logger.info("記錄模型至 MLflow: %s", self.model_name)
        mlflow.pytorch.log_model(model, self.model_name, signature=signature)

        # 註冊至 UC 並設置 alias
        tags = {
            "model_type":       self.model_type,
            "token_max_length": self.token_max_length,
            "device":           self.device,
            "level":            level
        }
        self.uc_model_registry(tags=tags, model_name=self.model_name)
        version = self.get_latest_model_version()
        self.uc_model_registry_set_alias(
            model_uc_version=version,
            alias_name=run_name
        )
        logger.info("已註冊模型版本 %s，別名 %s", version, run_name)

        # 結束 run
        self.mlflow_end_run()
        logger.info("MLflow run 已結束: %s", self.run_id)

    def __tensor_dataset_to_df(
        self, 
        train_dataset: Dataset
    ) -> pd.DataFrame:
        """
        將 torch Dataset 轉為 Pandas DataFrame，供 signature 推斷使用。

        :param train_dataset: PyTorch Dataset，元素為字典
        :return: 包含 input_ids、attention_mask、labels 欄的 DataFrame
        """
        logger.debug("將 tensor dataset 轉為 DataFrame，以推斷 signature")
        rows = []
        for element in list(train_dataset):
            row = {}
            for k, v in element.items():
                if isinstance(v, torch.Tensor):
                    row[k] = v.item() if v.numel() == 1 else v.detach().cpu().numpy().tolist()
                else:
                    row[k] = v
            rows.append(row)
        df = pd.DataFrame(rows)
        logger.debug("轉換後 DataFrame 形狀：%s", df.shape)
        return df

    def predict(
        self, 
        text: str
    ) -> tuple:
        """
        使用已載入模型對單句文本進行推論。

        :param text: 要預測的單句文本
        :return: (probs, predicted_class, predicted_score)
                 probs: torch.Tensor 機率向量
                 predicted_class: int 類別索引
                 predicted_score: float 最大機率值
        """
        if self.loaded_model is None:
            logger.info("未載入模型，開始載入")
            self.loaded_model = self.model_loading("nlp")
            logger.info("模型載入完成")
        inputs = self.tokenizer(
            text,
            padding=True,
            truncation=True,
            max_length=self.token_max_length,
            return_tensors="pt"
        ).to(self.device)

        with torch.no_grad():
            outputs = self.loaded_model(**inputs)

        probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
        pred_class = torch.argmax(probs).item()
        pred_score = probs.max().item()
        logger.debug(
            "預測結果 – 類別：%d，分數：%.4f", pred_class, pred_score
        )
        return probs, pred_class, pred_score


class Data:
    """
    將 Pandas DataFrame 包裝成可於 Trainer 使用的 PyTorch Dataset。
    """

    def __init__(
        self, 
        df: pd.DataFrame
    ):
        """
        初始化 Dataset 並檢查 CUDA 可用性。

        :param df: 輸入的 Pandas DataFrame，需包含 input_ids、attention_mask、label 欄
        :return: None
        """
        self.df = df
        if torch.cuda.is_available():
            self.device = "cuda"
            logger.info("CUDA 可用，使用 GPU 加速")
        else:
            self.device = "cpu"
            logger.info("CUDA 不可用，使用 CPU")

    def __getitem__(
        self, 
        idx: int
    ) -> dict:
        """
        取得指定索引的訓練樣本。

        :param idx: 樣本索引
        :return: dict，包含 input_ids、attention_mask、labels 三個 Tensor
        """
        item = self.df.iloc[idx]
        logger.debug("讀取 Dataset 索引：%d", idx)
        return {
            "input_ids":      torch.tensor(item["input_ids"], dtype=torch.long),
            "attention_mask": torch.tensor(item["attention_mask"], dtype=torch.long),
            "labels":         torch.tensor(item["label"], dtype=torch.long),
        }

    def __len__(self) -> int:
        """
        回傳 Dataset 大小。

        :return: int，樣本總數
        """
        length = len(self.df)
        logger.debug("Dataset 大小：%d", length)
        return length