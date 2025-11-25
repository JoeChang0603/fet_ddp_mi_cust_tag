insert into {{ target_table }}
with last_max AS (
    select
        coalesce(max(weburl_seq_num), 0) as max_url_no
    from {{ target_table }}
),
ranked_urls AS (
    select
        a.weburl,
        a.web_title,
        a.web_cntnt,
        a.predict_val,
        a.predict_score,
        a.tag_src,
        a.web_kywrd,
        row_number() over(order by a.weburl asc) as new_url_no,
        a.data_dt
    from {{ source_table }} as a
    where a.data_dt = date '{{ txdate }}'
      and not exists (
          select 1
          from {{ target_table }}
          where a.weburl = weburl
      )
)
select
    weburl,
    web_title,
    web_cntnt,
    predict_val,
    predict_score,
    tag_src,
    web_kywrd,
    new_url_no + max_url_no    as weburl_seq_num,
    data_dt,
    'a'                       as weburl_stat
from ranked_urls
cross join last_max
;