import time

from playwright.sync_api import sync_playwright


def run_crawler():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.goto("http://127.0.0.1:5500/jstest.html")
        print(f"입력 전 화면의 이름 : {page.inner_text('#resultName')}")

        page.fill("#nameInput", "파이썬 크롤러")
        page.click("#submitBtn")

        result_text = page.inner_text("#resultName")
        print(f"화면에 출력된 이름 : {result_text}")

        # 결과 화면을 눈으로 확인할 수 있도록 5초간 브라우저를 열어 둔다
        print("결과 확인을 위해 5초간 대기합니다...")
        time.sleep(5)

        browser.close()


run_crawler()