import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime
import pytz

# 페이지 기본 설정
st.set_page_config(page_title="실시간 주식 대시보드", layout="wide")

# 사이드바 설정
st.sidebar.header("⚙️ 옵션 설정")
ticker_symbol = st.sidebar.text_input("종목 티커 입력", value="005930.KS")
period = st.sidebar.selectbox("조회 기간", ["1d", "5d", "1mo", "6mo", "1y"], index=1)
interval = st.sidebar.selectbox("시간 간격", ["1m", "2m", "5m", "15m", "1d"], index=2)

# 한국 표준시(KST) 기준 현재 시각
kst = pytz.timezone('Asia/Seoul')
now_kst = datetime.now(kst).strftime('%Y-%m-%d %H:%M:%S')

st.title("📈 실시간 주식 모니터링 대시보드")
st.caption(f"최종 갱신 시각 (KST): {now_kst}")

# 데이터 로드 함수 (60초 단위 캐싱)
@st.cache_data(ttl=60)
def load_data(ticker, p, i):
    stock = yf.Ticker(ticker)
    df = stock.history(period=p, interval=i)
    info = stock.info
    return df, info

try:
    df, info = load_data(ticker_symbol, period, interval)
    
    if not df.empty:
        # 최근 가격 정보 계산
        current_price = df['Close'].iloc[-1]
        prev_price = df['Close'].iloc[-2] if len(df) > 1 else current_price
        price_change = current_price - prev_price
        pct_change = (price_change / prev_price) * 100
        
        currency = "원" if ticker_symbol.endswith(".KS") or ticker_symbol.endswith(".KQ") else "$"
        
        # 종목명 표시
        st.subheader(f"{info.get('shortName', ticker_symbol)} ({ticker_symbol})")
        
        # 지표 카드
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("현재가", f"{current_price:,.2f} {currency}", f"{price_change:+,.2f} ({pct_change:+.2f}%)")
        col2.metric("고가", f"{df['High'].max():,.2f} {currency}")
        col3.metric("저가", f"{df['Low'].min():,.2f} {currency}")
        col4.metric("거래량", f"{int(df['Volume'].iloc[-1]):,}주")

        # 캔들스틱 차트
        fig = go.Figure(data=[go.Candlestick(
            x=df.index,
            open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'],
            name="주가"
        )])
        fig.update_layout(
            title="주가 추이 (Candlestick Chart)",
            xaxis_title="시간", yaxis_title="가격",
            template="plotly_dark", height=500
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("데이터를 가져올 수 없습니다. 올바른 티커명을 입력해 주세요.")

except Exception as e:
    st.error(f"오류가 발생했습니다: {e}")