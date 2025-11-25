from playwright.sync_api import sync_playwright
import time, datetime, random, re, json, csv, os
from bs4 import BeautifulSoup
from crawler_common import proxy_server, taipei_tz, get_current_time, get_brower_page, check_result, output_to_csv, get_duraction

web_name = 'momo'
web_url = 'https://24h.pchome.com.tw/region'

category_mapping = {
    "3C": "1999900000,4299900000,4399900000",
    "家電": "2999900000",
    "美妝個清": "1199900000,4599900000",
    "保健/食品": "1299900000,2099900000,4499900000",
    "服飾/內衣": "1399900000,1499900000",
    "鞋包/精品": "3199900000,1599900000",
    "母嬰用品": "2799900000",
    "母嬰用品": "2799900000",
}
                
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

        prod_url = 'https://www.momoshop.com.tw/category/LgrpCategory.jsp?l_code=1912300000&mdiv=1099600000-bt_0_996_10-&ctype=B&sourcePageType=4'

        page = get_brower_page(browser)
        try:
            invoke_status = None
            # 設置超時為20秒
            response = page.goto(prod_url, timeout=20000)
            invoke_status = response.status

            # 獲取網頁內容
            html_content = page.content()

            # with open('html_content.log', 'w', encoding='utf-8') as file:
            #     file.write(html_content)

            # # 从文件中读取HTML内容
            # with open('html_content.log', 'r', encoding='utf-8') as file:
            #     html_content_from_file = file.read()

            # 使用BeautifulSoup解析HTML内容
            # soup = BeautifulSoup(html_content_from_file, 'html.parser')
            soup = BeautifulSoup(html_content, 'html.parser')

            # 查找所有navcontent_list中的li元素及其l_code
            navcontent_list_elements = soup.select('div.navcontent_list ul.navcontent_listul li')

            # for x in navcontent_list_elements:
            #     print(x.get_text(strip=True))
            #     print(x.get('l_code'))

            # # 查找所有groupName元素
            group_elements = soup.find_all('p', class_='groupName')
            group_l_code_mapping = {}
            category_url_list=[]

            for group in group_elements:
                group_name = group.get_text(strip=True)
                l_code = group.get('l_code')

                for item in navcontent_list_elements:
                    item_text = item.get_text(strip=True)
                    category_codes = item.get('l_code').split(',')
                    if l_code in category_codes:
                        category_name = item_text

                # 查找当前groupName对应的所有链接
                links = group.find_next_sibling('ul').find_all('a')

                # print(f"Category: {category_name} Group: {group_name}, l_code: {l_code} ")
                for link in links:
                    _url = link['href']
                    _text = link.get_text(strip=True)
                    # print(f"\t_text:{_text} url: {_url}")

                    category_dict = {
                            'web': web_name,
                            'category_1':category_name,
                            'category_2': group_name,
                            'category_3': _text,
                            'category_url': _url
                    }
                    category_url_list.append(category_dict)

            print('---test 1 ----------------------------------------------------------')
            for x in category_url_list:
                print(x)

            if category_url_list:
                output_sub_category_url(category_url_list)

        except Exception as e:
            # print(f'Error:{category}')
            continue
        finally:
            page.close()

        browser.close()

    print(f'{get_current_time()} --- All done ---')