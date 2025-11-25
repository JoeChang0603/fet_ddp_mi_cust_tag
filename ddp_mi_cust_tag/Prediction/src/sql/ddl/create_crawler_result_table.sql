CREATE TABLE IF NOT EXISTS {{ table_name }} (
    url              STRING,
    status_code      BIGINT,
    title            STRING,
    body             STRING,
    page_source      STRING  
)
USING DELTA
{% if table_comment %}
COMMENT '{{ table_comment }}'
{% endif %}
;