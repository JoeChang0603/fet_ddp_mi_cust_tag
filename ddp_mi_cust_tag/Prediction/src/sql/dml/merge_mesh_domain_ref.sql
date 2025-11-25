MERGE INTO {{ target_table }} AS t
USING (
  -- 來源可以是臨時 View/CTE/中繼表
  SELECT  
    '{{ dic_tag }}' AS dic_tag,
    domain,
    name
  FROM {{ source_table }}
  where {{ where_clause }}
) AS s
ON  t.dic_tag = s.dic_tag
AND t.domain  = s.domain
WHEN NOT MATCHED THEN
  INSERT (dic_tag, domain, name)
  VALUES ('{{ dic_tag }}', s.domain, s.name);