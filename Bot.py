import os, time
import requests
import yfinance as yf
import pandas as pd
TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT = os.environ.get("CHAT_ID", "")
def send(t):
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data={"chat_id": CHAT, "text": t})
last = None
send("Test")
while True:
    try:
        df = yf.download("GC=F", period="5d", interval="15m", progress=False)
        if len(df) > 30:
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            df["e9"] = df["Close"].ewm(span=9, adjust=False).mean()
            df["e21"] = df["Close"].ewm(span=21, adjust=False).mean()
            d = df["Close"].diff()
            df["rsi"] = 100 - 100 / (1 + d.clip(lower=0).rolling(14).mean() / (-d.clip(upper=0).rolling(14).mean() + 0.0001))
            pc = df["Close"].shift(1)
            tr = pd.concat([df["High"] - df["Low"], (df["High"] - pc).abs(), (df["Low"] - pc).abs()], axis=1).max(axis=1)
            df["atr"] = tr.rolling(14).mean()
            c = df.iloc[-2]
            p = df.iloc[-3]
            key = str(c.name)
            if key != last:
                last = key
                price = float(c["Close"])
                atr = float(c["atr"])
                if p["e9"] < p["e21"] and c["e9"] > c["e21"] and float(c["rsi"]) < 70:
                    send(f"BUY GOLD M15\nEntry ~{price:.2f}\nSL {price - 1.5*atr:.2f}\nTP {price + 3*atr:.2f}\nRSI {float(c['rsi']):.0f}")
                if p["e9"] > p["e21"] and c["e9"] < c["e21"] and float(c["rsi"]) > 30:
                    send(f"SELL GOLD M15\nEntry ~{price:.2f}\nSL {price + 1.5*atr:.2f}\nTP {price - 3*atr:.2f}\nRSI {float(c['rsi']):.0f}")
    except Exception as e:
        print(e)
    time.sleep(60)
