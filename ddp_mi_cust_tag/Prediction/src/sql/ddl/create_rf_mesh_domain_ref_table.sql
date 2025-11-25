CREATE TABLE IF NOT EXISTS {{ table_name }} (
    dic_tag            STRING   COMMENT 'MI標籤主題',
    domain             STRING   COMMENT '網域名稱(domain name)',
    name               STRING   COMMENT '網域中文名稱'
)
USING DELTA
{% if table_comment %}
COMMENT '{{ table_comment }}'
{% endif %}
;
