from typing import List, Dict

predict_threshold = 0.55

filter_clause = """(
  name rlike '旅|民宿|飯店|酒店|旅館|樂園|遊輪|民泊|渡假|玩樂|好玩|農場|遊學|航空|機場|Trip|Travel|觀光|観光|訂房|夜市|遊世界|食遊|樂遊|遊記|藝遊|藝術節|音樂節|童玩節|博物館|美術館|自遊|自由行|溫泉|公園|海洋館|度假|KLOOK|露營|覽車|景點|博物|行館|休閒|遊趣|生態園|食尚|韓遊|天文館'
  OR itype1 rlike 'travel|旅'
  OR itype2 rlike 'travel|旅'
  OR domain like '%travel%')
  and name not rlike '服飾|公司|用品|買家|育兒|遊戲'
"""

exclude_file: List[Dict[str, object]] = [
    ".bmp",                 #bmp圖片
    ".jpeg",                #jpeg圖片
    ".jpg",                 #jpg圖片
    ".png",                 #png圖片
    ".gif",                 #gif圖片
    ".ico",                 #ico圖片
    ".mp3",                 #mp3影音
    ".mp4",                 #mp4影音
    ".flv",                 #Flash Video影音
    "livetech.shopee.tw",   #蝦皮直播
    "livestream.shopee.tw", #蝦皮直播
    ".doc",                 #doc檔案
    ".docx",                #docx檔案
    ".ppt",                 #ppt檔案
    ".pptx",                #pptx檔案
    ".xls",                 #xls檔案
    ".xlsx",                #xlsx檔案
    ".csv",                 #csv檔案
    ".pdf",                 #pdf檔案
    ".7z",                  #7z檔案
    ".zip",                 #zip檔案
    ".exe",                 #exe檔案
    ".css",                 #css檔案
    ".js"                   #javascript檔案
    ]

exclude_domain: List[Dict[str, object]] =[
    "wechat",                             #微信
    "weixin",                             #微信
    "weibo",                              #微博
    "baidu",                              #百度
    "facebook",                           #Facebook
    "whatsapp",                           #Whatsapp
    "ocsp.pki.goog",          
    "pdata.video.qiyi.com",           
    "dl.delivery.mp.microsoft.com",
    "ocsp.digicert.com",    
    "connectivitycheck.gstatic.com",        
    "xhscdn.com",                         #小紅書         
    "windowsupdate",                      #Windowsupdate
    "i.ytimg.com"          
]

include_web: List[Dict[str, object]] = [
]
