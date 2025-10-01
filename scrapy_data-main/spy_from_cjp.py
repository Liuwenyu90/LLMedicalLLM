import os
import requests
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.1100 Safari/537.3',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}


def download_pdf(session, url, filename):
    try:
        response = session.get(url)
        response.raise_for_status()
        with open(filename, 'wb') as file:
            file.write(response.content)
    except Exception as e:
        print(f"下载PDF文件出错: {e}")


def fetch_page(session, url):
    try:
        response = session.get(url)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        return response.text
    except Exception as e:
        print(f"请求错误: {e}")
        return None


def save_text(directory, filename, text):
    # 确保目录存在
    os.makedirs(os.path.dirname(os.path.join(directory, filename)), exist_ok=True)
    # 保存文本到文件
    with open(os.path.join(directory, filename), 'w', encoding='utf-8') as file:
        file.write(text)


def parse_and_save_content(soup, base_directory, year, month):
    # 假设FileTitle和Abstract是div元素，并且具有相应的id
    file_title = soup.find('meta', {'name': 'DC.Title'})
    if not file_title:
        print("未找到标题区域")
        return
    sections = file_title['content']  # 获取标题区域内容

    # 替换非法文件名字符（如果有的话）
    filename = ''.join(c for c in sections if c.isalnum() or c in '._- ')
    if not filename:
        print("标题区域内容无法用作文件名")
        return

    filename = f"{filename}.txt"  # 给文件名加上.txt扩展名

    abstract = soup.find(id="Abstract")  # 获取摘要区域
    if not abstract:
        print("未找到摘要区域")
        return
    content = abstract.get_text(strip=True)  # 获取摘要区域内容
    # 构造子目录路径，例如 "D:\Journal\magazine2005_2023\2005\01"
    sub_directory = os.path.join(base_directory, str(year), f"{month:02d}")
    # 其余代码保持不变，只是保存文件到子目录
    save_text(sub_directory, filename, content)
    print(f"已保存文件: {os.path.join(sub_directory, filename)}")

    # 寻找下载全文的链接并下载PDF文件
    download_link = soup.find('a', href=lambda href: href and 'create_pdf.aspx' in href)  # 查找包含 create_pdf.aspx 的链接
    if download_link:
        pdf_relative_url = download_link['href']
        pdf_full_url = "http://www.cjpmr.cn/ch/reader/" + pdf_relative_url  # 构建完整的下载链接URL
        pdf_filename = f"{filename[:-4]}.pdf"  # 使用相同文件名，只是将扩展名改为.pdf
        pdf_path = os.path.join(sub_directory, pdf_filename)
        download_pdf(pdf_full_url, pdf_path)
        print(f"已保存PDF文件: {pdf_path}")


def main():
    base_directory = r"D:\git_proj\spyder_data"
    session = requests.Session()  # 使用Session维护连接池，提高效率
    session.headers.update(headers)  # 更新请求头信息
    for year in range(2018, 2015, -1):
        for quarter_id in range(1, 13):
            base_url = f'http://www.cjpmr.cn/ch/reader/issue_list.aspx?year_id={year}&quarter_id={quarter_id}'
            print(f"正在获取网站: {base_url}")

            # 获取网页内容
            html = fetch_page(session, base_url)
            if html is None:  # 假设fetch_page在URL不存在时返回None
                print(f"URL不存在: {base_url}, 跳过...")
                continue  # 跳过当前循环，进行下一个URL的检查

            # 解析HTML
            soup = BeautifulSoup(html, 'html.parser')
            blank_links = soup.find_all('a', target='_blank')
            title = '未知名'
            for link in blank_links:
                # link=<a href="view_abstract.aspx?file_no=20240101&amp;flag=1" target="_blank">
                # <b>运动预处理对脑缺血再灌注损伤大鼠缺血区脑组织血管新生及HIF-1α和VEGF蛋白表达的影响</b></a>
                download_link = link.get('href')
                if download_link.find('view') >= 0:
                    if link.b.text.find('摘要') >= 0:
                        continue
                    title = link.b.text
                else:
                    filename = f"{title}.pdf"
                    if download_link.find('create_pdf') >= 0:
                        # download_link='create_pdf.aspx?file_no=20240101&year_id=2024&quarter_id=1&falg=1'
                        sub_directory = os.path.join(base_directory, str(year), f"{quarter_id:02d}")
                        # 创建filename的上级所有目录，如果目录存在也不会报错
                        os.makedirs(os.path.dirname(os.path.join(sub_directory, filename)), exist_ok=True)
                        pdf_full_url = "http://www.cjpmr.cn/ch/reader/" + download_link  # 构建完整的下载链接URL
                        pdf_path = os.path.join(sub_directory, filename)
                        download_pdf(session, pdf_full_url, pdf_path)
                        print(f"已保存PDF文件: {pdf_path}")
                        title = '未知名'
            print(f"{year}年{quarter_id}期 over")


if __name__ == "__main__":
    main()
