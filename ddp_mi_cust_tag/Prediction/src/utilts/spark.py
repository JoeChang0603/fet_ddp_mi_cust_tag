from pyspark.sql import SparkSession
from pyspark.dbutils import DBUtils
from .logger import get_logger

logger = get_logger(__name__)

def create_spark_session():
    """
    建立一個基本的 SparkSession。
    """
    logger.info("初始化基本 SparkSession")
    spark = SparkSession.builder.getOrCreate()
    logger.info("成功建立 SparkSession")
    return spark
  
def create_spark_delta_session():
    """
    建立一個具備 Delta Lake 支援的 SparkSession。
    """
    logger.info("初始化具 Delta Lake 支援的 SparkSession")
    spark = (
        SparkSession.builder
        .appName("FixCSVAndParseJSON")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .getOrCreate()
    )
    logger.info("成功建立具 Delta Lake 支援的 SparkSession")
    return spark

def get_dbutils():
    """
    取得 notebook 環境所需的 DBUtils 實例。
    """
    logger.info("取得 SparkSession 對應的 DBUtils 實例")
    dbutils = DBUtils(create_spark_session())
    logger.debug("已取得 DBUtils 實例：%r", dbutils)
    return dbutils