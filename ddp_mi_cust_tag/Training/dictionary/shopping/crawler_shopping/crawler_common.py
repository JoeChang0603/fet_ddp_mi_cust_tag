import datetime, os, pytz
import csv

# 設定時區為台北
taipei_tz = pytz.timezone('Asia/Taipei')

# 定義代理服務器
proxy_server = {"server": "http://fetfw.fareastone.com.tw:8080"}

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/80.0.3987.149 Safari/537.36"
}

def get_current_time():
    # 取得當前時間並設置為台北時區
    return datetime.datetime.now(taipei_tz).strftime("%Y-%m-%d %H:%M:%S")

def check_result(lst, new_value):
    if new_value in lst:
        pass
    else:
        lst.append(new_value)

def get_brower_page(browser):
    page = browser.new_page()
    page.context.set_extra_http_headers(headers)
    return page
    
# 輸出子分類資訊
def output_to_csv(fields, output_folder, data_list):
    # 檢查文件是否已存在
    file_exists = os.path.isfile(output_folder) and os.path.getsize(output_folder) > 0

    with open(output_folder, 'a', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        
        # Write the column headers
        if not file_exists:
            writer.writeheader()
        
        # Write the data rows
        for row in data_list:
            writer.writerow(row)

    # print(f'{get_current_time()}\toutput_to_csv data --- done ---')

def get_duraction(start_time, end_time):
    time_diff = end_time - start_time
    total_seconds = time_diff.total_seconds()
        
    # 將時間差轉換為小時、分鐘、秒
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return hours, minutes, seconds