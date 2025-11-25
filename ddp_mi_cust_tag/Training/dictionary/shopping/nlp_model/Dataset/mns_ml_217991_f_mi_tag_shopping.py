# Databricks notebook source
# MAGIC %md
# MAGIC #### Overview
# MAGIC > - Script name  : mns_ml_217991_f_mi_tag_shopping
# MAGIC > - Description  : MI標籤購物主題特徵資料(爬蟲資料) <br>
# MAGIC > - Frequency    : monthly 24 -- Incremental <br>
# MAGIC > - Housekeeping : na <br>
# MAGIC > - Target table : ml_prod_catalog.ml_idtt_004_prod.mns_ml_217991_f_mi_tag_shopping <br>
# MAGIC > - Author       : Bess Tsai<br>
# MAGIC > - Date         : 2024-07-17<br>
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

target_table = "mns_ml_217991_f_mi_tag_shopping"
temp_table = "tp_mns_ml_217991_f_mi_tag_shopping_9999"
pred_data = "mns_ml_217991_p_mi_tag_shopping"

# COMMAND ----------

# MAGIC %md
# MAGIC ### Start SDM Transformation Rule Script

# COMMAND ----------

sql = f"""
create table if not exists {mldb_w}.{target_table}
(
  src_web_ctlg  string comment '來源網頁目錄'
, web_title     string comment '網頁標題'
, weburl        string comment '網址'
, web_cntnt     string comment '網頁內容'
, src_web       string comment '來源網頁'
)
using delta
comment 'MI標籤購物主題特徵資料(爬蟲資料)'
"""

print(sql)
spark.sql(sql)

# COMMAND ----------

# DBTITLE 1,來源預測資料(retrain 使用)
sql=(f"""
create or replace view {ml_tempdb_w}.{temp_table} 
as
select 
  a.predict_val
, a.web_title          
, a.weburl       
, a.web_cntnt        
, a.tag_src             
from {mldb_w}.{pred_data} as a
where not exists (select 1 from {mldb_w}.{target_table} where weburl=a.weburl)
"""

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
