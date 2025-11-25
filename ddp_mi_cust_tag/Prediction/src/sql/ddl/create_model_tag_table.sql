CREATE TABLE IF NOT EXISTS {{ table_name }} (
  predicted_label  STRING,
  predicted_scores DOUBLE,
  label            STRING,
  title            STRING,
  content          STRING,
  prod_url         STRING,
  model_nm         STRING,
  web              STRING,
  key_word         STRING,
  level            STRING
)
USING DELTA;