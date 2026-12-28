# %%
# 금시세 스크래핑 - koreagoldx.co.kr
# 페이지 버튼 클릭으로 3페이지 수집

# 페이징 요소 추가 프롬프트
#<span class="tabulator-pages"><button class="tabulator-page active" type="button" role="button" aria-label="Show Page 1" title="Show Page 1" data-page="1">1</button><button class="tabulator-page" type="button" role="button" aria-label="Show Page 2" title="Show Page 2" data-page="2">2</button><button class="tabulator-page" type="button" role="button" aria-label="Show Page 3" title="Show Page 3" data-page="3">3</button><button class="tabulator-page" type="button" role="button" aria-label="Show Page 4" title="Show Page 4" data-page="4">4</button><button class="tabulator-page" type="button" role="button" aria-label="Show Page 5" title="Show Page 5" data-page="5">5</button><button class="tabulator-page" type="button" role="button" aria-label="Show Page 6" title="Show Page 6" data-page="6">6</button><button class="tabulator-page" type="button" role="button" aria-label="Show Page 7" title="Show Page 7" data-page="7">7</button><button class="tabulator-page" type="button" role="button" aria-label="Show Page 8" title="Show Page 8" data-page="8">8</button><button class="tabulator-page" type="button" role="button" aria-label="Show Page 9" title="Show Page 9" data-page="9">9</button><button class="tabulator-page" type="button" role="button" aria-label="Show Page 10" title="Show Page 10" data-page="10">10</button></span>
# 페이지 네비게이터 요소가 위와 같아.  3페이지까지 가져오기 위해서는 페이지 네비게이터의 버튼을 클릭하여 데이터를 로드한 후, 각 페이지의 데이터를 추출해야 합니다. 아래는 Playwright를 사용하여 3페이지까지 데이터를 스크래핑하는 코드입니다.


# [해설] [전체 흐름]
# [해설] 1) Playwright로 브라우저를 띄워 페이지 접속 (표가 JavaScript로 그려져 requests만으로는 수집이 어려움)
# [해설] 2) 페이지 번호 버튼을 클릭하며 각 페이지의 HTML 확보
# [해설] 3) BeautifulSoup으로 HTML에서 표 데이터 추출
# [해설] 4) 컬럼명을 한국어로 바꿔 CSV로 저장

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import csv
import time

# %%
# [해설] 이 사이트의 표는 <table>이 아니라 Tabulator 라이브러리가 만든 <div> 구조
# [해설]   행: div.tabulator-row / 셀: div.tabulator-cell / 컬럼명: 셀의 tabulator-field 속성
# [해설] 반환값: 행마다 {컬럼명: 값} 딕셔너리를 담은 리스트
def parse_rows(html):
    """HTML에서 행 데이터 추출"""
    soup = BeautifulSoup(html, 'html.parser')
    rows = soup.find_all('div', class_='tabulator-row')
    
    data = []
    for row in rows:
        cells = row.find_all('div', class_='tabulator-cell')
        if not cells:
            continue
        
        row_data = {}
        for cell in cells:
            # [해설] 컬럼명 읽기 (속성이 없으면 빈 문자열 → 아래에서 건너뜀)
            field = cell.get('tabulator-field', '')
            if not field:
                continue
            # 내부 resize-handle div 제거 후 텍스트 추출
            for inner in cell.find_all('div'):
                inner.decompose()
            row_data[field] = cell.text.strip()
        
        if row_data:
            data.append(row_data)
    
    return data


# [해설] 1페이지부터 total_pages까지 순회하며 모든 행을 하나의 리스트로 모아 반환
def scrape_gold_price(total_pages=3):
    all_data = []
    
    with sync_playwright() as p:
        # [해설] headless=True: 브라우저 창 없이 실행 (동작을 눈으로 보려면 False)
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        print("페이지 로딩 중...")
        # [해설] domcontentloaded: HTML 구조만 준비되면 진행 (timeout 단위는 밀리초)
        page.goto("https://koreagoldx.co.kr/price/gold",
                  wait_until="domcontentloaded", timeout=30000)
        # [해설] 표는 JavaScript가 나중에 그리므로 셀이 나타날 때까지 추가로 대기
        page.wait_for_selector(".tabulator-cell", timeout=15000)
        print("✅ 페이지 로드 완료!")
        
        for page_num in range(1, total_pages + 1):
            print(f"\n📄 {page_num}페이지 수집 중...")
            
            # 1페이지는 이미 로드됨, 2페이지부터 버튼 클릭
            if page_num > 1:
                # data-page 속성으로 버튼 선택 후 클릭
                btn_selector = f'button.tabulator-page[data-page="{page_num}"]'
                page.click(btn_selector)
                
                # 데이터 갱신 대기
                # [해설] 클릭 직후에는 이전 페이지의 행이 남아 있어 wait_for_selector가 바로 통과할 수 있음
                # [해설] → 실제 갱신 대기는 sleep이 담당 (1.5초보다 느리면 이전 페이지가 중복 수집될 수 있음)
                time.sleep(1.5)
                page.wait_for_selector(".tabulator-row", timeout=10000)
            
            # 현재 페이지 HTML 파싱
            # [해설] page.content(): JavaScript 실행 결과가 반영된 현재 시점의 HTML
            html = page.content()
            rows = parse_rows(html)
            # [해설] extend: 리스트를 통째로 넣지 않고 행을 하나씩 이어 붙임
            all_data.extend(rows)
            print(f"  ✅ {len(rows)}행 수집")
        
        browser.close()
    
    return all_data


# %%
# 실행
data = scrape_gold_price(total_pages=3)
print(f"\n총 수집: {len(data)}행")

if data:
    print(f"컬럼: {list(data[0].keys())}")
    print(f"\n샘플 데이터:")
    for row in data[:3]:
        print(f"  {row}")

# %%
# 컬럼명 한국어 변환 (실행 후 실제 컬럼명 확인하여 수정)
# [해설] 주의: 저장된 CSV 기준 실제 컬럼은 date, s_pure, p_pure, p_18k, p_14k
# [해설] → 아래 키 중 s_pure만 일치하며, 나머지 컬럼은 영문명 그대로 저장됨
col_map = {
    's_date':  '날짜',
    's_pure':  '순금(원/g)',
    's_18k':   '18K(원/g)',
    's_14k':   '14K(원/g)',
    's_buy':   '매입가',
    's_sell':  '매도가',
}
# [해설] 모든 행의 키를 모아 중복 제거 (dict.fromkeys는 set과 달리 순서 유지)
fields = list(dict.fromkeys(key for row in data for key in row))
# [해설] 매핑에 없는 컬럼은 원래 이름을 그대로 사용
headers = [col_map.get(key, key) for key in fields]

print("\n미리보기:")
# [해설] *로 리스트를 풀어 값들을 탭으로 구분해 출력
print(*headers, sep="\t")
for row in data[:10]:
    print(*(row.get(key, "") for key in fields), sep="\t")
print(f"\n크기: ({len(data)}, {len(fields)})")

# [해설] newline="": Windows에서 행 사이에 빈 줄이 생기는 것 방지
# [해설] utf-8-sig: Excel에서 열어도 한글이 깨지지 않도록 BOM 추가
# [해설] 상대 경로이므로 스크립트를 실행한 폴더에 저장됨
with open('gold_price_3pages.csv', 'w', newline='', encoding='utf-8-sig') as file:
    writer = csv.writer(file)
    writer.writerow(headers)
    for row in data:
        writer.writerow(row.get(key, "") for key in fields)
print("\n✅ gold_price_3pages.csv 저장 완료!")
