import pandas as pd
import pyspark.sql.functions as F
import re
from typing import List, Optional, Union
from pyspark.sql import DataFrame
from .spark import create_spark_session
from .logger import get_logger

spark = create_spark_session()
logger = get_logger(__name__)

def sql(query: str):
    """
    執行一段 Spark SQL 查詢，並在日誌中記錄查詢語句及預覽結果。
    """
    logger.info("執行 SQL：\n%s", query.lstrip())
    result = spark.sql(query)
    result.show()
    return result

def sql_to_pandas_df(query: str) -> pd.DataFrame:
    """
    執行一段 Spark SQL 查詢，顯示查詢結果，並回傳 Pandas DataFrame。
    """
    # 因 sql() 已 show()，這裡直接轉換
    df = sql(query).toPandas()
    logger.debug("已將 Spark DataFrame 轉為 Pandas DataFrame，共 %d 筆資料", len(df))
    return df

def sql_to_spark_df(query: str) -> DataFrame:
    """
    執行一段 Spark SQL 查詢，顯示查詢結果，並回傳 Spark DataFrame。
    """
    df = sql(query)
    #logger.debug("已執行 Spark SQL 查詢，返回 Spark DataFrame，共 %d 筆資料", df.count())
    return df

def sql_to_temp_view(
    query: str, 
    view_name: str
):
    """
    執行 SQL 查詢，並將結果註冊為暫存檢視表（Temp View）。
    """
    df = sql_to_spark_df(query)
    df.createOrReplaceTempView(view_name)
    logger.info("已註冊暫存檢視表 '%s'", view_name)

def pandas_df_to_delta_table(
    df: DataFrame, 
    table_name: str, 
    mode: str = "append"
):
    """
    將 Pandas DataFrame 寫入 Delta 表格。
    """
    df = spark.createDataFrame(df)
    df.write.format("delta").mode(mode).saveAsTable(table_name)
    logger.info("%s 資料寫入 Delta 表 %s 成功", mode.capitalize(), table_name)


def pandas_df_to_spark_df(df: pd.DataFrame) -> DataFrame:
    """
    將 Pandas DataFrame 轉換為 Spark DataFrame。
    """
    sdf = spark.createDataFrame(df)
    #logger.debug("已將 Pandas DataFrame 轉為 Spark DataFrame，共 %d 筆資料", sdf.count())
    return sdf

def spark_df_to_pandas_df(df: DataFrame) -> pd.DataFrame:
    """
    將 Spark DataFrame 轉換為 Pandas DataFrame。
    """
    pdf = df.toPandas()
    logger.debug("已將 Spark DataFrame 轉為 Pandas DataFrame，共 %d 筆資料", len(pdf))
    return pdf

def spark_df_to_delta_table(
    df: DataFrame, 
    table_name: str, 
    mode: str = "append"
):
    """
    將 Spark DataFrame 寫入 Delta 表格。
    """
    df.write.format("delta").mode(mode).saveAsTable(table_name)
    logger.info("%s 資料寫入 Delta 表 %s 成功", mode.capitalize(), table_name)

def spark_df_filter_df_by_patterns(
    df: DataFrame,
    filter_list: List[str],
    filter_column: str,
    exclude: bool = True
) -> DataFrame:
    """
    根據指定的字串列表，在指定欄位上執行單次正則匹配過濾。

    :param df:            要過濾的 Spark DataFrame
    :param filter_list:   要匹配的字串清單
    :param filter_column: 欄位名稱
    :param exclude:       True 表示保留匹配的列；False 表示排除匹配的列
    :return:              過濾後的 DataFrame
    """
    if not filter_list:
        logger.info("filter_list 為空，跳過過濾")
        return df

    # escape 並合併成單一的 regex pattern
    escaped = [re.escape(s) for s in filter_list]
    pattern = "|".join(escaped)
    mode = "保留" if exclude else "排除"
    logger.info("%s欄位 [%s] 中匹配的資料", mode, filter_column)

    if exclude:
        filtered = df.filter(~F.col(filter_column).rlike(pattern))
    else:
        filtered = df.filter(F.col(filter_column).rlike(pattern))

    # count_before = df.count()
    # count_after = filtered.count()
    # logger.debug("過濾前 %d 筆，過濾後 %d 筆", count_before, count_after)

    return filtered

def table_filter_get_spark_df_column_value(
    table: str, 
    filter_column: str,
    value: str,
    select_column: str, 
) -> DataFrame:
    """
    根據指定欄位與值過濾 Delta 表，並選取單一欄位，回傳 Spark DataFrame。
    """
    df = (
        spark.table(table)
        .filter(F.col(filter_column) == value)
        .select(select_column)
    )
    logger.info(
        "已過濾表 %s，條件 %s = %s",
        table, filter_column, value
    )
    # logger.debug(
    #     "已過濾表 %s，條件 %s = %s，結果 %d 筆資料",
    #     table, filter_column, value, df.count()
    # )
    return df
    