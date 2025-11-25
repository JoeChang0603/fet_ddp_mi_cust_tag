INSERT OVERWRITE TABLE {{ target_table }}
SELECT
    url          AS url,
    status_code  AS status_code,
    title        AS prod_title,
    body         AS content,
    '{{ txdate }}' AS etl_date
FROM {{ source_table }}
WHERE status_code like '2%'
;