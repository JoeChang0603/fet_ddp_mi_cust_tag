from enum import Enum

class Topics(str, Enum):
    """
    主題名稱列舉（英文 Key 對應繁體中文）。
    
    欄位：
      shopping — 購物
      travel   — 旅遊
      ott      — 影視
      showcase — 展演活動
      media    — 新聞媒體
    """
    shopping = "購物"      # 購物主題
    travel   = "旅遊"      # 旅遊主題
    ott      = "OTT"      # OTT／影視主題
    showcase = "展演活動"  # 展演活動主題
    media    = "新聞媒體"  # 新聞媒體主題
    
    def __str__(self) -> str:
        """
        回傳該列舉成員的繁體中文名稱。
        """
        return self.value

class TopicNumber(Enum):
    """
    主題編號列舉（英文 Key 對應數字編號字串）。
    
    欄位：
      shopping — "100"
      travel   — "200"
      ott      — "300"
      showcase — "400"
      media    — "500"
    """
    shopping = "100"  # 購物主題編號
    travel   = "200"  # 旅遊主題編號
    ott      = "300"  # OTT／影視主題編號
    showcase = "400"  # 展演活動主題
    media    = "500"  # 新聞媒體主題
    
    def __str__(self) -> str:
        """
        回傳該列舉成員的編號字串。
        """
        return self.value