WITH urls AS (
  SELECT DISTINCT
      a.weburl                 AS weburl,
      DATE('{{ end_date }}') AS brws_dt
  FROM {{ tp_filter_urls }} a
  JOIN {{ tp_mesh_domain_ref }} b
    ON a.domain = b.domain AND b.dic_tag = '{{ dic_tag }}'
  WHERE DATE(a.data_dt) = DATE('{{ txdate }}')
    AND a.weburl <> 'na'
    AND NOT EXISTS (
        SELECT 1 
        FROM {{ character_label_table }} c
        WHERE a.weburl = c.weburl
      )
    AND EXISTS (
        SELECT 1
        FROM {{ mi_url_4xx_table }} d
        WHERE a.weburl = d.weburl
      )
    OR EXISTS (
          SELECT 1
          FROM {{ mi_url_5xx_table }} e
          WHERE a.weburl = e.weburl
        )
)

MERGE INTO {{ character_label_table }} AS tgt
USING urls AS src
  ON  tgt.weburl = src.weburl
  AND tgt.brws_dt = src.brws_dt
WHEN MATCHED THEN
  UPDATE SET
    tgt.weburl_seq_num = 1,
    tgt.mi_tag_ctlg_lvl = 1,
    tgt.mi_tag_ctlg     = '{{ dic_number }}'