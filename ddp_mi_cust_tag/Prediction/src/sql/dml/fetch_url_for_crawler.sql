SELECT DISTINCT
    crawl_weburl AS url
FROM {{ tp_mi_url_table }}
WHERE mi_tag_ctlg IS NULL
and data_dt = '{{ txdate }}'
;