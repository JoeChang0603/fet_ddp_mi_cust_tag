CREATE TABLE IF NOT EXISTS {{ table_name }} (
    domain                   STRING       COMMENT '網域名稱(domain name)',
    weburl                   STRING       COMMENT '網址',
    crawler_resp_stat_cde    STRING       COMMENT '爬蟲回應狀態代碼',
    mi_tag_grp               STRING       COMMENT 'MI標籤主題',
    data_dt                  DATE         COMMENT '資料日期'
)
USING DELTA
{% if table_comment %}
COMMENT '{{ table_comment }}'
{% endif %}
;