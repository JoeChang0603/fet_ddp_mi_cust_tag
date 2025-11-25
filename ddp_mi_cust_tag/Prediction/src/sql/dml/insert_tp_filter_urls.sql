INSERT INTO {{ target_table }}
SELECT
    a.imsi,
    a.domain,
    a.weburl,
    a.crawl_weburl,
    a.brws_tm,
    b.weburl_seq_num,
    c.mi_tag_ctlg_lvl,
    CAST(b.predict_val AS INT)    AS mi_tag_ctlg,
    b.web_kywrd,
    '{{ txdate }}' AS data_dt
FROM {{ temp_table }} AS a
LEFT JOIN {{ normal_label_table }} AS b
  ON a.crawl_weburl = b.weburl
LEFT JOIN {{ rf_bu_target_table }} AS c
  ON b.predict_val = c.mi_tag_ctlg
WHERE a.validity = "Valid"