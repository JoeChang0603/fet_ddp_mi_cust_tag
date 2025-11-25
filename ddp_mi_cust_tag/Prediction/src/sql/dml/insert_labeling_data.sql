INSERT INTO {{ character_label_table }}
SELECT
    a.imsi,
    a.domain,
    a.weburl,
    a.weburl_seq_num,
    a.mi_tag_ctlg_lvl,
    a.mi_tag_ctlg,
    a.weburl_brws_cnt,
    a.web_kywrd,
    a.brws_dt,
    '{{ txdate }}' AS data_dt
FROM (
    SELECT
        imsi,
        domain,
        weburl,
        crawl_weburl,
        weburl_seq_num,
        mi_tag_ctlg_lvl,
        mi_tag_ctlg,
        COUNT(*)       AS weburl_brws_cnt,
        web_kywrd,
        DATE(brws_tm)  AS brws_dt
    FROM {{ tp_mi_url_table }}
    WHERE mi_tag_ctlg IS NOT NULL
    and data_dt = '{{ txdate }}'
    GROUP BY
        imsi,
        domain,
        weburl,
        crawl_weburl,
        weburl_seq_num,
        mi_tag_ctlg_lvl,
        mi_tag_ctlg,
        web_kywrd,
        DATE(brws_tm)
) AS a
LEFT JOIN {{ character_label_table }} AS b
  ON a.imsi    = b.imsi
 AND a.crawl_weburl  = b.weburl
 AND a.brws_dt = b.brws_dt
WHERE b.imsi IS NULL