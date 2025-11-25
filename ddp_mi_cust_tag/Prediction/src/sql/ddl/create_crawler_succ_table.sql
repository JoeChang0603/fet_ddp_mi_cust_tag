CREATE TABLE IF NOT EXISTS {{ table_name }} (
    url         STRING,
    status_code BIGINT,
    prod_title  STRING,
    content     STRING,
    etl_date    STRING
)
USING DELTA
{% if table_comment %}
COMMENT '{{ table_comment }}'
{% endif %}
;