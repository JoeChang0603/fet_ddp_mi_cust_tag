from typing import List, Dict

predict_threshold = 0.5

filter_clause = """itype2 in ("電影院"
,"電視節目"
,"球賽"
,"電視台"
,"串流媒體-影片"
,"串流媒體-音樂"
,"體育節目"
,"戲劇"
,"電影"
)
"""

dns_domain_map: Dict[str, List[str]] = {
    "Netflix": ["www.netflix.com", "help.netflix.com"],
    "Disney+": ["www.disney.com", "www.disneyplus.com", "www.disney.com.tw", "www.hulu.com"],
    "LINE TV": ["www.linetv.tw"],
    "愛奇藝": ["www.iqiyi.com", "m.iqiyi.com", "tw.iqiyi.com", "www.iq.com", "m.tw.iqiyi.com"],
    "My Video": ["myvideo.net.tw"],
    "FriDay 影音": ["video.friday.tw"],
    "Hami Video": ["hamivideo.hinet.net", "www.cpbltv.com"],
    "Litv": ["www.litv.tv"],
    "KKTV": ["kktv.me"],  
    "HBO MAX": ["max.com"],  
    "Catch play": ["www.catchplay.com"],       
    "Prime Video": ["primevideo.com"], 
    "愛爾達": ["eltaott.tv", "www.elta.tv"], 
    "動畫瘋": ["ani.gamer.com.tw"], 
    "We TV": ["wetv.vip"], 
    "Youtube": ["www.youtube.com", "youtube.com","m.youtube.com"], 
    "威秀影城": ["www.vscinemas.com.tw"], 
    "開眼電影網": ["www.atmovies.com.tw"], 
    "LINE MUSIC": ["music-tw.line.me"], 
    "哈拉影城": ["www.halarcity.com"], 
    "企鵝體育": ["m.live.qq.com"], 
    "bilibili": ["www.bilibili.com", "m.bilibili.com"], 
    "公共電視": ["web.pts.org.tw"], 
    "緯來電視網": ["m.vl.com.tw"], 
    "土豆視頻": ["www.tudou.com"], 
    "劇迷": ["gimytv.ai", "gimytw.cc", "gimy.tv"], 
    "優酷": ["www.youku.com", "m.youku.com"], 
    "國賓影城": ["www.ambassador.com.tw"], 
    "新民生戲院": ["www.minshen.com.tw"], 
    "美麗華戲院": ["www.miramarcinemas.tw"], 
    "ESPN": ["www.espn.com", "m.espn.com", "www.espncricinfo.com"], 
    "Vimeo": ["vimeo.com"], 
    "360影視": ["www.360kan.com"], 
    "光點華山": ["www.spot-hs.org.tw"], 
    "騰訊影視": ["v.qq.com"], 
    "搜狐視頻": ["tv.sohu.com"], 
    "QQ音樂": ["y.qq.com"], 
    "秀泰影城": ["www.showtimes.com.tw"],
    "緯來體育台": ["sport.videoland.com.tw"],
    "yy直播": ["www.yy.com"],
    "IMDb": ["m.imdb.com"],
    "Deezer": ["www.deezer.com"],
    "Kkbox": ["ssl.kkbox.com", "kma.kkbox.com"],
    "美麗新影城": ["www.miranewcinemas.com"],
    "公視": ["www.pts.org.tw"],
    "KMPlayer": ["www.kmplayer.com"],
    "樂聲影城": ["www.luxcinema.com.tw"],
    "新唐人亞太台": ["ntdtv.com.tw", "www.ntdtv.com.tw"],
    "日日新影城": ["www.srm.com.tw"],
    "Last.fm": ["www.last.fm"],
    "NAVER TV": ["tv.naver.com"],
    "光點電影館": ["www.spot.org.tw"],
    "百老匯影城": ["www.broadway-cineplex.com.tw"],
    "皮克直播": ["tw.pikolive.com"],
    "樂視視頻": ["www.le.com", "m.le.com"],
    "大愛電視": ["www.daai.tv"],
    "Spotify": ["open.spotify.com"],
    "南台影城": ["www.nt-movie.com.tw"],
    "時代數位3D影城": ["www.timescinema.com.tw"],
    "U2電影館": ["www.u2mtv.com"],
    "MixerBox": ["www.mixerbox.com", "www.mbplayer.com"],
    "芒果tv": ["www.mgtv.com"],
    "大藝娛樂": ["www.a-star.com.tw"],
    "日新戲院": ["www.ilanmovie.com"],
    "喜樂時代影城": ["ksml.centuryasia.com.tw"],
    "三立電視台": ["www.settv.com.tw"],
    "天台影城": ["www.t-movies.com.tw"],
    "Street Voice": ["wtw.streetvoice.com"],
    "八大電視台": ["www.gtv.com.tw"],
}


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
#     "www.linetv.tw",                     #Line TV
#     "iq.com",                            #愛奇異
#     "myvideo.net.tw",                    #MyVideo
#     "video.friday.tw",                   #Friday影音
#     "hamivideo.hinet.net",               #Hami Video
#     "www.litv.tv",                       #LiTV
#     "kktv.me",                           #KKTV
#     "catchplay.com",                     #CATCHPLAY
#     "wetv.vip",                          #WeTV
#     "eltaott.tv",                        #愛爾達
#     "gimy.ai",                           #Gimy 劇迷
#     "777tv.ai",                          #小鴨影音
#     "pttplay.cc",                        #PTT Play
#     "chinaq.fun",                        #ChinaQ
#     "8maple.tv",                         #楓林網
#     "hanjukankan.com",                   #韓劇看看
#     "99kubo.cc",                         #99酷播
#     "ani.gamer.com.tw",                  #巴哈姆特
#     "www.4gtv.tv",                       #四季TV
#     "www.ptsplus.tv",                    #PTS+ 公視+
#     "www.youku.com",                     #YOUKU優酷
#     "www.youtube.com.tw",  # YouTube TW
#     "www.skysports.com",  # Sky Sports
#     "www.kmplayer.com",  # KMPlayer
#     "www.zhangyu.tv",  # 章鱼影院
#     "www.bigspeedpro.com",  # www.bigspeedpro.com
#     "m.v.sogou.com",  # 搜狗视频 手機版
#     "www.iwara.tv",  # Iwara
#     "m.kan300.com",  # 看撒动漫
#     "vimeo.com",  # Vimeo影音平台
#     "music.goodtv.tv",  # GOOD TV 好音樂
#     "www.yue365.com",  # 365音乐网
#     "foolidiot.lnk.to",  # Linkfire
#     "pttplay.net",  # PttPlay線上看
#     "www.narutom.com",  # 火影忍者中文网
#     "www.lohas.cce.tw",  # 樂活TV
#     "www.iyf1.tv",  # 爱壹帆
#     "www.kankanwu.com",  # 看看屋
#     "www.66ys.tv",  # 66影视网
#     "youtube.com",  # YouTube
#     "www.qie.tv",  # 企鹅直播
#     "www.diyidan.com",  # 第一弹官网
#     "www.ktvxg.com",  # KTV新歌网
#     "vidol.tv",  # 三立 Vidol
#     "www.maxbaytw.com",  # 小白影音
#     "www.mixerbox.com",  # MixerBox
#     "www.vigortv.net",  # VIGOR 網路電視
#     "gimy.one",  # 劇迷Gimy
#     "www.35td.com",  # 玄天影视
#     "www.19loutxt.com",  # 19楼TXT
#     "www.hulu.com",  # Hulu
#     "kktvhelp.zendesk.com",  # KKTV 服務中心
#     "www.justwatch.com",  # JustWatch
#     "m.kankanwu.com",  # 看看屋 手机版
#     "gimys.tv",  # Gimy 劇迷線上看
#     "play.anghami.com",  # Anghami
#     "www.imbc.com",  # iMBC
#     "m.kugou.com",  # 酷狗音乐 手機版 CN
#     "m.vlive.tv",  # V LIVE 手機版
#     "modweb.cht.com.tw",  # MOD Web
#     "www.bilibili.com",  # 哔哩哔哩
#     "guide.streetvoice.com",  # StreetVoice
#     "www.spooncast.net",  # Spoon
#     "www.genie.co.kr",  # 지니
#     "www.tvapk.net",  # 电视家
#     "www.92flvtv.com",  # 92flvtv-韓劇線上看
#     "8maple.it",  # 楓林網- 線上看片
#     "gimy.video",  # Gimy TV 劇迷影音
#     "www.4gtv.tv",  # 四季線上4gTV
#     "www.aiscore.com",  # AiScore
#     "tv.wfuapp.com",  # TV 線上看電視
#     "www.zhiboche5.com",  # 直播车
#     "tw.pikolive.com",  # PikoLive 皮克直播
#     "www.jango.com",  # Jango
#     "www.tlkg.com",  # 天籁K歌
#     "m.haolingsheng.com",  # 好鈴聲
#     "www.youtubekids.com",  # YouTube Kids
#     "www.jijidown.com",  # 唧唧
#     "www.soribada.com",  # 소리바다
#     "gimy.app",  # Gimy TV 劇迷
#     "momovod.app",  # MoMoVOD
#     "m.egame.qq.com",  # 企鵝電競
#     "tv.google",  # Google TV
#     "gimytw.cc",  # Gimy TV
#     "www.mbcplus.com",  # MBC PLUS
#     "www.360kan.com",  # 360影视
#     "www.ccfunny.com",  # 新奇好笑影片
#     "www.njysjzx.com",  # 悠久影院
#     "gimy123.com",  # 劇迷Gimy
#     "www.duboku.tv",  # 独播库
#     "www.lang.live",  # 浪Live直播
#     "www.dygang.com",  # 电影港
#     "www.funshion.com",  # 风行网
#     "8maple.io",  # 楓林網
#     "m.live.qq.com",  # 企鹅直播 手機版
#     "www.taiwanplus.com",  # TaiwanPlus
#     "www.myself-bbs.com",  # Myself 動漫
#     "www.o8tv.com",  # 555电影
#     "www.pandora.tv",  # 판도라TV
#     "gimy.co",  # gimy劇迷
#     "www.lambingan.su",  # Lambingan
#     "www.ptsplus.tv",  # 公視+｜公視OTT影音平台
#     "dramasq.com",  # DramasQ
#     "www.ahtv.cn",  # 中国安徽网络电视
#     "shrek.6.cn",  # 六间房
#     "www.last.fm",  # Last.fm
#     "www.iyf.tv",  # 爱壹帆
#     "m.acfun.cn",  # AcFun
#     "www.mbplayer.com",  # MixerBox OnePlayer
#     "www.kugou.com",  # 酷狗音乐
#     "piko.live",  # PikoLive 皮克直播
#     "www.qiuxiaoshuo.com",  # 求小说网
#     "www.liveme.com",  # LiveMe
#     "music.fetnet.net",  # Friday Music
#     "www.gagaoolala.com",  # GagaOOLala
#     "faintv.com.tw",  # FainTV 歡樂看
#     "www.wasu.cn",  # 华数TV全网影视
#     "www.youyiya.com",  # 友誼影視
#     "ani.gamer.com.tw",  # 巴哈姆特 動畫瘋
#     "www.8gdyhd.com",  # 八哥网
#     "www.gtp.tw",  # GuitarPu吉他譜
#     "www.novipnoad.com",  # NO视频
#     "www.bigo.tv",  # BIGO LIVE
#     "s-webtv.svc.litv.tv",  # LiTV
#     "www.channel4.com",  # Channel 4
#     "gimy.ai",  # Gimy 劇迷
#     "www.9158.com",  # 9158-美女视频
#     "m.ijq.tv",  # 愛劇情
#     "www.17365vod.com",  # 365影視大全
#     "www.movieffm.net",  # Movieffm電影線上看
#     "www.9ku.com",  # 九酷音乐网
#     "www.777drama.cc",  # 小鴨影音
#     "m.imgur.com",  # Imgur
#     "www.adintrend.com",  # ADintrend HD
#     "www.loldytt.com",  # LOL电影天堂
#     "www.18jh.com",  # 來一發影院
#     "www.kuaishou.com",  # 快手
#     "www.allsharer.com",  # 新奇好笑影片
#     "www.youtube.com",  # YouTube
#     "imaple.app",  # 楓林網
#     "www.6.cn",  # 六间房
#     "www.d1-dm.com",  # D1-DM 第一動漫
#     "www.dramaq.com.tw",  # DramaQ 線上看
#     "www.nfl.com",  # NFL
#     "www.gimy.moe",  # Gimy TV 劇迷
#     "imedia.culture.tw",  # 文化部 iMedia
#     "m.yizhibo.com",  # 一直播 手機版
#     "www.pangzitv.com",  # 胖子视频
#     "www.inmi.app",  # inmi 映迷
#     "www.youmaker.com",  # Youmaker Home
#     "video.friday.tw",  # friday影音
#     "home.elelive.net",  # 小象直播
#     "www.hulkshare.com",  # HulkShare
#     "www.5dy14.cc",  # 555电影
#     "www.qvod25.com",  # 25电影网
#     "www.fun.tv",  # 风行网
#     "www.flvcd.com",  # FLVCD
#     "777tv.app",  # 小鴨影音
#     "music.apple.com",  # Apple Music
#     "188mv.com",  # 白嫖者联盟
#     "www.kan300.com",  # 看撒动漫网
#     "omusic.friday.tw",  # Friday音樂
#     "v.sogou.com",  # 搜狗视频
#     "www.showself.com",  # 秀色直播
#     "www.dm010.com",  # 010动漫之家
#     "tv.apple.com",  # Apple TV
#     "wetv.vip",  # Ｗetv
#     "www.ximalaya.com",  # 喜马拉雅FM在线听书电台
#     "tv.sohu.com",  # 搜狐视频
#     "m.pandora.tv",  # Pandora.TV 手機版
#     "www.taiwantv.co",  # TAIWAN TV
#     "www.faintv.com.tw",  # 歡樂看 Fain TV
#     "www.baymaxvod.com",  # 小白影音
#     "www.cosdao.com",  # 动漫岛
#     "m.pptv.com",  # PP视频 手機版
#     "www.mecuo.com",  # CK免費電影網
#     "m.tv.sohu.com",  # 搜狐视频 手機版
#     "open.spotify.com",  # Spotify Web Player
#     "disney.api.edge.bamgrid.com",  # Disney+的API
#     "webttv.svc.litv.tv",  # LiTV
#     "music.youtube.com",  # YouTube Music
#     "www.myvidster.com",  # MyVidster
#     "www.fun-tv.net",  # FUNTV-线上看
#     "www.manmankan.com",  # 漫漫看
#     "www.foxsports.com",  # FOX Sports
#     "dramasq.cc",  # DramasQ
#     "www.dytt8.net",  # 电影天堂
#     "www.17sing.tw",  # 歡歌App
#     "odysee.com",  # Odysee
#     "m.52pili.com",  # 紫茏天布袋戏
#     "www.bilibilijj.com",  # 唧唧
#     "www.91ttx.com",  # 91天天电影网
#     "m.v.baidu.com",  # 百度视频 手機版
#     "www.primevideo.com",  # Prime Video
#     "www.cpbltv.com",  # CPBLTV
#     "www.1905.com",  # 电影网_1905.com
#     "www.pptv.com",  # PP视频
#     "www.dayi.ca",  # 达意网
#     "www.gvodbox.com",  # GvodBox
#     "www.dy2018.com",  # 电影天堂
#     "streetvoice.com",  # StreetVoice街聲
#     "gimy.su",  # Gimy 劇迷
#     "m.video.360kan.com",  # 360影视 手機版
#     "www.xodm.net",  # 旋風TV
#     "www.faintv.tv",  # 歡樂看 Fain TV
#     "m.letv.com",  # 乐视视频 手機版
#     "www.rockitfan.com",  # Rock it Fan
#     "17.live",  # 17LIVE
#     "www.gangqinpu.com",  # 虫虫钢琴
#     "www.12530.com",  # www.12530.com
#     "www.woxiu.com",  # 我秀
#     "moov.hk",  # MOOV
#     "www.yizhibo.com",  # 一直播
#     "www.laifeng.com",  # 来疯
#     "www.nhaccuatui.com",  # NhacCuaTui
#     "gimy.tv",  # Gimy TV 剧迷影视
#     "www.x796.tv",  # UThome直播
#     "drama.pili.com.tw",  # 霹靂網
#     "www.verycd.com",  # 电驴大全
#     "www.qobuz.com",  # Qobuz
#     "m.idm.cc",  # 愛動漫
#     "www.btdx8.com",  # 比特大雄
#     "m.bilibili.com",  # bilibili 手機版
#     "play.kkbox.com",  # KKBOX Web Player
#     "777tv.ai",  # 小鴨影音
#     "www.yinyuetai.com",  # 音悦Tai
#     "streetvoice.cn",  # StreetVoice CN
#     "www.mywenxue.com",  # 墨缘文学网
#     "www.molinmusic.com",  # Molin音乐网
#     "www.baofeng.com",  # 暴风影音
#     "www.ofiii.com",  # ofiii 歐飛
#     "www.tv99.tv",  # TV99.TV
#     "www.bug321.com",  # 八哥小說網
#     "m.funshion.com",  # 风行网 手機版
#     "www.mlbstream.me",  # Live MLB Stream
#     "m.9ku.com",  # 九酷音乐网 手機版
#     "m.y3600.com",  # m.y3600.com
#     "v.qq.com",  # 腾讯 视频
#     "mobile.bigo.tv",  # BIGO LIVE 手機版
#     "tv.naver.com",  # NAVER TV
#     "www.ku6.com",  # 酷6网
#     "www.deezer.com",  # Deezer
#     "www.95xiu.com",  # 95秀
#     "www.music-cool.tw",  # 音樂庫
#     "www.zhiboba.cc",  # CC直播吧
#     "faintv.page.link",  # 歡樂看 Fain TV 宣傳連結
#     "321tw.com",  # 韓劇網
#     "m.bugs.co.kr",  # BUGS!
#     "kortw.com",  # 韓劇網
#     "m.fun.tv",  # 风行网 手機版
#     "www.yy.com",  # YY-全球领先的互动直播平台
#     "m.56.com",  # 56网 手機版
#     "m.soribada.com",  # 소리바다 모바일웹
#     "tidal.com",  # TIDAL
#     "www.meme.chat",  # MeMe直播
#     "www.4399youpai.com",  # 游拍
#     "www.lib.video",  # iVideo 教育影音公播網
#     "gimy.im",  # Gimy 劇迷
#     "www.gimys.app",  # Gimy APP 剧迷
#     "music-tw.line.me",  # LINE Music
#     "www.80s.tw",  # 80s电影网
#     "www.56.com",  # 56网
#     "dramasq.biz",  # 陸劇DramasQ
#     "www.jointmovies.com",  # 想映電影院
#     "www.yxdm.tv",  # 怡萱动漫
#     "m.321tw.com",  # 韓劇網
#     "www.17365mv.com",  # 小鴨影音
#     "hamivideo.hinet.net",  # Hami Video
#     "www.newtabtv.com",  # New Tab TV
#     "m.youtube.com",  # YouTube 手機版
#     "www.acfun.cn",  # AcFun弹幕视频网
#     "kortw.net",  # 韓劇網
#     "4gtv.tv",  # 四季線上4gTV
#     "www.gaoxiaohaha.com",  # Youtube中文搞笑影片
#     "www.1ting.com",  # 一听音乐网
#     "www.longzhu.com",  # 龙珠直播
#     "www.playmusic.tw",  # PlayMusic音樂社群網站
#     "inhome.com.tw"  # InHome
]
