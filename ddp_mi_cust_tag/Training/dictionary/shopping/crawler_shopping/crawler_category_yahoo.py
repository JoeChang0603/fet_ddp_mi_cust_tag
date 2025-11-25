from playwright.sync_api import sync_playwright
import time, datetime, pytz
from bs4 import BeautifulSoup
import csv
import random
import json, re

# 設定時區為台北
taipei_tz = pytz.timezone('Asia/Taipei')

# 定義代理服務器
proxy_server = {"server": "http://fetfw.fareastone.com.tw:8080"}

web_name = 'yahoo'
web_url = 'https://tw.buy.yahoo.com/'
browser = None
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/80.0.3987.149 Safari/537.36"
}
sub_category_list = []

def get_current_time():
    # 取得當前時間並設置為台北時區
    return datetime.datetime.now(taipei_tz).strftime("%Y-%m-%d %H:%M:%S")

def check_result(lst, new_value):
    if new_value in lst:
        pass
    else:
        lst.append(new_value)

# 取得各類別前50頁商品url
def get_sub_category_url(category_title, category_url):
    page = browser.new_page()
    page.context.set_extra_http_headers(headers)
    page.goto(category_url)

    # 取得 script 標籤中的 JSON 數據
    script_content = page.query_selector("script#__NEXT_DATA__").text_content()
    
    # 解析 JSON 數據
    data = json.loads(script_content)

    # 提取 secondary 列表中的 name 和 link
    if "props" in data and "pageProps" in data["props"] and "secondary" in data["props"]["pageProps"]:
        secondary_items = data["props"]["pageProps"]["secondary"]

        x=0
        for item in secondary_items:
            sub_category = item.get("name")
            sub_category_url = item.get("link")
            if sub_category and sub_category and sub_category != '全部':
                sub_category_dict = {
                        'web': web_name,
                        'label': category_title,
                        'sub_label': sub_category,
                        'sub_label_url': web_url+sub_category_url,
                }
		        
                check_result(sub_category_list, sub_category_dict)
                print(f"{get_current_time()}\t x:{x} Category:{category_title} Sub Category:{sub_category} URL:{web_url+sub_category_url}")
                x += 1

    print(f'{get_current_time()} --- get_sub_category_url {category_title} END ---')    
    page.close()

# 輸出子分類資訊
def output_sub_category_url():
     ## 將爬回資料儲存
    fields = ['web', 'label', 'sub_label', 'sub_label_url']

    # PC寫法
    result_folder = f'.\\result\\{web_name}_sub_category_url.csv'
    # docker 改寫
    # result_folder = f'./result/{web_name}_sub_category_url.csv'

    with open(result_folder, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        
        # Write the column headers
        writer.writeheader()
        
        # Write the data rows
        for row in sub_category_list:
            writer.writerow(row)

    print(f'{get_current_time()} output_sub_category_url --- done ---')

with sync_playwright() as p:
    for browser_type in [p.chromium]:
        
        browser = browser_type.launch(proxy=proxy_server)
        # browser = browser_type.launch()

        page = browser.new_page()
        page.context.set_extra_http_headers(headers)
        page.goto(web_url)

        start_time = datetime.datetime.now(taipei_tz)
        print(f"Title: {page.title()}")
        # print(f"Content: {page.text_content('body')}")

        # 取得 script 標籤中的 JSON 數據
        script_content = page.query_selector("script#gqlstate-data").text_content()
        # 處理 JSON 鍵中的嵌套雙引號
        # corrected_content = re.sub(r'({"Shopping_[^:]+):({\\"productId)', r'\1\2', script_content)
	    
        # 解析 JSON 數據
        data = json.loads(script_content)

        # 將數據寫入 a.log 檔案
        with open("./a.log", "w", encoding="utf-8") as file:
            file.write(script_content)
            # file.write(data.__str__())
        category_tree = data["getShoppingCategoryEGSTree"]
	    
        # def extract_categories(tree):
        #     categories = []
        #     for node in tree:
        #         categories.append((node["name"], node["cat_id"]))
        #         if "children" in node and node["children"]:
        #             categories.extend(extract_categories(node["children"]))
        #     return categories
	    
        # # 提取所需的類別和 ID
        # categories = extract_categories(category_tree)
        # # desired_categories = ["手機/相機/耳機/穿戴", "手機", "Apple", "三星SAMSUNG"]
        # for name, cat_id in categories:
        #     print(f"Category: {name}, ID: {cat_id}")
        #     # if name in desired_categories:
        #     #     print(f"Category: {name}, ID: {cat_id}")
                
        # 輸出子分類資訊
        # output_sub_category_url()

        page.close()
        browser.close()

        end_time = datetime.datetime.now(taipei_tz)

        time_diff = end_time - start_time
        total_seconds = time_diff.total_seconds()
        
        # 將時間差轉換為小時、分鐘、秒
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

    print(f'{get_current_time()} --- Cost Hours:{hours} Minutes:{minutes} Seconds:{seconds} All done ---')