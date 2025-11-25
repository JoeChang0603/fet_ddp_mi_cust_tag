insert into {{ target_table }}
select distinct
     url_tb.weburl    as weburl
    ,title            as web_title
    ,content          as web_cntnt
    ,predicted_label  as predict_val
    ,predicted_scores as predict_score
    ,web              as mi_tag_src
    ,'{{ dic_tag }}'  as dic_tag
    ,url_tb.data_dt   as data_dt
from {{ source_table }} src
inner join {{ tp_mi_url_table }} url_tb
on src.prod_url = url_tb.crawl_weburl
where url_tb.data_dt = '{{ txdate }}'
;