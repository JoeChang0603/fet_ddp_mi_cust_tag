
# ddp_mi_cust_tag

## 專案簡介
`ddp_mi_cust_tag` 旨在於 Databricks 平台上，透過自訂標籤（Tag）管理，實現資源成本歸屬、資料流追蹤、NLP 預測等多元功能。專案結合 Databricks Asset Bundles，支援多領域（媒體、OTT、購物、旅遊、展演）資料處理與模型訓練。

---

## 專案結構

```
ddp_mi_cust_tag/
├─ bundle.yml                # Databricks Asset Bundles 設定
├─ databricks-resources/     # Databricks 連線與資源設定
│  └─ test_connection.yml
├─ Prediction/               # 預測流程主程式
│  ├─ requirements.txt
│  └─ src/
│     ├─ configs/            # 各類設定檔
│     ├─ dictionary/         # 各領域資料處理與 NLP 流程
│     ├─ nlp/                # NLP 模型與工具
│     ├─ sql/                # SQL 腳本
│     └─ utilts/             # 工具函式
├─ Training/                 # 模型訓練與資料集建構
│  ├─ requirements.txt
│  ├─ dictionary/
│  ├─ nlp/
│  └─ utilts/
└─ README.md
```

---

## 安裝與環境建置

1. **Clone 專案**
  ```powershell
  git clone <repo-url>
  cd ddp_mi_cust_tag
  ```

2. **Python 環境**
  - 建議使用 Python 3.8 以上版本
  - 安裝依賴套件
    ```powershell
    pip install -r Prediction/requirements.txt
    pip install -r Training/requirements.txt
    ```

3. **Databricks 設定**
  - 依照 `bundle.yml` 與 `databricks-resources/test_connection.yml` 設定連線資訊

---

## 主要功能模組

### 1. 標籤管理與成本歸屬
- `src/configs/`：環境、表格、主題等設定
- `src/dictionary/`：各領域（media, ott, shopping, travel）資料處理流程
- `src/nlp/`：NLP 模型（jieba、xlmroberta）、MLflow 管理
- `src/sql/`：SQL 腳本，包含 DCL、DDL、DML 等資料庫操作與權限設定
- `src/utilts/`：資料檢查、處理、日誌、Spark 工具

### 2. 預測流程
- 各領域資料夾下有完整的 Databricks Pipeline Notebook（step_1~step_4）
- 支援自動化爬蟲、資料整合、NLP 預測、結果分派

### 3. 模型訓練
- `Training/dictionary/`：資料集建構、模型訓練與預測 Notebook
- `Training/nlp/`：NLP 相關模型程式
- `Training/utilts/`：訓練流程輔助工具

---

## 執行方式

### 資料處理與預測
1. 進入 `Prediction/src/dictionary/` 下對應領域資料夾（如 media、ott、shopping、travel、showcase）。
2. 依序執行：
   - step_1_send_urls_for_crawler.ipynb：傳送 URL 給爬蟲
   - step_2_integrate_crawler_result.ipynb：整合爬蟲結果
   - step_3_nlp_predict.ipynb 或 step_3_llama3_predict.ipynb：NLP 預測（傳統模型或 Llama3）
   - step_4_dispatch_predicted_result.ipynb：分派預測結果
3. 可於 Databricks Pipeline 串接各步驟，實現自動化。

### 模型訓練
1. 進入 `Training/dictionary/` 下對應領域資料夾。
2. 執行 build_dataset.ipynb、Model_Training_and_Validation.ipynb、Model_Prediction.ipynb 等 Notebook。
3. 依 Notebook 說明完成資料集建構、模型訓練與預測。

---

## src 目錄模組詳細說明

### configs
儲存專案運行所需的各類設定檔，包括：
- `date.py`：日期相關設定與工具
- `env.py`：環境參數（如 dev, prod）管理
- `table_name.py`：資料表名稱定義
- `topics.py`：主題分類設定

### dictionary
各領域（media, ott, shopping, travel, showcase）資料處理流程，包含：
- 資料爬蟲、整合、NLP 預測、結果分派等 Notebook
- 各子目錄下有專屬流程與設定
- `base.py`：字典處理基礎類別，支援傳統 NLP 模型和 Llama3 大語言模型預測
- `dict_config/`：儲存各領域字典相關設定檔，包含標籤規則、分類映射、領域專屬參數等，供資料處理與 NLP 流程引用

### nlp
自然語言處理相關模組：
- `jieba.py`：中文斷詞與關鍵字擷取
- `mlflow_base.py`：MLflow 管理工具
- `xlmroberta.py`：多語言 NLP 模型
- `llama.py`：Llama3 大語言模型整合，支援非同步批次處理與速率限制

### sql
SQL 腳本模組，依用途分為：
- `dcl/`：資料庫權限設定
- `ddl/`：資料表結構建立
- `dml/`：資料操作語句

### utilts
輔助工具模組，包含：
- `data_check.py`：資料檢查
- `data_processing.py`：資料處理
- `jinja2.py`：Jinja2 模板工具
- `logger.py`：日誌管理
- `spark.py`：Spark 相關工具
- 其他 Notebook 及初始化檔案

2. **模型訓練**
  - 於 `Training/dictionary/` 執行建構資料集、模型訓練與預測 Notebook

---

## 測試

- 測試流程建置中，請參考各 Notebook 內部說明與範例

---

## 貢獻方式

1. Fork 專案並建立新分支
2. 完成功能或修正後，提交 Pull Request 並詳述修改內容

---

## 參考資源

- [Azure DevOps README 指南](https://docs.microsoft.com/en-us/azure/devops/repos/git/create-a-readme?view=azure-devops)
- [Databricks Asset Bundles](https://docs.databricks.com/en/dev-tools/asset-bundles/index.html)
- [MLflow](https://mlflow.org/)
- [jieba](https://github.com/fxsjy/jieba)
- [transformers](https://github.com/huggingface/transformers)
- [LangChain](https://langchain.readthedocs.io/)
- [Meta Llama 3](https://llama.meta.com/)

---

如需更詳細的 API 或模組說明，請參考各目錄下的程式碼與 Notebook。