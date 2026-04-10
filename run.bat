@echo off
echo 패키지 설치를 확인합니다...
pip install -r requirements.txt

echo.
echo 게임을 실행합니다...
streamlit run app.py
