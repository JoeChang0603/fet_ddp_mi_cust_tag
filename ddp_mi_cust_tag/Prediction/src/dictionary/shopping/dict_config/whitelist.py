from typing import List, Dict

predict_threshold = 0.55

filter_clause = "name like '%購%' or (itype1 in ('精品與奢侈品','電子商務','科技與消費電子產品','服飾鞋包配件') and itype2 not in ('半導體','電腦軟體'))"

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

include_web: List[Dict[str, object]] = []