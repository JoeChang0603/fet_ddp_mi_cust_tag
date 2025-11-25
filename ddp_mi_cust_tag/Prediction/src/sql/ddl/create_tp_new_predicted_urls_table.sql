CREATE TABLE IF NOT EXISTS {{ table_name }} (
    web              STRING COMMENT '網站類別',
    prod_url         STRING COMMENT '爬蟲URL',
    title            STRING COMMENT '爬蟲標題',
    content          STRING COMMENT '爬蟲內容',
    predicted_label  STRING COMMENT '預測貼標',
    predicted_scores STRING COMMENT '貼標分數',
    key_word         STRING COMMENT '關鍵字',
    model_nm         STRING COMMENT '模型名稱'
)
USING DELTA
;