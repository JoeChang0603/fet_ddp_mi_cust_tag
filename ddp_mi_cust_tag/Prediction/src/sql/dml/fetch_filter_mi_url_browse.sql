SELECT
     a.k1         as imsi
    ,a.org_domain as domain
    ,a.url        as weburl
    ,a.end_time   as brws_tm
FROM {{ mi_url_brwsr_table }} a
join {{ tp_mesh_domain_ref }} as b on a.domain = b.domain and b.dic_tag = '{{ dic_tag }}'
WHERE a.end_date = '{{ end_date }}'
and a.url <> 'na'
and k1 is not null
and not exists (select 1 from {{ mi_url_4XX_table }} where mi_tag_grp = '{{ dic_tag }}'and a.url = weburl) --Filter URL by 4xx URL名單
and not exists (select 1 from {{ mi_url_5XX_table }} where mi_tag_grp = '{{ dic_tag }}' and a.url = weburl) --Filter URL by 5xx URL名單
and not exists (select 1 from {{ human_labeling_table }} where mi_tag_grp = '{{ dic_tag }}' and a.url = weburl) --Filter URL by 模型分數<0.55 URL
;