from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import csv, datetime, time
import random
import json, requests
from crawler_common import proxy_server, taipei_tz, get_current_time, get_brower_page, check_result, output_to_csv, get_duraction

sub_category_list = []
sub_category_final_list = []
product_url_list = []
web_name = 'coupang'
web_url = 'https://www.tw.coupang.com'

# ,'廚房用品'
category_list = {
    '數位家電'
    }
category_urls = {
    "數位家電": "https://www.tw.coupang.com/categories/Electronics-549477"
}

def get_sub_category_url(category_title, category_url):
    page = get_brower_page(browser)
    page.goto(category_url)

    script_content = page.query_selector("script#__NEXT_DATA__").text_content()
    data = json.loads(script_content)

    x = 1
    print(f'{get_current_time()}\t--- Sub category list ---')
    for category in data["props"]["pageProps"]["grid"]:
        sub_category_url = web_url + '/categories/'+ category["name"].replace("/", "%2F") + '-' + category["id"]
        sub_label = category["name"].replace("/", "_")
        sub_category_dict = {
            'web': web_name,
            'label': category_title,
            'sub_label': sub_label,
            'sub_label_id': category["id"],
            'sub_label_url': sub_category_url,
        }
        check_result(sub_category_list, sub_category_dict)
        print(f'{get_current_time()}\t {x} {sub_label} id: {category["id"]} url: {sub_category_url}')
        x += 1

    print(f'{get_current_time()} --- get_sub_category_url {category_title} END ---')    
    page.close()

def get_sub_next_category_url(_label, _sub_label, category_url):
    page = get_brower_page(browser)
    page.goto(category_url)

    script_content = page.query_selector("script#__NEXT_DATA__").text_content()
    data = json.loads(script_content)

    x = 1
    print(f'{get_current_time()}\t--- next category list {_sub_label} ---')
    for category in data["props"]["pageProps"]["grid"]:
        sub_category_url = web_url + '/categories/'+ category["name"].replace("/", "%2F") + '-' + category["id"]
        next_label = category["name"].replace("/", "_")
        sub_category_dict = {
            'web': web_name,
            'label': _label,
            'sub_label': _sub_label,
            'sub_label_id': category["id"],
            'sub_label_url': sub_category_url,
        }
        check_result(sub_category_final_list, sub_category_dict)
        print(f'{get_current_time()}\t {x} {next_label} id: {category["id"]} url: {sub_category_url}')
        x += 1

    print(f'{get_current_time()} --- get_sub_next_category_url {_sub_label} END ---')    
    page.close()

def get_product_url(_label, _sub_label_id, _sub_label , _sub_label_url):
    print(f"{get_current_time()} --- get_product_url {_sub_label_url} ---")

    try:
        # get category_key
        page = get_brower_page(browser)
        page.goto(_sub_label_url)
        
        script_content = page.query_selector("script#__NEXT_DATA__").text_content()
        data = json.loads(script_content)
        nextPageKey = data["props"]["pageProps"]["products"]["nextPageKey"]

        # category_key = None
        # category_curr = 0
        # if nextPageKey:
        #     category_key = data["props"]["pageProps"]["products"]["nextPageKey"].split("|")[0]
        #     category_curr = int(data["props"]["pageProps"]["products"]["nextPageKey"].split("|")[1])
        searchId = data["props"]["pageProps"]["products"]["searchId"]
        category_total = data["props"]["pageProps"]["products"]["total"]
        print(f"{get_current_time()}\t{_sub_label_id} nextPageKey:{nextPageKey} total:{category_total} ---")

        prod_count = 1
        for product in data["props"]["pageProps"]["products"]["products"]:
            prod_title = product["title"]
            prod_url = product["sdpLink"]
            prod_price = product["priceInfo"]["price"]
            print(f'{get_current_time()}\tProd Count: {prod_count} {prod_title} {prod_price}')

            product_dict = {
                    'label': web_name+'/'+ _label+'/'+ _sub_label,
                    'sub_label_url': _sub_label_url,
                    'prod_title': prod_title,
                    'prod_price': prod_price,
                    'prod_url': prod_url
            }
            check_result(product_url_list, product_dict)

            # if prod_count > 3:
            #     break
            prod_count += 1
            
        if nextPageKey:
            # 取其他商品資料，設定要抓幾筆 test 20筆
            while True :
                nextPageKey = invoke_api_product_url(_sub_label_id, nextPageKey, searchId)
                if nextPageKey:
                    # pass
                    category_curr = int(nextPageKey.split("|")[1])
                    if category_curr > 21:
                        break
                else:
                    break
                time.sleep(random.randint(1, 3))

        page.close()

    except Exception as e:
        print(f'{get_current_time()}\tError URL:{_sub_label_url} Error:{e}')
   
    return product_url_list

def invoke_api_product_url(category_id, nextPageKey, searchId):
    print(f"{get_current_time()}\tinvoke_api_product_url {category_id} {nextPageKey} {searchId} ---")
    url = "https://www.tw.coupang.com/plp/products"
    # nextPageKey = str(category_key)+"|" + str(category_curr)
    payload = {
    	"componentId": category_id,
    	"searchId": searchId,
    	"nextPageKey": nextPageKey
    }
    headers = {
    	"Content-Type": "application/json"
    }

    # print(f"{get_current_time()} --- {payload} ---")

    try:
        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code == 201:
            # If the request was successful, print the response JSON
            data = response.json()
            if data.get('success'):
                x = 1

                for product in data["data"]["products"]:
                    prod_title = product["title"]
                    prod_url = product["sdpLink"]
                    prod_price = product["priceInfo"]["price"]
                    # print(f"{get_current_time()}\t {prod_title} {prod_price}")

                    product_dict = {
                            'label': web_name+'/'+ _label+'/'+ _sub_label,
                            'sub_label_url': _sub_label_url,
                            'prod_title': prod_title,
                            'prod_price': prod_price,
                            'prod_url': prod_url
                    }
                    check_result(product_url_list, product_dict)

                    # if x > 2:
                    #     break
                    x += 1
                
                nextPageKey = None
                try:
                    nextPageKey = data["data"]["nextPageKey"]
                except Exception as e:
                    None

            else:
                print("Request was not successful")
        else:
            # If there was an error, print the status code and response text
            print(f"Error: {response.status_code}")
            print(response.text)
            
        response.close()

    except Exception as e:
        print(f"{get_current_time()}\tInvoke_api_product_url Error {e} ---")
        # print(f"Error: {response.status_code}")
        # print(response.text    
        
    response.close()
    return nextPageKey

# 取得所有商品title & body
def get_product_info(product_url_list):
    product_final_result = []
    page = get_brower_page(browser)

    i = 1
    for x in product_url_list:
        label = x['label']
        prod_url = x['prod_url']
        prod_price = x['prod_price']
        try:
            invoke_status = None
            # 設置超時為20秒
            response = page.goto(prod_url, timeout=20000)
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
                    'status': invoke_status,
                    'content': body_result,
                    'prod_price': prod_price
                }

                check_result(product_final_result, data)

                print(f"{get_current_time()}\tlabel:{x['label']} Size:{len(product_url_list)} current:{i} prod_title:{page.title()} ")
                i += 1
            time.sleep(random.randint(1, 3))
        except Exception as e:
            # print(f'URL:{prod_url} Error:{e}')
            continue

    page.close()

    print(f'{get_current_time()}\tget_product_info:{label} --- done ---')
    return product_final_result

# 輸出商品資訊
def output_product_info(data_list):
     ## 將爬回資料儲存
    fields = ['label', 'sub_label_url', 'prod_title', 'prod_url', 'status', 'content', 'prod_price']

    # PC寫法
    # result_folder = f'.\\result\\{web_name}_product_info.csv'
    # docker 改寫
    result_folder = f'./result/{web_name}_product_info.csv'

    output_to_csv(fields, result_folder, data_list)
    # print(f'{get_current_time()}\tOutput_product_info --- done ---')

with sync_playwright() as p:
    for browser_type in [p.chromium]:
        
        browser = browser_type.launch(proxy=proxy_server)
        # browser = browser_type.launch()

        start_time = datetime.datetime.now(taipei_tz)

        # 取第二層分類
        for _category in category_list:
            category_url = category_urls[_category]
            print(f"{get_current_time()} --- {_category} {category_url} ---")
            get_sub_category_url(_category, category_url)

            for sub_category in sub_category_list:
                _label = sub_category["label"]
                _sub_label = sub_category['sub_label']
                _sub_label_url = sub_category['sub_label_url']
                _sub_label_id = sub_category['sub_label_id']

                # test '廚房家電'
                _sub_label_list = ['廚房家電']
                if _sub_label in _sub_label_list:
                    get_sub_next_category_url(_label, _sub_label, _sub_label_url)

        # # # 商品url
        # y = 1
        # for sub_category in sub_category_final_list:
        #     _label = sub_category["label"]
        #     _sub_label = sub_category['sub_label']
        #     _sub_label_url = sub_category['sub_label_url']
        #     _sub_label_id = sub_category['sub_label_id']
        #     print(f"{get_current_time()}\t{y} Category Final：{_label} {_sub_label} ---")
        #     y += 1

        #     # test
        #     _id_list = ['11111']
        #     if _sub_label_id not in _id_list:
        #         get_product_url(_label, _sub_label_id, _sub_label , _sub_label_url)

        #     print(f"{get_current_time()} --- Product_url_list Size：{len(product_url_list)} END ---")

        #     # 取得商品資訊
        #     if product_url_list:
        #         product_final_result = get_product_info(product_url_list)
        #         # 輸出商品資訊
        #         if product_final_result:
        #             output_product_info(product_final_result)

        #     product_url_list = []
        #     product_final_result =[]
        #     product_final_result = []

        # page.close()
        browser.close()

        end_time = datetime.datetime.now(taipei_tz)

        time_diff = end_time - start_time
        total_seconds = time_diff.total_seconds()
        
        # 將時間差轉換為小時、分鐘、秒
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

    print(f'{get_current_time()} --- Cost Hours:{hours} Minutes:{minutes} Seconds:{seconds} All done ---')