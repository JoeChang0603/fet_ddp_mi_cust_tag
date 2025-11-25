CREATE TABLE IF NOT EXISTS {{ table_name }} (
    mi_tag_ctlg1        INT       COMMENT 'MI標籤目錄第1層', 
    mi_tag_ctlg1_nm     STRING    COMMENT 'MI標籤目錄第1層名稱', 
    mi_tag_ctlg2        INT       COMMENT 'MI標籤目錄第2層', 
    mi_tag_ctlg2_nm     STRING    COMMENT 'MI標籤目錄第2層名稱', 
    mi_tag_ctlg3        INT       COMMENT 'MI標籤目錄第3層', 
    mi_tag_ctlg3_nm     STRING    COMMENT 'MI標籤目錄第3層名稱', 
    mi_tag_ctlg_lvl     STRING    COMMENT 'MI標籤目錄階層'
  )
USING DELTA
{% if table_comment %}
COMMENT '{{ table_comment }}'
{% endif %}
;