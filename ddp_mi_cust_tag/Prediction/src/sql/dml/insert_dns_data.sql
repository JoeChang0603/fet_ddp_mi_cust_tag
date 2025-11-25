INSERT INTO {{ character_label_table }}
SELECT
     a.imsi             as imsi
    ,a.domain           as domain
    ,a.weburl           as weburl
    ,null               as weburl_seq_num
    ,1                  as mi_tag_ctlg_lvl
    ,'{{ dic_number }}' as mi_tag_ctlg
    ,COUNT(*)           as weburl_brws_cnt
    ,'{{ dic_tag }}'    as web_kywrd
    ,'{{ end_date }}'   as brws_dt
    ,a.data_dt          as data_dt
FROM {{ tp_filter_urls }} a
join {{ tp_mesh_domain_ref }} as b on a.domain = b.domain and b.dic_tag = '{{ dic_tag }}'
WHERE a.data_dt = '{{ txdate }}'
and not exists (select 1 from {{ character_label_table }} where a.weburl = weburl)
group by imsi, a.domain, weburl, weburl_seq_num, mi_tag_ctlg_lvl, mi_tag_ctlg, web_kywrd, brws_dt, data_dt