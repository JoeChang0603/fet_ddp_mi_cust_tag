CREATE TABLE IF NOT EXISTS {{ table_name }} (
    weburl         STRING  COMMENT '網址',
    web_title      STRING  COMMENT '網頁標題',
    web_cntnt      STRING  COMMENT '網頁內容',
    predict_val    STRING  COMMENT '預測值(預測貼標)',
    predict_score  DOUBLE  COMMENT '預測分數',
    mi_tag_src     STRING  COMMENT 'MI貼標來源',
    mi_tag_grp     STRING  COMMENT 'MI標籤主題',
    data_dt        DATE    COMMENT '資料日期'
)
USING DELTA
{% if table_comment %}
COMMENT '{{ table_comment }}'
{% endif %}
;