INSERT TABLE {{ target_table }}
SELECT
    page_source            AS domain,
    url                    AS weburl,
    status_code            AS crawler_resp_stat_cde,
    '{{ mi_tag_grp }}'     AS mi_tag_grp,
    '{{ txdate }}'         AS data_dt
FROM {{ source_table }}
{% if where_condition %}
WHERE {{ where_condition }}
{% endif %}
;