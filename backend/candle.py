# backend/candles.py
from binance.client import Client
import pandas as pd

# Public client (no API key required for market data)
client = Client()

def fetch_klines(symbol="BTCUSDT", interval="1m", limit=200):
    """
    Returns a pandas DataFrame for klines (OHLCV)
    """
    raw = client.get_klines(symbol=symbol, interval=interval, limit=limit)
    df = pd.DataFrame(raw, columns=[
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_asset_volume", "num_trades",
        "taker_buy_base_asset_vol", "taker_buy_quote_asset_vol", "ignore"
    ])
    # convert types
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms")
    df["close_time"] = pd.to_datetime(df["close_time"], unit="ms")
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df[["open_time","open","high","low","close","volume"]]
