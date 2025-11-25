SELECT
    NULL                         AS label,
    prod_title                   AS title,
    url                          AS prod_url,
    content                      AS content,
    '{{ txdate1 }}_predict'      AS web
FROM {{ source_table }}
{% if filter_urls %}
WHERE {{ where_condition }}
{% endif %}
;