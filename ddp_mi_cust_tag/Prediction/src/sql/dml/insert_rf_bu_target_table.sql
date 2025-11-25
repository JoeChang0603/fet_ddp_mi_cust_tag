INSERT INTO  {{target_table}}
SELECT
  {{last_level_column}}, 
  {{last_level_column}}_nm, 
  mi_tag_ctlg_lvl, 
  'mns_ml_217991_p_mi_tag_{{dic_tag}}' as src_tbl_nm
FROM {{source_table}}
WHERE mi_tag_ctlg1 = {{dic_tag_num}}
;