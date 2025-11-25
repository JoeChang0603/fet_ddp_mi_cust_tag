delete from {{ target_table }}
where mi_tag_src = '{{ txdate1 }}_predict'
{%- if prod_urls | length > 0 %}
  or weburl in (
    {%- for url in prod_urls -%}
      {{ "'" ~ (url | replace("'", "''")) ~ "'" }}{% if not loop.last %}, {% endif %}
    {%- endfor -%}
  )
{%- endif %}
;