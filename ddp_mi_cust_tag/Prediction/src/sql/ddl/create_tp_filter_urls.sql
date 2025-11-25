CREATE TABLE IF NOT EXISTS {{ table_name }} (
    imsi               STRING   COMMENT 'IMSI',
    domain             STRING   COMMENT '網域名稱(domain name)',
    weburl             STRING   COMMENT '網址',
    crawl_weurl        STRING   COMMENT '爬蟲網址',
    brws_tm            STRING   COMMENT '瀏覽日期時間',
    weburl_seq_num     INTEGER  COMMENT '網址序號',
    mi_tag_ctlg_lvl    STRING   COMMENT 'MI 標籤目錄階層',
    mi_tag_ctlg        INTEGER  COMMENT 'MI 標籤目錄',
    web_kywrd          STRING   COMMENT '網頁關鍵字',
    data_dt            DATE     COMMENT '資料日期'
)
USING DELTA
{% if table_comment %}
COMMENT '{{ table_comment }}'
{% endif %}
;