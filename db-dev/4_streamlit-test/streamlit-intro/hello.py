# 1. Streamlit 라이브러리를 불러옵니다.
import streamlit as st

# 2. 앱의 제목을 설정합니다. 페이지 내에 표시될 제목입니다.
st.title("나의 첫 Streamlit 앱")

# 3. st.write()로 텍스트를 화면에 표시합니다.
st.write("안녕하세요, Streamlit!")
st.write("이것은 Streamlit으로 만든 매우 간단한 웹 애플리케이션입니다.")

# 4. 헤더와 마크다운으로 추가 텍스트를 넣습니다.
st.header("Streamlit의 주요 기능 맛보기")
st.markdown("""
Streamlit을 사용하면 다음과 같은 일들을 쉽게 할 수 있습니다:
- 텍스트, 데이터, 차트, 이미지 등을 웹 페이지에 표시
- 버튼, 슬라이더, 텍스트 입력창 등 인터랙티브한 위젯 추가
- Python 코드만으로 데이터 과학 및 머신러닝 프로젝트 공유

이제 막 Streamlit 여정을 시작하신 것을 축하합니다.
""")


count = 0

if st.button('증가'):
    count += 1

st.write(f'{count}')

# 5. 성공 메시지를 표시합니다.
st.success("성공적으로 첫 앱을 만들었습니다!")