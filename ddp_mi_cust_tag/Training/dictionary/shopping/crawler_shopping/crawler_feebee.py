from playwright.sync_api import sync_playwright
import time, datetime, random
from bs4 import BeautifulSoup
from crawler_common import proxy_server, taipei_tz, get_current_time, get_brower_page, check_result, output_to_csv, get_duraction

web_name = 'feebee'
web_url = 'https://feebee.com.tw'

# 取得子類別url
def get_sub_category_url(category_title, category_url):
    page = get_brower_page(browser)
    
    page.goto(category_url)
    prod_elements = page.query_selector_all("a[data-category-name]")

    x = 0
    for element1 in prod_elements:
        sub_category = element1.text_content().strip()
        sub_category_url = element1.get_attribute("href")

        if sub_category and sub_category_url and category_title != sub_category :
            sub_category_dict = {
                    'web': web_name,
                    'label': category_title,
                    'sub_label': sub_category,
                    'sub_label_url': web_url+sub_category_url,
                    'sub_category_count': len(prod_elements)
            }
		    
            check_result(sub_category_list, sub_category_dict)
        x += 1

    for c in sub_category_list:
        print(f"{get_current_time()}\tlabel:{c['label']} sub_label:{c['sub_label']}")

    print(f'{get_current_time()}\t--- get_sub_category_url {category_title} END ---')    
    page.close()
    return sub_category_list

# 取得商品url
def get_product_data(sub_category_list):
    page = get_brower_page(browser)
    label = None

    for x in sub_category_list:
        label = x['label']
        sub_label = x['sub_label']
        sub_label_url = x['sub_label_url']
        product_url_list = []

        # 已執行過 sub category 不執行
        category_done = '口腔清潔保健,家庭常備,衛生紙/濕紙巾,衛生棉'
        category_done_list = category_done.split(',')

        if sub_label not in category_done_list:
            tt = label.replace("/", "_") +'/'+sub_label.replace("/", "_") + ' '
            print(f"{get_current_time()}\tStart SubCategory:{tt}")

            # 測試只抓第一頁 1,51,1
            for p in range(1, 2, 1):
                product_url = sub_label_url + f"?page={p+1}"
            
                page.goto(product_url)
                prod_elements = page.query_selector_all(".grid-item__link-wrapper")

                # 取得商品URL
                c = 0
                for element1 in prod_elements:
                    prod_title = element1.get_attribute("data-product")
                    prod_url = element1.get_attribute("href")

                    if prod_title:
                        if prod_url.startswith('/product/') or prod_url.startswith('/compare/'):

                            product_dict = {
                                    'label': web_name+'/'+ tt,
                                    'sub_label_url': sub_label_url,
                                    'prod_title': prod_title,
                                    'prod_url': web_url+prod_url
                            }

                            check_result(product_url_list, product_dict)
                            c += 1
            
                # time.sleep(2)
                time.sleep(random.randint(1, 2))
            
            # 取得商品資訊
            if product_url_list:
                product_final_result = get_product_info(product_url_list)
                # 輸出商品資訊
                if product_final_result:
                    output_product_info(product_final_result)
 
    page.close()

    print(f'{get_current_time()}\t--- get_product_data:{label} Done ---')

# 取得所有商品title & body
def get_product_info(product_url_list):
    product_final_result = []
    page = get_brower_page(browser)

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
                if i > 2:
                    break

                print(f"{get_current_time()}\tlabel:{x['label']} Size:{len(product_url_list)} current:{i} prod_title:{page.title()} ")
                i += 1
            # time.sleep(random.randint(1, 2))
        except Exception as e:
            # print(f'URL:{prod_url} Error:{e}')
            continue

    page.close()

    print(f'{get_current_time()}\tget_product_info:{label} --- done ---')
    return product_final_result

# 輸出商品資訊
def output_product_info(data_list):
     ## 將爬回資料儲存
    fields = ['label', 'sub_label_url', 'prod_title', 'prod_url', 'http_status', 'content', 'prod_price']

    # PC寫法
    # result_folder = f'.\\result\\{web_name}_product_info.csv'
    # docker 改寫
    result_folder = f'./result/{web_name}_sub_category_url.csv'

    output_to_csv(fields, result_folder, data_list)
    # print(f'{get_current_time()}\tOutput_product_info --- done ---')

with sync_playwright() as p:
    for browser_type in [p.chromium]:
        sub_category_list = []
        product_url_list = []
        product_final_result = []
        
        browser = browser_type.launch(proxy=proxy_server)
        # browser = browser_type.launch()

        page = get_brower_page(browser)
        page.goto(web_url+'/cat')

        elements = page.query_selector_all(".category_overview__cate-link")
        category_info = []

        start_time = datetime.datetime.now(taipei_tz)

        # 取得 category list
        for element in elements:
            title_element = element.query_selector(".category_overview__cate-title")
            category_title = title_element.inner_text() if title_element else None

            # 取得 category URL
            href = element.get_attribute("href")
            category_url = web_url + href

            print(f"{get_current_time()} category_title:{category_title} category_url:{category_url}")

            # # 測試只抓特定category
            _category = '衛生/醫療用品'
            _category_list = _category.split(',')
            if category_title in _category_list:
                # 取得子分類 URL
                sub_category_list = get_sub_category_url(category_title, category_url)

            # 取得子分類 URL
            # sub_category_list = get_sub_category_url(category_title, category_url)
                
            # 輸出子分類資訊
            if sub_category_list :
                # 取得各類商品URL
                get_product_data(sub_category_list)

            sub_category_list = []

        page.close()
        browser.close()

        end_time = datetime.datetime.now(taipei_tz)
        hours, minutes, seconds = get_duraction(start_time, end_time)

    print(f'{get_current_time()} --- Cost Hours:{hours} Minutes:{minutes} Seconds:{seconds} All done ---')