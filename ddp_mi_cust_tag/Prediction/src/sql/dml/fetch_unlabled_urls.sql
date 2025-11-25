select
    a.imsi,
    a.domain,
    a.weburl,
    a.crawl_weburl,
    a.brws_tm,
    b.weburl_seq_num,
    c.mi_tag_ctlg_lvl,
    cast(b.predict_val as int) as mi_tag_ctlg,
    b.web_kywrd,
    a.data_dt
from {{ tp_filter_urls }} as a
inner join {{ normal_label_table }} as b
    on a.crawl_weburl = b.weburl
inner join {{ rf_bu_target_table }} as c
    on b.predict_val = c.mi_tag_ctlg
where a.mi_tag_ctlg is null
and a.data_dt = '{{ txdate }}'
;