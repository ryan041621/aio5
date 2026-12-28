from urllib.parse import urlencode
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

# 1. 네이버에서 '환율' 검색 결과 HTML 가져오기
url = "https://search.naver.com/search.naver?" + urlencode(
    {"where": "nexearch", "query": "환율"}
)
# User-Agent: 일반 브라우저의 요청처럼 보이도록 넣는 헤더
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
}

with urlopen(Request(url, headers=headers), timeout=10) as response:
    html_data = response.read().decode("utf-8")

# 2. '은행 고시환율' 영역 찾기
soup = BeautifulSoup(html_data, "html.parser")
box = soup.select_one("div._exchange_rate_banks_official")

if box is None:
    raise SystemExit("환율 영역을 찾지 못했습니다. 네이버 페이지 구조가 바뀌었을 수 있습니다.")

# 3. 나라별(li)로 필요한 값만 꺼내기
rates = []
for li in box.select("ul.list_item > li"):
    change, percent = li.select("span.n_ch > em")  # em이 2개: 변동액, 등락률
    rates.append(
        {
            "국가": li.select_one("span.name").text.strip(),
            "통화": li.select_one("dt > em").text.strip(),
            "환율": float(li.select_one("strong").text.replace(",", "")),
            "방향": li.select_one("span.ico").text.strip(),
            "전일대비": float(change.text.replace(",", "")),
            "등락률": percent.text.strip(),
        }
    )

# 4. 출력
print("기준:", box.select_one("span.update_info").text.replace("3개월 차트", "").strip())
for r in rates:
    print(f"{r['국가']} ({r['통화']}): {r['환율']:,.2f}원  {r['방향']} {r['전일대비']} ({r['등락률']})")


