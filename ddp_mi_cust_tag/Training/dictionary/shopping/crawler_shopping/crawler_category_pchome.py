from playwright.sync_api import sync_playwright
import time, datetime, random, re, json, csv, os
from bs4 import BeautifulSoup
from crawler_common import proxy_server, taipei_tz, get_current_time, get_brower_page, check_result, output_to_csv, get_duraction

web_name = 'pchome24h'
web_url = 'https://24h.pchome.com.tw/region'

category_mapping = {
    "3C": "3c",
    "周邊": "cb",
    "NB": "nb",
    "通訊": "mobile",
    "數位": "digi",
    "家電": "ce",
    "日用": "daily",
    "母嬰": "mombaby",
    "食品": "food",
    "生活": "life",
    "居家": "home",
    "休閒": "outdoor",
    "保健": "nutrition",
    "美妝": "beauty",
    "時尚": "vogue",
    "書店": "books"
}

def extract_brand_and_category_data(script_content, category_key):
    # 正则表达式匹配包含 JSON 数据的部分
    match = re.search(rf'{category_key}\((\[.*\])\);', script_content)
    if match:
        json_data = match.group(1)
        data = json.loads(json_data)
        return data
    return None

def extract_category_url(category, data):
    category_url_list = []
    for item in data:
        _catetory_url = None
        if item["Type"] == "Brand":
            for node in item["Nodes"]:
                _catetory_url = web_name +','+ item["Name"] +','+ node["Name"] +','+ web_url+'/'+node["Id"]
                print(_catetory_url)
                category_dict = {
                        'web': web_name,
                        'category_1':category,
                        'category_2': item["Name"],
                        'category_3': node["Name"],
                        'category_url': web_url+'/'+node["Id"]
                }
                category_url_list.append(category_dict)
        elif item["Type"] == "Category":
            for node in item["Nodes"]:
                _catetory_url = web_name +','+ item["Name"] +','+ node["Name"] +','+ web_url+'/'+node["Id"]
                print(_catetory_url)
                category_dict = {
                        'web': web_name,
                        'category_1':category,
                        'category_2': item["Name"],
                        'category_3': node["Name"],
                        'category_url': web_url+'/'+node["Id"]
                }
                category_url_list.append(category_dict)

    if category_url_list:
        output_sub_category_url(category_url_list)
                
# 輸出子分類資訊
def output_sub_category_url(data_list):
     ## 將爬回資料儲存
    fields = ['web', 'category_1', 'category_2', 'category_3', 'category_url']

    # PC寫法
    result_folder = f'.\\result\\{web_name}_sub_category_url.csv'
    # docker 改寫
    # result_folder = f'./result/{web_name}_sub_category_url.csv'

    file_exists = os.path.exists(result_folder)

    # 使用 'a' 模式打開文件以追加內容，文件不存在時則使用 'w' 模式創建新文件
    with open(result_folder, 'a' if file_exists else 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        
        # 如果文件不存在，寫入表頭
        if not file_exists:
            writer.writeheader()
        
        # 寫入數據行
        for row in data_list:
            writer.writerow(row)

    print(f'{get_current_time()} output_sub_category_url --- done ---')

with sync_playwright() as p:
    for browser_type in [p.chromium]:        
        browser = browser_type.launch(proxy=proxy_server)
        # browser = browser_type.launch()
        
        categories = ["3C", "周邊", "NB", "通訊", "數位", "家電", "日用", "母嬰", "食品", 
                      "生活", "居家", "休閒", "保健", "美妝", "時尚", "書店"]

        for category in categories:
            english_code = category_mapping.get(category, "nuknow")
            prod_url = f'https://ecapi-cdn.pchome.com.tw/cdn/ecshop/cateapi/v1.6/sign/{english_code}/' + \
                f'menu&_callback=cb_ecshopCategoryRegion_{english_code}' + \
                f'?_callback=cb_ecshopCategoryRegion_{english_code}'
            print(f"{category}: {english_code} URL:{prod_url}")

            page = get_brower_page(browser)
            try:
                invoke_status = None
                # 設置超時為20秒
                response = page.goto(prod_url, timeout=20000)
                invoke_status = response.status

                # 獲取網頁內容
                html_content = page.content()

                category_key = f'cb_ecshopCategoryRegion_{english_code}'

                if category_key in html_content:
                    data = extract_brand_and_category_data(html_content , category_key)
                    if data:
                        extract_category_url(category, data)

            except Exception as e:
                print(f'Error:{category}')
                continue
            finally:
                page.close()

        browser.close()

    print(f'{get_current_time()} --- All done ---')