import logging
from logging import Logger, StreamHandler, Formatter, Filter
from zoneinfo import ZoneInfo
from datetime import datetime
from typing import Optional, Dict

LEVEL_ICONS: Dict[int, str] = {
    logging.DEBUG:    "🐞",
    logging.INFO:     "✅",
    logging.WARNING:  "⚠️",
    logging.ERROR:    "❌",
    logging.CRITICAL: "💥",
}

class IconFilter(Filter):
    """
    自訂 Filter：在每筆日誌記錄中注入 icon 屬性，
    供 Formatter 輸出對應等級的 Emoji。
    """
    def filter(self, record):
        record.icon = LEVEL_ICONS.get(record.levelno, "")
        return True 

class TaipeiFormatter(Formatter):
    def __init__(self, fmt=None, datefmt=None):
        super().__init__(fmt, datefmt=datefmt)
        self.tz = ZoneInfo("Asia/Taipei")

    def formatTime(self, record, datefmt=None):
        # 用 record.created（Unix timestamp）+ Taipei TZ
        dt = datetime.fromtimestamp(record.created, self.tz)
        if datefmt:
            return dt.strftime(datefmt)
        # fallback to ISO
        return dt.isoformat()

def get_logger(
    name: Optional[str] = None,
    level: int = logging.INFO
) -> Logger:
    """
    取得並設定 Logger：
      - name：傳入模組名或類別名，通常使用 __name__；
      - level：日誌等級，預設為 INFO；
      - 如果該 Logger 尚未綁定任何 StreamHandler，就為其添加一個；
      - 為 handler 設定 Formatter 和 IconFilter。
    """
    logger = logging.getLogger(name or __name__)
    logger.setLevel(level)

    if not any(isinstance(h, StreamHandler) for h in logger.handlers):
        handler = StreamHandler()
        handler.setLevel(level)

        fmt_str = "🕒 %(asctime)s %(icon)s %(levelname)-8s [%(name)s] %(message)s"
        date_fmt = "%Y-%m-%d %H:%M:%S"
        handler.setFormatter(TaipeiFormatter(fmt_str, datefmt=date_fmt))

        handler.addFilter(IconFilter())

        logger.addHandler(handler)

    return logger