import jieba
import jieba.analyse
import jieba.posseg as pseg
import opencc
from utilts.text_check import is_arabic_number
from utilts.logger import get_logger

logger = get_logger(__name__)

def extract_and_filter_keywords(
    text: str, 
    topK: int=8
):
    """
    從文本中提取關鍵詞，並根據詞性與是否為純數字進行過濾。

    :param text: 欲處理的文字內容
    :param topK: 提取關鍵詞的數量上限，預設為 8
    :return: 過濾後的關鍵詞，以空白分隔的字串
    """

    # 使用 OpenCC 將簡體轉為繁體
    converter = opencc.OpenCC('s2t')
    trad_text = converter.convert(text)
    logger.debug("已將原始文本轉為繁體：%s", trad_text)

    # 提取關鍵詞（不帶權重）
    keywords = jieba.analyse.extract_tags(trad_text, topK=topK, withWeight=False)
    logger.info("提取前 %d 個關鍵詞：%s", topK, keywords)

    filtered_keywords: list[str] = []
    for kw in keywords:
        # 過濾純阿拉伯數字
        if is_arabic_number(kw):
            logger.debug("過濾純數字關鍵詞：%s", kw)
            continue
        filtered_keywords.append(kw)

    logger.debug("過濾後關鍵詞列表：%s", filtered_keywords)

    result = " ".join(filtered_keywords)
    logger.info("最終關鍵詞字串：%s", result)
    return result