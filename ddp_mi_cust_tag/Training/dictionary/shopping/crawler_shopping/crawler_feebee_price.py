import csv
from playwright.sync_api import sync_playwright
import time, datetime, random, os
from bs4 import BeautifulSoup
from crawler_common import proxy_server, taipei_tz, get_current_time, get_brower_page, check_result, output_to_csv, get_duraction

web_name = 'feebee'
product_url_list = []

# 取得所有商品title & body
def get_product_info(file):
    page = get_brower_page(browser)

    product_final_result = []
    i = 1
    for x in product_url_list:
        label = x['label']
        prod_url = x['prod_url']
        try:
            invoke_status = None
            # 設置超時為20秒
            response = page.goto(x['prod_url'], timeout=20000)
            invoke_status = response.status

            # 獲取網頁內容
            html_content = page.content()
            # 使用 BeautifulSoup 解析 HTML 內容
            soup = BeautifulSoup(html_content, 'html.parser')
            # 獲取網頁 body 內容
            body_content = soup.body.get_text()
            # 資料清洗
            body_clean = body_content.replace('\n', '')
            body_result = ' '.join(body_clean.split())

            # 獲取商品價格
            prod_price = soup.find('p', class_='product__current-price').text.replace('NT$', '').replace(',', '')
            prod_title = page.title()

            # 處理 page.title() 為空的情況
            if not prod_title:
                product_title_element = soup.find('h1', class_='product__title')
                if product_title_element:
                    prod_title = product_title_element.get_text(strip=True)

            if prod_title:
                prod_title = prod_title.replace(',', '')

                data = {
                    'label': x['label'],
                    'sub_label_url': x['sub_label_url'],
                    'prod_title': prod_title,
                    'prod_url': x['prod_url'],
                    'http_status': invoke_status,
                    'content': body_result,
                    'prod_price': prod_price
                }

                check_result(product_final_result, data)

                # 測試只抓3筆
                # if i > 2:
                #     break

                print(f"{get_current_time()}\tlabel:{x['label']} current:{i} prod_title:{page.title()} ")
                i += 1

            if len(product_final_result) == 2:
                output_product_info(product_final_result, file)
                product_final_result = []

            time.sleep(random.randint(1, 2))
        except Exception as e:
            # print(f'URL:{prod_url} Error:{e}')
            continue

    if product_final_result:
        output_product_info(product_final_result, file)

    page.close()

    print(f'{get_current_time()}\tget_product_info:{label} --- done ---')
    return product_final_result

# 輸出商品資訊
def output_product_info(data_list, file):
     ## 將爬回資料儲存
    fields = ['label', 'sub_label_url', 'prod_title', 'prod_url', 'http_status', 'content', 'prod_price']

    # PC寫法
    # result_folder = f'.\\result\\{web_name}_product_info.csv'
    # docker 改寫
    result_folder = f'./result/{file}_product_price.csv'

    output_to_csv(fields, result_folder, data_list)
    # print(f'{get_current_time()}\tOutput_product_info --- done ---')

def print_selected_columns(file_path):
    with open(file_path, newline='', encoding='utf-8') as csvfile:
        csvreader = csv.DictReader(csvfile)
        for row in csvreader:
            # label,sub_label_url,prod_title,prod_url,http_status,content
            label = row.get('label', 'N/A')
            sub_label_url = row.get('sub_label_url', 'N/A')
            prod_title = row.get('prod_title', 'N/A')
            prod_url = row.get('prod_url', 'N/A')
            http_status = row.get('http_status', 'N/A')
            content = row.get('content', 'N/A')
            # print(f'{get_current_time()}\tprod_title:{prod_title}')

            product_dict = {
                    'label': label,
                    'sub_label_url': sub_label_url,
                    'prod_title': prod_title,
                    'prod_url': prod_url,
                    'http_status': http_status,
                    'content': content
            }

            check_result(product_url_list, product_dict)

# 取得所有商品資料
# file_path = f'.\\result\\feebee_test.csv'
# print_selected_columns(file_path)

# Define the directory and files
directory = "./result"
files = ["feebee_1.csv", "feebee_2.csv"]

with sync_playwright() as p:
    for browser_type in [p.chromium]:
        browser = browser_type.launch(proxy=proxy_server)
        # browser = browser_type.launch()

        start_time = datetime.datetime.now(taipei_tz)

        for file in files:
            file_path = os.path.join(directory, file)
            print(f'{get_current_time()}\tfile:{file}')
            print_selected_columns(file_path)

            get_product_info(file)
            product_url_list = []

        # page.close()
        browser.close()

        end_time = datetime.datetime.now(taipei_tz)
        hours, minutes, seconds = get_duraction(start_time, end_time)

    print(f'{get_current_time()} --- Cost Hours:{hours} Minutes:{minutes} Seconds:{seconds} All done ---')