update {{ target_table }}
set
    predicted_label  = '{{ predicted_label }}'
  , predicted_scores = '{{ predicted_scores }}'
  , key_word         = '{{ dic_tag }}'
where web = '{{ txdate }}_predict'
    and (title in ('{{ dic_tag }}', '')
    or title is null
    or lower(title) like '%wrong%'
    or lower(title) like '%login%'
    or lower(title) like '%png%' 
    or title like '%登入%'
    or content like '%跳到主要內容%'
    or coalesce(content, '') = ''
  )
;