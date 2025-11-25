from .spark import create_spark_session
from .logger import get_logger

logger = get_logger(__name__)

class DataCheck:
    """
    資料檢查工具類，提供檢查指定表格是否含有資料的功能。
    """

    def __init__(self):
        # 建立 SparkSession
        self.spark = create_spark_session()
        # 初始化 SQL 字串
        self.sql = "select count(*) from"

    def data_check(self, table: str, filter_sql: str = None):
        """
        執行資料檢查，計算 table 中符合 filter_sql 條件的資料筆數。
        
        :param table: 要檢查的表格名稱
        :param filter_sql: SQL 篩選條件 (包含前置的 ' where ...')
        """
        # 組合 SQL
        self.sql += f" {table}"
        if filter_sql:
            self.sql += filter_sql

        # 記錄執行的 SQL
        logger.debug("執行資料檢查 SQL：%s", self.sql)
        # 執行查詢並取得筆數
        data_count = self.spark.sql(self.sql).collect()[0][0]
        # 記錄查詢結果
        logger.info("表格 %s 篩選 [%s] 筆數：%d", table, filter_sql or "無", data_count)

        if data_count != 0:
            logger.info("資料檢查成功：%s 表格有 %d 筆符合條件的資料", table, data_count)
        else:
            logger.error("資料檢查失敗：%s 表格無符合條件的資料", table)
            raise ValueError(f"Data check failed: no data found in table {table}")

    def data_check_with_str_filter(self, table: str, filter_column: str, value: str):
        """
        使用字串條件進行資料檢查 (equals)。
        
        :param table: 要檢查的表格名稱
        :param filter_column: 篩選欄位名稱
        :param value: 要比對的字串值
        """
        # 組合字串型別的 filter SQL
        filter_sql = f" where {filter_column} = '{value}'"
        logger.debug("套用字串篩選條件：%s", filter_sql)
        self.data_check(table, filter_sql)

    def data_check_with_num_filter(self, table: str, filter_column: str, value):
        """
        使用數值條件進行資料檢查 (equals)。
        
        :param table: 要檢查的表格名稱
        :param filter_column: 篩選欄位名稱
        :param value: 要比對的數值
        """
        # 組合數值型別的 filter SQL
        filter_sql = f" where {filter_column} = {value}"
        logger.debug("套用數值篩選條件：%s", filter_sql)
        self.data_check(table, filter_sql)
        