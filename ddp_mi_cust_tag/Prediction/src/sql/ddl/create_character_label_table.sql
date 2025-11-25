CREATE TABLE IF NOT EXISTS {{ table_name }} (
    imsi               STRING   COMMENT 'IMSI',
    domain             STRING   COMMENT '網域名稱(domain name)',
    weburl             STRING   COMMENT '網址',
    weburl_seq_num     INTEGER  COMMENT '網址序號',
    mi_tag_ctlg_lvl    STRING   COMMENT 'MI 標籤目錄階層',
    mi_tag_ctlg        INTEGER  COMMENT 'MI 標籤目錄',
    weburl_brws_cnt    INTEGER  COMMENT '網址瀏覽次數',
    web_kywrd          STRING   COMMENT '網頁關鍵字',
    brws_dt            DATE     COMMENT '瀏覽日期',
    data_dt            DATE     COMMENT '資料日期'
)
USING DELTA
{% if table_comment %}
COMMENT '{{ table_comment }}'
{% endif %}
;