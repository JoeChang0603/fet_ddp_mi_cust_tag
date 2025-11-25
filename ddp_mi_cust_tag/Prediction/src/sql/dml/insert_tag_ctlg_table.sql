INSERT INTO  {{target_table}}
VALUES
{% for row in mi_tags_data -%}
  (
    {{ row.mi_tag_ctlg1 }}, 
    '{{ row.name_lvl1 }}',
    {{ row.mi_tag_ctlg2 }}, 
    '{{ row.name_lvl2 }}',
    {{ row.mi_tag_ctlg3 }}, 
    '{{ row.name_lvl3 }}',
    {{ row.lvl }}
  ){% if not loop.last %},{% endif %}
{% endfor %}
;