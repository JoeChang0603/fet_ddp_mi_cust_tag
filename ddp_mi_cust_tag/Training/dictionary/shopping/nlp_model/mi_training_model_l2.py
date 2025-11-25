# Databricks notebook source
# MAGIC %md
# MAGIC ## Import modules

# COMMAND ----------

# MAGIC %run //Workspace/init/init_ml_prod

# COMMAND ----------

import sys
module_path = '/Workspace/ml/bipt_ml/ml_module'
#module_path = '/Workspace/Repos/besstsai@fareastone.com.tw/ml_module/ml_module'
if module_path not in sys.path:
    sys.path.insert(0, module_path)

# COMMAND ----------

import importlib
import mi_dictionary
from mi_dictionary import nlp_model
from mi_dictionary.nlp_model import Tokenizer
from mi_dictionary.nlp_model import Data
from mi_dictionary import mlflow_experiment
from mi_dictionary.mlflow_experiment import MLflowExperimentManager

import pandas as pd
import mlflow
import torch
from sklearn.model_selection import train_test_split
from transformers import XLMRobertaTokenizerFast, RobertaForSequenceClassification, Trainer, TrainingArguments, EarlyStoppingCallback

# COMMAND ----------

mi_rfe = f'{mldb_w}.mns_ml_217991_f_mi_tag_ctlg'
base = f'{mldb_w}.mns_ml_217991_f_mi_tag_shopping'

# COMMAND ----------

# DBTITLE 1,Set Mlflow Environment
# 指定已注册模型的名称
model_nm = "nlp_mi_model_v24"
project_nm = 'mi_tags'
# 指定Experiment名称
experiment_name = "/Users/besstsai@fareastone.com.tw/mi/nlp_mi_model"

# 获取或创建Experiment
MLE = MLflowExperimentManager(experiment_name = experiment_name)
experiment_id = MLE.get_or_create_experiment()
print('experiment_id= ',experiment_id)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Get Data

# COMMAND ----------

# DBTITLE 1,1-1. 取得dataset
# label、prod_title、content 為必要欄位，名稱不可異動
df = sqlContext.sql(f""" select distinct 
                          rf.mi_tag_ctlg2                     as label
                         ,base.web_title                      as prod_title
                         ,base.weburl                         as prod_url
                         ,base.web_cntnt                      as content
                         from {base} as base
                         join {mi_rfe} as rf on SUBSTRING_INDEX(base.src_web_ctlg, '/', -1) = rf.mi_tag_ctlg3_nm
                         where base.src_web = 'bu_20241210'
                         and rf.mi_tag_ctlg_lvl = '3'
                     """).toPandas()

# COMMAND ----------

# label、prod_title、content 為必要欄位，名稱不可異動
df2 = sqlContext.sql(f""" select distinct mi_tag_ctlg3 as label
                          from {mi_rfe}
                          where mi_tag_ctlg_lvl = '2'
                          and mi_tag_ctlg1 = 100
                          order by 1 asc
                    """).toPandas()

# COMMAND ----------

# DBTITLE 1,1-2. 取得分類
categories = df2["label"].unique().tolist()
categories

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Data preprocessing

# COMMAND ----------

# MI文本分詞
tokenizer = Tokenizer(df=df, categories=categories, max_length=64)

# 对数据进行标记化处理
batch_size = 100000  # Adjust the batch size as needed
dfs = []

for i in range(0, len(df), batch_size):
    batch_df = df[i:i+batch_size]
    tokenizer.df = batch_df  # Set the batch_df to the tokenizer's df attribute
    processed_batch = tokenizer.process(df=batch_df)  # Call process without arguments
    dfs.append(processed_batch)

# Combine all processed batches
df = pd.concat(dfs, ignore_index=True)
#display(df)
print(len(df))

# COMMAND ----------

# DBTITLE 1,2-1. tokenizer文本分詞
# MAGIC %md
# MAGIC # MI文本分詞
# MAGIC tokenizer = Tokenizer(df=df, categories=categories, max_length=64)
# MAGIC
# MAGIC # 对数据进行标记化处理
# MAGIC df = tokenizer.process()

# COMMAND ----------

# DBTITLE 1,2-2. Split training and testing dataset
# Split data into train and test sets
train, test = train_test_split(df, test_size=0.3)

# 處理文本分類任務的數據
train_data = Data(train)
test_data = Data(test)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Training Model

# COMMAND ----------

# MAGIC %md
# MAGIC ## [說明] 設置模型訓練的相關參數,TrainingArguments參數的意義：
# MAGIC  
# MAGIC > -  output_dir: 指定模型訓練過程中的輸出目錄，模型的中間和最終結果將保存在這個目錄下。
# MAGIC > -  num_train_epochs: 訓練的總 epoch 數，即模型將遍歷整個訓練數據集的次數。
# MAGIC > -  per_device_train_batch_size: 每個訓練批次的樣本數。
# MAGIC > -  per_device_eval_batch_size: 每個評估批次的樣本數。
# MAGIC > -  warmup_steps: 學習率的線性增加步數，用於調整模型在訓練初期的學習率。
# MAGIC > -  weight_decay: 權重衰減（L2 正則化）的係數，用於控制模型的過擬合。
# MAGIC > -  logging_dir: 訓練日誌的保存目錄。
# MAGIC > -  evaluation_strategy: 評估策略，可以是 “steps” 或 “epoch”，表示是按步數還是按 epoch 進行評估。
# MAGIC > -  load_best_model_at_end: 是否在訓練結束時載入最佳模型。
# MAGIC
# MAGIC > -  model=model：這裡指定了你要訓練的模型，即之前建立的基於 XLM-RoBERTa 的文本分類模型。
# MAGIC > -  args=training_args：這是一個包含訓練相關參數的物件，例如訓練的 epoch 數、批次大小、學習率等。你之前設定的 TrainingArguments 將被傳遞給 Trainer。
# MAGIC > -  train_dataset=train_data 和 eval_dataset=test_data：這裡指定了訓練和評估所使用的數據集。你需要將你的訓練數據和測試數據傳遞給 Trainer。
# MAGIC > -  callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]：這裡添加了一個回調函數，用於提前停止訓練。
# MAGIC > -             EarlyStoppingCallback 會在模型性能不再改善時停止訓練，以避免過擬合。

# COMMAND ----------

# DBTITLE 1,3-3. xlm-roberta-base
# Training arguments
training_args = TrainingArguments(
    output_dir='/Volumes/ml_develop_catalog/ml_upstream/model_pkl',
    num_train_epochs=3,
    per_device_train_batch_size=16,
    per_device_eval_batch_size=64,
    warmup_steps=500,
    weight_decay=0.01,
    evaluation_strategy="steps",
    load_best_model_at_end=True
)

# 基於預訓練的 XLM-RoBERTa 模型
# "xlm-roberta-base"：這是預訓練模型的名稱，它使用了 XLM-RoBERTa 的基本版本。
# num_labels=len(categories)：這個參數指定了模型的輸出類別數量。在這裡，len(categories) 表示你的文本分類任務中的不同類別數量。
model = RobertaForSequenceClassification.from_pretrained("xlm-roberta-base", num_labels=len(categories))

#Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_data,
    eval_dataset=test_data,
    callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
)

# Start training
with mlflow.start_run(run_name=f"{model_nm}_l2", experiment_id=experiment_id):
    trainer.train()

    # Save the model
    mlflow.pytorch.log_model(model, model_nm +"_l2")
