import re
from .logger import get_logger

logger = get_logger(__name__)

def is_arabic_number(word):
    """
    判斷詞語是否為阿拉伯數字（整數或浮點數）。
    """
    pattern = re.compile(r'^\d+(\.\d+)?$')  # 匹配整數和浮點數
    result = bool(pattern.match(word))
    logger.debug("is_arabic_number: 輸入字串 %r，結果 → %s", word, result)
    return result