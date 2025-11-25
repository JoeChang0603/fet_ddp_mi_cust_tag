# Databricks notebook source
# MAGIC %run //init/init_tag_prod

# COMMAND ----------

# MAGIC %run //init/init_ml_prod

# COMMAND ----------

# MAGIC %run /Workspace/ml/bipt_ml/ml_module/init_ml_class

# COMMAND ----------

import sys
module_path = '/Workspace/ml/bipt_ml/ml_module'
#module_path = '/Workspace/Users/joechang1@fareastone.com.tw/ML/ml_module/ml_module'
if module_path not in sys.path:
    sys.path.insert(0, module_path)

# COMMAND ----------

#宣告
T = Txdate()
#抓取傳入的參數
txdate='na'
txdate=dbutils.widgets.get("txdate")
print('txdate:',txdate)

#傳入參數為na或是日期
if txdate.lower() != "na":
    #檢查傳入的日期格式是否正確 YYYY-MM-DD
    try:
        datetime.datetime.strptime(txdate, '%Y-%m-%d')
    except:
        raise BaseException("日期參數異常 : " +txdate)
    
    #重新設定txdate為傳入的日期
    T.resetTxDate(txdate)
    print(f"指定日期: {T.TXDATE()}")
else:
    txdate=T.TXDATE()
    print(f"無指定日期取今日: {txdate}")

txd = T.TXD()
last03txdate = T.LASTnnTXDATE(nn = 3)

if txd in ('01','02','03'):
    year_month = T.LASTnnTX4YM(nn=1)
else:
    year_month = T.TX4YM()


print(f'year_month = {year_month}')
print(f'last02txdate = {last03txdate}')

# COMMAND ----------

try:
    dic_tag=dbutils.widgets.get("dic_tag")
except Exception as e: 
    print(e) 

# COMMAND ----------

#dic_tag = 'shopping'
# Define Table Name
## MI Source Table
mi_url_brwsr_table = f"digital_catalog.mi_pdata_v2.srv_usg_mi_k1_domain_brwsr_{year_month}"

## MI Dict Table
character_label_table = f"{mldb_w}.mns_ml_217991_p_mi_prsn_label_{dic_tag}"
model_label_table = f"{mldb_w}.mns_ml_000000_p_shopping"
mi_url_4XX_table = f"{mldb_w}.mns_ml_217991_t_mi_url_client_error"
mi_url_5XX_table = f"{mldb_w}.mns_ml_217991_t_mi_url_server_error"
human_labeling_table = f"{mldb_w}.mns_ml_217991_t_mi_url_predict_low_scores"

#MI Dict Table
tp_mi_url_table = f"{ml_tempdb_w}.tp_mi_url_{dic_tag}"
mi_url_2XX_table = f"{ml_tempdb_w}.tp_mi_url_{dic_tag}_crawler_success"
model_tag_table = f"{ml_tempdb_w}.tp_mi_target_brwsr_log"  
retrain_url_table = f"{ml_tempdb_w}.tp_mi_{dic_tag}_label_prediction_9999"
tp_table = f"{ml_tempdb_w}.tp_mi_label_{dic_tag}"
