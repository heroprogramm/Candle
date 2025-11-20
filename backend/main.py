# backend/main.py
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from backend.candles import fetch_klines

app = FastAPI(title="Crypto Candles API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to your front-end origin in production
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Crypto Candles API running"}

@app.get("/candles")
def candles(symbol: str = Query("BTCUSDT"), interval: str = Query("1m"), limit: int = Query(200)):
    """
    Returns OHLCV candles as JSON for the requested symbol/interval.
    Example: /candles?symbol=BTCUSDT&interval=1m&limit=100
    """
    df = fetch_klines(symbol=symbol, interval=interval, limit=limit)
    # convert to JSON-friendly
    data = df.to_dict(orient="records")
    return {"symbol": symbol, "interval": interval, "count": len(data), "candles": data}
