CREATE TABLE IF NOT EXISTS {{ table_name }} (
    weburl             STRING   COMMENT '網址',
    web_title          STRING   COMMENT '網頁標題',
    web_cntnt          STRING   COMMENT '網頁內容',
    predict_val        STRING   COMMENT '預測值(預測標籤)',
    predict_score      DOUBLE   COMMENT '預測分數',
    tag_src            STRING   COMMENT '標籤來源',
    web_kywrd          STRING   COMMENT '網頁關鍵字',
    weburl_seq_num     INT      COMMENT '網址序號',
    data_dt            DATE     COMMENT '資料日期',
    weburl_stat        STRING   COMMENT '網址狀態'
)
USING DELTA
{% if table_comment %}
COMMENT '{{ table_comment }}'
{% endif %}
;