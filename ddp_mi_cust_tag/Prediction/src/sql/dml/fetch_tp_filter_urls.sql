SELECT
    *                
FROM {{ tp_mi_url_table }}
where data_dt = '{{ txdate }}'
;