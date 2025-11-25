insert into {{ target_table }}

select distinct
  a.prod_url           as weburl,
  a.title              as web_title,
  a.content            as web_cntnt,
  a.predicted_label    as predict_val,
  a.predicted_scores   as predict_score,
  a.web                as tag_src,
  a.key_word           as web_kywrd,
  '{{ txdate }}'       as data_dt
from {{ source_table }} as a
where a.predicted_scores >= {{ threshold }}
  and a.web = '{{ txdate }}_predict'
  and not exists (
    select 'x'
    from {{ target_table }}
    where a.prod_url = weburl
  )
qualify
  row_number() over (
    partition by a.prod_url
    order by a.predicted_scores desc
  ) = 1
;