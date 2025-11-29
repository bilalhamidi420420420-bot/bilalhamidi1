
import pandas as pd
def ema(series, n): return series.ewm(span=n, adjust=False).mean()
def rsi(series, n=14):
    delta = series.diff(); up = delta.clip(lower=0); down = -delta.clip(upper=0)
    ma_up = up.ewm(alpha=1/n, adjust=False).mean(); ma_down = down.ewm(alpha=1/n, adjust=False).mean()
    rs = ma_up/(ma_down+1e-8); return 100 - (100/(1+rs))
def macd(series, fast=12, slow=26, signal=9):
    ef=ema(series,fast); es=ema(series,slow); macd=ef-es; sig=macd.ewm(span=signal,adjust=False).mean(); hist=macd-sig
    return macd, sig, hist
def compute_indicators(df):
    c = df['close']; ind={}
    ind['ema9']=float(ema(c,9).iloc[-1]); ind['ema21']=float(ema(c,21).iloc[-1])
    ind['rsi14']=float(rsi(c,14).iloc[-1])
    macd_line, sig, hist = macd(c); ind['macd']=float(macd_line.iloc[-1]); ind['macd_signal']=float(sig.iloc[-1]); ind['macd_hist']=float(hist.iloc[-1])
    return ind
