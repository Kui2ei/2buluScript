import os
from bs4 import BeautifulSoup
from typing import List
import requests
import time
import json 
import glob 
import csv # 导入 csv 库

# -------------------- 辅助函数：链接提取与筛选 --------------------

def find_track_links_and_filter(html_content: str) -> List[str]:
    """
    在一个HTML内容中寻找并提取所有符合 '../track/track_detail.htm?trackId=' 模式的href值，
    然后进行查重，并去掉包含“tabType=2”的链接。
    """
    soup = BeautifulSoup(html_content, 'html.parser') 
    target_prefix = '../track/track_detail.htm?trackId='
    matching_elements = soup.select(f'a[href^="{target_prefix}"]')

    extracted_hrefs = [element.get('href') for element in matching_elements if element.get('href')]
    unique_items = set(extracted_hrefs)
    filtered_list = [item for item in unique_items if "tabType=2" not in item]
    return filtered_list

def get_all_track_links(html_content: str) -> List[str]:
    """仅提取所有符合条件的链接，用于获取原始链接总数。"""
    soup = BeautifulSoup(html_content, 'html.parser')
    target_prefix = '../track/track_detail.htm?trackId='
    matching_elements = soup.select(f'a[href^="{target_prefix}"]')
    return [element.get('href') for element in matching_elements if element.get('href')]

def process_html_file_for_track_links(file_path: str) -> List[str]:
    """读取文件，提取链接，去重筛选，并替换前缀。"""
    if not os.path.exists(file_path):
        return []

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            file_content = f.read()

        all_links = get_all_track_links(file_content)
        filtered_links = find_track_links_and_filter(file_content)
        
        final_links = []
        for link in filtered_links:
            modified_link = link.replace("..", "www.2bulu.com", 1)
            final_links.append(f"https://{modified_link}") 

        return final_links

    except Exception as e:
        print(f"读取或解析文件 '{file_path}' 时发生错误: {e}")
        return []

# -------------------- 核心函数：数据解析 --------------------

def extract_track_info(html_content):
    """
    Parses and extracts track information from the given HTML content.
    """
    try:
        soup = BeautifulSoup(html_content, 'lxml')
    except Exception:
        soup = BeautifulSoup(html_content, 'html.parser')
        
    track_data = {}

    # 1. Extract Track Name
    try:
        track_data['track_name'] = soup.select_one('.track-name').text.strip()
    except AttributeError:
        track_data['track_name'] = 'Not Found'

    # 2. Extract Track Number
    try:
        track_number_text = soup.select_one('.track-number').text
        track_data['track_number'] = track_number_text.replace('轨迹编号：', '').strip()
    except AttributeError:
        track_data['track_number'] = 'Not Found'

    # 3. Extract Author Information
    try:
        track_data['author_info'] = soup.select_one('.user_show ul li').text.strip()
    except AttributeError:
        track_data['author_info'] = 'Not Found'

    # 4. Extract Total Distance
    try:
        total_distance_p = soup.select_one('.jiben .big')
        distance_value = total_distance_p.find(string=True, recursive=False).strip()
        distance_unit = total_distance_p.find('span').text.strip()
        track_data['total_distance'] = f"{distance_value} {distance_unit}"
    except Exception:
        track_data['total_distance'] = 'Not Found'

    # 5. Extract Time, Speed, Altitude, and Ascent
    try:
        guiji_items = soup.select('.guiji_num li')
        
        track_data['time_spent'] = guiji_items[0].contents[0].strip() + guiji_items[0].find('span').text.strip()
        
        speed_item = guiji_items[1]
        track_data['average_speed'] = speed_item.find(string=True, recursive=False).strip() + " " + speed_item.find('span').text.strip()

        altitude_item = guiji_items[2]
        track_data['highest_altitude'] = altitude_item.find(string=True, recursive=False).strip() + " " + altitude_item.find('span').text.strip()
        
        ascent_item = guiji_items[3]
        track_data['cumulative_ascent'] = ascent_item.find(string=True, recursive=False).strip() + " " + ascent_item.find('span').text.strip()

    except Exception:
        track_data.setdefault('time_spent', 'Not Found')
        track_data.setdefault('average_speed', 'Not Found')
        track_data.setdefault('highest_altitude', 'Not Found')
        track_data.setdefault('cumulative_ascent', 'Not Found')

    return track_data

# -------------------- 主执行函数：获取并解析 HTML --------------------

def fetch_and_parse_html(urls: List[str]):
    """
    遍历URL列表，获取 HTML 内容，调用 extract_track_info 解析数据，并返回结果列表。
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    all_parsed_data = [] # 用于存储所有解析后的数据字典
    url_count = len(urls)
    
    for i, url in enumerate(urls):
        # 仅在获取失败或成功时打印，以保持输出简洁
        # print(f"\n--- 正在处理第 {i+1}/{url_count} 个 URL ---") 
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                html_content = response.text
                
                track_data = extract_track_info(html_content)
                track_data['source_url'] = url
                all_parsed_data.append(track_data)
                
                # 打印成功信息（可选）
                # print(f"  成功解析: {track_data.get('track_name', url)}")

            else:
                print(f"请求失败！URL: {url}, HTTP 状态码: {response.status_code}")
        
        except requests.exceptions.RequestException as e:
            print(f"请求过程中发生网络错误: {url} -> {e}")
            
        time.sleep(1) # 延迟 1 秒

    return all_parsed_data # 返回所有解析到的数据

# -------------------- CSV 写入函数 --------------------

def write_data_to_csv(data: List[dict], filename: str = 'all_extracted_tracks.csv'):
    """
    将字典列表写入 CSV 文件。
    
    Args:
        data (List[dict]): 包含所有提取数据的字典列表。
        filename (str): 要创建或写入的 CSV 文件名。
    """
    if not data:
        print("没有数据可写入 CSV 文件。")
        return

    # 确定字段名（表头），从第一个字典中获取所有键
    fieldnames = list(data[0].keys())

    try:
        # 使用 'w' 模式写入，newline='' 避免空行，encoding='utf-8-sig' 支持中文且防止乱码
        with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader() # 写入表头
            writer.writerows(data) # 写入数据行

        print(f"\n✅ 数据成功写入到文件: {filename}")
        print(f"总共写入 {len(data)} 条记录。")

    except Exception as e:
        print(f"写入 CSV 文件时发生错误: {e}")


# ----------------- 示例调用 (支持多文件处理和 CSV 输出) -----------------

if __name__ == '__main__':
    
    html_files = glob.glob('*.html')
    
    if not html_files:
        print("在当前目录下未找到任何 *.html 文件。请确保您的 HTML 文件已放在这里。")
        exit()

    print(f"找到 {len(html_files)} 个 HTML 文件准备处理: {html_files}")
    
    all_unique_links = set() 
    
    # 第一阶段：从所有 HTML 文件中提取、去重和标准化链接
    print("\n--- 第一阶段：链接提取和去重 ---")
    for file_name in html_files:
        print(f"处理文件: {file_name}")
        links_from_file = process_html_file_for_track_links(file_name)
        all_unique_links.update(links_from_file)
        
    final_track_links = list(all_unique_links)
    
    print(f"\n--- 统计结果 ---")
    print(f"从所有文件中提取到 {len(final_track_links)} 个独特的、符合条件的最终 URL。")
    
    # 第二阶段：遍历独特的 URL 并获取和解析 HTML
    if final_track_links:
        print("\n--- 第二阶段：网络请求和数据解析 ---")
        
        # 执行网络请求和解析，获取数据列表
        all_data = fetch_and_parse_html(final_track_links)
        
        # 第三阶段：将数据写入 CSV 文件
        print("\n--- 第三阶段：数据写入 CSV ---")
        write_data_to_csv(all_data)
        
    else:
        print("\n没有独特的链接可供爬取，程序结束。")
