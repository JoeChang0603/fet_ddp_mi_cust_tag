import os
from jinja2 import Environment, FileSystemLoader
from .logger import get_logger

logger = get_logger(__name__)

def jinja2_client():
    """
    建立並回傳 Jinja2 的 Environment 物件，
    用來載入並渲染 SQL 模板。
    """
    here = os.path.dirname(__file__)       

    template_dir = os.path.abspath(os.path.join(here, "../sql"))
    logger.info("初始化 Jinja2 環境，從以下路徑載入模板：%s", template_dir)

    return Environment(
        loader=FileSystemLoader(template_dir),
        trim_blocks=True,
        lstrip_blocks=True,
    )
