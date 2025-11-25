SELECT
    CASE WHEN mi_tag_ctlg IS NULL THEN 0 ELSE 1 END AS tag_group,
    COUNT(DISTINCT imsi)       AS distinct_person_id,
    COUNT(DISTINCT weburl)     AS distinct_url,
    COUNT(*)                   AS total_count
FROM {{ tp_mi_url_table }}
where data_dt = '{{ txdate }}'
GROUP BY 1
;