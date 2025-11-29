
import requests, pandas as pd
OKX_CANDLES = "https://www.okx.com/api/v5/market/candles"
TF_MAP = {'1m':'1m','3m':'3m','5m':'5m','15m':'15m','30m':'30m','1h':'1H','4h':'4H','1d':'1D'}

def build_inst_id(symbol):
    s = symbol.upper()
    if s.endswith('USDT'):
        base = s[:-4]; return f"{base}-USDT-SWAP"
    return s

def fetch_klines_okx(symbol='BTC-USDT-SWAP', interval='15m', limit=200):
    inst = build_inst_id(symbol)
    params = {'instId': inst, 'bar': TF_MAP.get(interval, interval), 'limit': str(limit)}
    r = requests.get(OKX_CANDLES, params=params, timeout=15); r.raise_for_status()
    data = r.json()
    if data.get('code') not in (None, 0, '0'): raise Exception('OKX error: %s' % data)
    rows = []
    for it in data.get('data', []):
        ts=int(it[0]); o=float(it[1]); h=float(it[2]); l=float(it[3]); c=float(it[4]); v=float(it[5])
        rows.append([ts,o,h,l,c,v])
    rows.reverse()
    df = pd.DataFrame(rows, columns=['timestamp','open','high','low','close','volume'])
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    df.set_index('timestamp', inplace=True)
    return df
