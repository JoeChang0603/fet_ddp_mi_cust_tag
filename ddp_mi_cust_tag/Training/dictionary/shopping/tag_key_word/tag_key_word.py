# Databricks notebook source
from pyspark.sql import functions as F
from pyspark.sql.types import StringType


# COMMAND ----------

# MAGIC %md
# MAGIC ## 建立 key word list table
# MAGIC ```sql=
# MAGIC create table if not exists ml_develop_catalog.ml_idtt_004_dev.mi_key_word
# MAGIC ( 
# MAGIC   key_word String
# MAGIC )
# MAGIC ```

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 'ASUS', '日立' 華碩
# MAGIC -- insert into ml_develop_catalog.ml_idtt_004_dev.mi_key_word values ('華碩')
# MAGIC select * from ml_develop_catalog.ml_idtt_004_dev.mi_key_word

# COMMAND ----------

# MAGIC %md
# MAGIC ## 有 tag 欄位 table
# MAGIC ```sql=
# MAGIC create table if not exists ml_develop_catalog.ml_idtt_004_dev.mi_crawler_web_info_tag
# MAGIC ( 
# MAGIC   label                    String          comment 'label'
# MAGIC  ,sub_label_url            String          comment 'sub_label_url'
# MAGIC  ,prod_title               String          comment 'prod_title'
# MAGIC  ,prod_url                 String          comment 'prod_url'
# MAGIC  ,http_status              String          comment 'http_status'
# MAGIC  ,content                  String          comment 'content'
# MAGIC  ,prod_price               int             comment 'prod_price'
# MAGIC  ,tag                      String          comment 'tag'
# MAGIC )
# MAGIC ```

# COMMAND ----------

# Read mi_key_word and mi_crawler_web_info_tag
df_a = spark.table("ml_develop_catalog.ml_idtt_004_dev.mi_key_word")
df_b = spark.table("ml_develop_catalog.ml_idtt_004_dev.mi_crawler_web_info_tag")

# COMMAND ----------

# MAGIC %md
# MAGIC - 每次執行清除 tag 資料，重新貼標
# MAGIC - 讀取 key workd

# COMMAND ----------

# 清除 tag 資料
df_b = df_b.withColumn("tag", F.lit(""))

# Collect all keywords into a list
keywords = df_a.select(F.collect_list("key_word")).first()[0]

print(keywords)

# COMMAND ----------

# MAGIC %md
# MAGIC - prod_title, content 內有 key_word 就加 tag

# COMMAND ----------


def update_tag_udf(keywords):
    def update_tag(title, content, tag):
        updated_tag = tag if tag else ""
        for keyword in keywords:
            if keyword in title or keyword in content:
                if len(updated_tag) > 1:
                    updated_tag += ',' + keyword
                else:
                    updated_tag += keyword

        return updated_tag.strip()            

    return F.udf(update_tag, StringType())

df_b_updated = df_b.withColumn(
    "tag", 
    update_tag_udf(keywords)(F.col("prod_title"), F.col("content"), F.col("tag"))
)

# COMMAND ----------

df_b_updated.write.mode("overwrite").saveAsTable("ml_develop_catalog.ml_idtt_004_dev.mi_crawler_web_info_tag")
