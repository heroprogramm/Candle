# frontend/streamlit_app.py
import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

# Use your backend URL
BACKEND_URL = "http://127.0.0.1:8000/candles"

# Local uploaded image path (logo). Provided by you earlier.
# The system will transform the path to a URL when serving images if needed.
LOGO_PATH = "C:\\Users\\umera\\OneDrive\\Desktop\\candle\\icon3.png"

st.set_page_config(page_title="Crypto Candles", layout="wide", initial_sidebar_state="auto")

def get_binance_data(symbol="BTCUSDT", interval="1h", limit=100):
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    data = requests.get(url).json()
    return data

# Sidebar
st.sidebar.image(LOGO_PATH, width=160)
st.sidebar.title("Crypto Candles")
symbol = st.sidebar.text_input("Symbol", "BTCUSDT")
interval = st.sidebar.selectbox("Interval", ["1m","3m","5m","15m","30m","1h","4h","1d"], index=2)
limit = st.sidebar.slider("Candles to fetch", min_value=50, max_value=1000, value=200, step=50)
auto_refresh = st.sidebar.checkbox("Auto refresh every 5 seconds", value=False)

st.title(f"{symbol} — Candlestick Chart ({interval})")
st.write("Data source: Binance public API (via backend)")

def fetch_data():
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    r = requests.get(BACKEND_URL, params=params, timeout=10)
    r.raise_for_status()
    payload = r.json()
    candles = payload["candles"]
    df = pd.DataFrame(candles)
    # rename time column if needed
    if "open_time" in df.columns:
        df.rename(columns={"open_time":"time"}, inplace=True)
    df["time"] = pd.to_datetime(df["time"])
    df.sort_values("time", inplace=True)
    return df

# initial fetch
try:
    df = fetch_data()
except Exception as e:
    st.error(f"Error fetching data from backend: {e}")
    st.stop()

# Plotly candlestick
fig = go.Figure(data=[go.Candlestick(
    x=df["time"],
    open=df["open"],
    high=df["high"],
    low=df["low"],
    close=df["close"],
    increasing_line_color="#00B894", decreasing_line_color="#d63031",
    name=symbol
)])
fig.update_layout(
    template="plotly_dark",
    margin=dict(l=10, r=10, t=30, b=20),
    xaxis_rangeslider_visible=False,
    height=700,
)

# show last price horizontal dashed line
last_price = df["close"].iloc[-1]
fig.add_hline(y=last_price, line_dash="dash", line_color="white", annotation_text=f"Price: {last_price:.2f}", annotation_position="top left")

st.plotly_chart(fig, use_container_width=True)

# show data table and small indicators
with st.expander("Show latest candles"):
    st.dataframe(df.tail(10).reset_index(drop=True))

# auto refresh loop (client-side)
if auto_refresh:
    st.experimental_rerun()
else:
    st.write("Toggle **Auto refresh** to keep the chart updated automatically.")
