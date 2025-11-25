# Databricks notebook source
# MAGIC %md
# MAGIC #### Overview
# MAGIC > - Script name  : mns_ml_217991_f_mi_tag_travel
# MAGIC > - Description  : MI標籤旅遊主題特徵資料(爬蟲資料) <br>
# MAGIC > - Frequency    : monthly 24 -- Incremental <br>
# MAGIC > - Housekeeping : na <br>
# MAGIC > - Target table : ml_prod_catalog.ml_idtt_004_prod.mns_ml_217991_f_mi_tag_travel <br>
# MAGIC > - Author       : Bess Tsai<br>
# MAGIC > - Date         : 2025-03-20<br>
# MAGIC
# MAGIC #### Change history
# MAGIC
# MAGIC | Date | Authors | Description/ref. No. |
# MAGIC | -----| ------- | -------------------- |
# MAGIC |  |   |   |

# COMMAND ----------

# MAGIC %run //init/init_ml_prod

# COMMAND ----------

#宣告
T = Txdate()
#抓取傳入的參數
#txdate='na'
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


txdate = T.TXDATE()
txdate1 = T.TXDATE1()

print(f'txdate = {txdate}')
print(f'txdate1 = {txdate1}')

# COMMAND ----------

target_table = "mns_ml_217991_f_mi_tag_travel"
temp_table = "tp_mns_ml_217991_f_mi_tag_travel_9999"
pred_data = "mns_ml_217991_p_mi_tag_travel"
mi_rfe = 'mns_ml_217991_f_mi_tag_ctlg'

# COMMAND ----------

# MAGIC %md
# MAGIC ### Start SDM Transformation Rule Script

# COMMAND ----------

sql = f"""
create table if not exists {mldb_w}.{target_table}
(
   mi_tag_ctlg2 string comment 'MI標籤目錄第2層'
 , mi_tag_ctlg3 string comment 'MI標籤目錄第3層'
 , src_web_ctlg string comment '來源網頁目錄'
 , web_title    string comment '網頁標題'
 , weburl       string comment '網址'
 , web_cntnt    string comment '網頁內容'
 , location     string comment '地點'
 , src_web      string comment '來源網頁'
)
using delta
comment 'MI標籤旅遊主題特徵資料(爬蟲資料)'
"""

print(sql)
spark.sql(sql)

# COMMAND ----------

# MAGIC %sql
# MAGIC select src_web,count(*) from ml_develop_catalog.ml_idtt_004_dev.mns_ml_217991_f_mi_tag_travel group by all

# COMMAND ----------

# DBTITLE 1,來源預測資料(retrain 使用)
sql=(f"""
create or replace view {ml_tempdb_w}.{temp_table} 
as
select 
  rf.mi_tag_ctlg2_nm as mi_tag_ctlg2
, rf.mi_tag_ctlg3_nm as mi_tag_ctlg3
, rf.mi_tag_ctlg3_nm as src_web_ctlg
, a.web_title        as web_title  
, a.weburl           as weburl
, a.web_cntnt        as web_cntnt
, null               as location
, a.tag_src          as src_web   
from {mldb_w}.{pred_data} as a
join {mldb_w}.{mi_rfe} as rf on a.predict_val = rf.mi_tag_ctlg3

where not exists (select 1 from {mldb_w}.{target_table} where weburl=a.weburl
""")

print(sql)
spark.sql(sql)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Overwrite target table

# COMMAND ----------

sql=f"""
delete from {mldb_w}.{target_table}
where tag_src in (select distinct tag_src from {ml_tempdb_w}.{temp_table})
"""

print(sql)
spark.sql(sql).show()

# COMMAND ----------

sql=f"""
insert into {mldb_w}.{target_table}
select * from {ml_tempdb_w}.{temp_table}
"""

print(sql)
spark.sql(sql).show()
