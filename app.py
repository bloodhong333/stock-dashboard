import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime
import pytz
from streamlit_autorefresh import st_autorefresh

# 페이지 설정 (와이드 모드, 대시보드 제목)
st.set_page_config(page_title="실시간 4분할 주식 모니터", layout="wide")

# 모니터링할 4개 종목/지수 설정
TARGET_STOCKS = [
    {"name": "삼성전자", "ticker": "005930.KS", "unit": "원"},
    {"name": "SK하이닉스", "ticker": "000660.KS", "unit": "원"},
    {"name": "코스피 (KOSPI)", "ticker": "^KS11", "unit": "pt"},
    {"name": "코스닥 (KOSDAQ)", "ticker": "^KQ11", "unit": "pt"},
]

# 사이드바 설정 (공통 옵션)
st.sidebar.header("⚙️ 공통 옵션 설정")

# 🔄 자동 새로고침 옵션 추가 (초 단위)
refresh_interval = st.sidebar.selectbox("자동 갱신 주기", [10, 30, 60, 300], index=1)
# ms(밀리초) 단위로 변환하여 자동 새로고침 타이머 실행
st_autorefresh(interval=refresh_interval * 1000, key="datarefresh")

period = st.sidebar.selectbox("조회 기간", ["1d", "5d", "1mo", "6mo", "1y"], index=1)
interval = st.sidebar.selectbox("시간 간격", ["1m", "2m", "5m", "15m", "1d"], index=2)

# 한국 표준시(KST) 현재 시각
kst = pytz.timezone('Asia/Seoul')
now_kst = datetime.now(kst).strftime('%Y-%m-%d %H:%M:%S')

st.title("🖥️ 실시간 4분할 관제 대시보드")
st.caption(f"최종 갱신 시각 (KST): {now_kst}")

# 데이터 로드 함수 (60초 캐싱)
@st.cache_data(ttl=60)
def load_data(ticker, p, i):
    stock = yf.Ticker(ticker)
    df = stock.history(period=p, interval=i)
    return df

# 화면을 2행 2열(총 4개 구역)로 분할
row1_col1, row1_col2 = st.columns(2)
row2_col1, row2_col2 = st.columns(2)

grid = [row1_col1, row1_col2, row2_col1, row2_col2]

# 4개 종목 순회하며 화면에 그리기
for idx, item in enumerate(TARGET_STOCKS):
    with grid[idx]:
        st.subheader(f"{item['name']} ({item['ticker']})")
        
        try:
            df = load_data(item['ticker'], period, interval)
            
            if not df.empty:
                current_price = df['Close'].iloc[-1]
                prev_price = df['Close'].iloc[-2] if len(df) > 1 else current_price
                price_change = current_price - prev_price
                pct_change = (price_change / prev_price) * 100
                unit = item['unit']
                
                # 핵심 지표 (현재가 및 등락률)
                st.metric(
                    label="현재가 / 지수",
                    value=f"{current_price:,.2f} {unit}",
                    delta=f"{price_change:+,.2f} ({pct_change:+.2f}%)"
                )
                
                # 미니 캔들스틱 차트 (4등분 화면에 맞게 컴팩트한 높이로 설정)
                fig = go.Figure(data=[go.Candlestick(
                    x=df.index,
                    open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'],
                    name=item['name']
                )])
                fig.update_layout(
                    margin=dict(l=10, r=10, t=10, b=10),
                    height=320,  # 한 화면에 4개가 쏙 들어오는 높이
                    template="plotly_dark",
                    xaxis_rangeslider_visible=False  # 미니 차트용 하단 슬라이더 숨김
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("데이터를 불러올 수 없습니다.")
                
        except Exception as e:
            st.error(f"오류 발생: {e}")

    # 구분선 넣기
    if idx == 1:
        st.divider()
