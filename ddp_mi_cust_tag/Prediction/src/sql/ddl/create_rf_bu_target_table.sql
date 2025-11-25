CREATE TABLE IF NOT EXISTS {{ table_name }} (
    mi_tag_ctlg       INT      COMMENT 'MI標籤目錄',
    mi_tag_ctlg_nm    STRING   COMMENT 'MI標籤目錄名稱',
    mi_tag_ctlg_lvl   STRING   COMMENT 'MI標籤目錄階層',
    src_tbl_nm        STRING   COMMENT '來源表名稱'
)
USING DELTA
{% if table_comment %}
COMMENT '{{ table_comment }}'
{% endif %}
;