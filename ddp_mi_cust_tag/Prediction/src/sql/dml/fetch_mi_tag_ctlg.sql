SELECT
    mi_tag_ctlg,
    mi_tag_ctlg_nm,
    mi_tag_ctlg_lvl
FROM {{ rf_bu_target_table }}
where src_tbl_nm = 'mns_ml_217991_p_mi_tag_{{ dic_tag }}'
;