DELETE FROM {{ table_name }}
{% if where_clause %}
WHERE {{ where_clause }}
{% endif %}
;