import pandas as pd
import numpy as np
import torch
from sklearn.model_selection import train_test_split
from nlp.xlmroberta import XlmRoberta,Data
from torch.utils.data import DataLoader,Dataset
from transformers import XLMRobertaTokenizerFast,RobertaForSequenceClassification, Trainer, TrainingArguments, EarlyStoppingCallback
from utilts.logger import get_logger

logger = get_logger(__name__) 

class MiDictionaryNlp(XlmRoberta):
    def __init__(
        self, 
        experiment_path: str, 
        uc_db: str, 
        model_name: str,
        model_type: str="xlm-roberta-base", 
        model_path: str = "/Volumes/ml_develop_catalog/ml_upstream/model_pkl/xlm_roberta_base",
        is_Download: bool = False,
        token_max_length: int=64, 
        df: pd.DataFrame() = None, 
        label_level: int=2
    ):
        super().__init__( experiment_path,
                          uc_db,
                          model_name,
                          model_type,
                          model_path,
                          is_Download,
                          token_max_length
                    )
        self.df = df
        self.token_max_length = token_max_length
        self.label_level = label_level
        self.categories = None
        self.category_df = None
        self.training_df = None
        self.valid_df = None
        self.train_dataset = None
        self.test_dataset = None
        self.valid_result = None

        logger.info("MI 模型訓練 %s 初始化 : model_name=%s, Token_Length=%s, Level=%s ", 
                    self.model_name, 
                    self.model_name, 
                    str(self.token_max_length),
                    str(self.label_level)
                    )


    def get_category_df(self, label_column: str="label", level1_tag: int = 100, level1_name: str = ""):
        logger.info("開始產出Category DF...")
        current_lv2 = ""
        category_df = pd.DataFrame()
        lv2_num = level1_tag * 1000
        lv3_num = level1_tag * 1000000 + 1000
        
        for i in np.sort(self.df[label_column].astype(str).unique()):
            text = i.split("/")
            if current_lv2 != text[0]:
                lv2_num += 1
                current_lv2 = text[0]
            lv3_num += 1
            dic = {
                "mi_tag_ctlg1" : level1_tag,
                "mi_tag_ctlg1_nm" : level1_name,
                "mi_tag_ctlg2" : lv2_num,
                "mi_tag_ctlg2_nm" : text[0],
                "mi_tag_ctlg3" : lv3_num,
                "mi_tag_ctlg3_nm" : text[1],
            }
            category_df = pd.concat([category_df,pd.DataFrame([dic],columns=dic.keys())],ignore_index=True)
        logger.info("完成產出Category DF...")
        self.category_df = category_df
        return self.category_df
    
    def get_training_df(self, label_column :str, level : int= None):

        if self.label_level:
            level = self.label_level
        logger.info(f"建立Label為{level}的training_df...")
        if level == 2:
            category_nm = "mi_tag_ctlg2_nm"
            category_id = "mi_tag_ctlg2"
            category_df = self.category_df[[category_id,category_nm]]
            self.df[label_column] = [i.split("/")[0] for i in self.df[label_column]]
            
        elif level == 3:
            category_nm = "mi_tag_ctlg3_nm"
            category_id = "mi_tag_ctlg3"
            category_df = self.category_df[[category_id,category_nm]]
            self.df[label_column] = [i.split("/")[1] for i in self.df[label_column]]

        self.training_df = self.df.merge(category_df, how='inner',left_on=label_column,right_on=category_nm)
        self.training_df['label'] = self.training_df[category_id]
        self.categories = self.training_df['label'].sort_values().unique()
        self.training_df = self.training_df[['url','title','page_source','label' ]]
        self.training_df = self.training_df.sort_values(by="label", ascending=True)
        logger.info(f"建立完成Label為{level}的training_df...")
        return self.training_df
    
    
    def split_data_for_validation(self, category_count: int=100):
        logger.info("開始切分訓練與驗證資料...")
        logger.info(f"驗證集 每個Category有{category_count}筆資料...")
        self.valid_df = self.training_df.groupby('label').head(category_count)
        self.valid_df.fillna("", inplace=True)
        self.training_df = self.training_df.drop(self.valid_df .index)
        print(f"Training Data Count : {len(self.training_df)}")
        print(f"Validation Data Count : {len(self.valid_df)}")
        return self.valid_df
    
    def tokenize_data(self, batch_size: int=100000):
        logger.info("開始進行訓練資料的斷詞（tokenization")
        logger.info(f"每組為{batch_size}筆資料")
        # 对数据进行标记化处理
        result = []

        for i in range(0, len(self.training_df), batch_size):
            batch_df = self.training_df[i:i+batch_size]

            batch_df['tokenized'] = batch_df.apply(lambda x: self.encoder(str(x["title"])+ " " + str(x["page_source"])), axis=1)
            # 提取 'input_ids' 和 'attention_mask'
            batch_df['input_ids'] = batch_df['tokenized'].apply(lambda x: x['input_ids'])
            batch_df['attention_mask'] = batch_df['tokenized'].apply(lambda x: x['attention_mask'])
            
            # 删除 'tokenized' 欄位
            batch_df.drop(columns=['tokenized'], inplace=True)
            
            # 将 label 转换为整数编码
            batch_df['label'] = batch_df['label'].apply(lambda x: self.categories.tolist().index(x))
            result.append(batch_df)

        # Combine all processed batches
        self.training_df = pd.concat(result, ignore_index=True)
        logger.info("斷詞處理完成")
        return self.training_df
    
    def data_split_tensor(self, test_size: float=0.3):
        logger.info("開始將斷詞後的資料切分為訓練與測試集...")
        logger.info("訓練集佔0.7、測試集佔0.3")
        train, test = train_test_split(self.training_df, test_size=test_size)
        self.train_dataset = Data(train)
        self.test_dataset = Data(test)
        return self.train_dataset, self.test_dataset
    
    def model_train(self, training_args:dict, train_dataset= None, test_dataset= None, categories=None):
        logger.info("開始模型訓練")
        run_name = f"XlmRoBERTa_{self.token_max_length}_level{self.label_level}"
        self.train(training_args = training_args, train_dataset = self.train_dataset, test_dataset = self.test_dataset, categories = self.categories.tolist(), level = self.label_level, run_name=run_name)
    
    def model_predict(self, df: pd.DataFrame()):
        logger.info("開始模型預測...")
        def get_prediction(row):
            text = row['title'] + " " + row['page_source']
            _, predicted_class, predicted_score = self.predict(text)
            return pd.Series({
                'predicted_label': self.categories[predicted_class],
                'predicted_class' : predicted_class,
                'predicted_score': predicted_score
            })
        print(df)
        predicted_df = df.apply(get_prediction, axis=1)

        df_info = {
            'predicted_label': predicted_df['predicted_label'],
            'predicted_class': predicted_df['predicted_class'],
            'predicted_scores': predicted_df['predicted_score'],
            'label': df['label'],
            'prod_title': df['title'],
            'content': df['page_source'],
            'prod_url': df['url'],
            'level': self.label_level
        }
        self.valid_result = pd.DataFrame(df_info)
        logger.info("預測結束")
        return self.valid_result
    
    def model_predict_valid(self, df: pd.DataFrame() = None):
        logger.info("開始驗證集上評估模型預測準確率...")
        if self.valid_result is None:
            self.valid_result = df
        # 計算 predicted_label 等於 label 的數量
        correct_count = (self.valid_result['predicted_label'].astype(int) == self.valid_result['label']).sum()

        # 總筆數
        total_count = len(self.valid_result)

        result = {
            "mlflow_training_run_id" : self.run_id,
            "version" : f"Token_{self.token_max_length}_Valid_{len(self.valid_result)}_Level{self.label_level}",
            "token_max_length" : self.token_max_length,
            "valid_result" : self.valid_result,
            "training_count" : len(self.training_df),
            "correct_count" : correct_count,
            "total_count" : total_count,
            "accuracy" : correct_count/total_count
        }
        logger.info(f"準確率：{result['accuracy']:.4f}（正確筆數: {result['correct_count']}/{result['total_count']}）")

        return pd.DataFrame([result])