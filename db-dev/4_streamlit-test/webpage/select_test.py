from pathlib import Path
from bs4 import BeautifulSoup

html_data = Path('index.html').read_text(encoding='utf-8')
#print(html_data)

soup = BeautifulSoup(html_data, "html.parser")


print("h1        :", soup.select_one("h1").text)

print(soup.select('div.contents'))
print('='*20)

print(soup.select_one('div.contents').text)



print("h1        :", soup.select_one("h1").text)
print("h1, p     :", [tag.text for tag in soup.select("h1, p")])
print("div b     :", [tag.text for tag in soup.select("div b")])
print("div > b   :", [tag.text for tag in soup.select("div > b")])
print("div.contents :", soup.select_one("div.contents").name)
print("#special  :", soup.select_one("#special").text)
print("[id=special] :", soup.select_one('[id="special"]').text)


## 네이버환율정보
