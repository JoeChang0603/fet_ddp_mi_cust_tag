
insert into {{ target_table }}
select distinct
  b.web              as web
, b.prod_url         as prod_url
, b.title            as title
, a.content          as content
, b.predicted_label  as predicted_label
, b.predicted_scores as predicted_scores
, b.key_word         as key_word
, b.model_nm         as model_nm
from {{ mi_url_2XX_table }} a
join {{ model_tag_table }} b
  on a.url = b.prod_url
where b.predicted_scores >= {{ score_threshold }}
  and b.web = '{{ txdate }}_predict'
;