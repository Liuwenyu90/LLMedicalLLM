import requests
from bs4 import BeautifulSoup
import wget
import os

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}
url = "https://www.cjrtponline.com/CN/article/showOldVolumn.do"
response = requests.get(url, headers=headers)
html = response.text
soup = BeautifulSoup(html, "html.parser")
# 查找链接
pagelinks = soup.select('table a')

page_urls = []
for pagelink in pagelinks:
    link = pagelink['href']
    page_url = "https://www.cjrtponline.com/CN" + link.replace("..", "")
    page_urls.append(page_url)

page_urls = list(set(page_urls))

print(page_urls)
print("长度为：", len(page_urls))

token = "027bd28eb9f146afa59072857553f1d9"
def handleOnePage(current_soup):
    filename = current_soup.select('#AbstractList .article-list .article-title')
    dois = current_soup.select('#AbstractList .article-list .doi')
    for i in range(1, len(dois)):

        # one_paeg_url = f"https://www.cjrtponline.com/CN/PDF/{dois[i].text.strip()[5:]}?token=027bd28eb9f146afa59072857553f1d9"
        one_paeg_url = f"https://www.cjrtponline.com/CN/PDF/{dois[i].text.strip()[5:]}"
        # 下载
        wget.download(one_paeg_url, "D:\git_proj\中科院")
        # 重命名
        # os.rename(dois[i].text.strip()[5:], filename[i] + ".pdf")

for page_url in page_urls:
    current_res = requests.get(page_url)
    current_html = current_res.text
    current_soup = BeautifulSoup(current_html, "html.parser")
    handleOnePage(current_soup)

