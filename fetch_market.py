# -*- coding: utf-8 -*-
"""fetch_market.py - 抓取美股指數收盤、台股ADR 表現"""

import json
from datetime import datetime, timedelta, timezone

import yfinance as yf

TAIPEI_TZ = timezone(timedelta(hours=8))

# 美股主要指數
US_INDICES = {
    "^GSPC": "S&P 500",
    "^IXIC": "那斯達克",
    "^DJI": "道瓊工業",
    "^SOX": "費城半導體",
}

# 台灣在美 ADR
TW_ADRS = {
    "TSM": "台積電 ADR",
    "UMC": "聯電 ADR",
    "ASX": "日月光 ADR",
    "CHT": "中華電信 ADR",
}


def fetch_close_and_change(ticker: str) -> dict | None:
    """抓最近兩個交易日,計算收盤價與漲跌幅。"""
    try:
        t = yf.Ticker(ticker)
        # 取 5 天確保能拿到兩個交易日(遇假日)
        hist = t.history(period="5d", auto_adjust=False)
        if len(hist) < 2:
            return None
        latest = hist.iloc[-1]
        prev = hist.iloc[-2]
        close = float(latest["Close"])
        prev_close = float(prev["Close"])
        change = close - prev_close
        change_pct = (change / prev_close) * 100
        return {
            "close": round(close, 2),
            "change": round(change, 2),
            "change_pct": round(change_pct, 2),
            "date": latest.name.strftime("%Y-%m-%d"),
        }
    except Exception as exc:
        print(f"  ✗ {ticker} 失敗: {exc}")
        return None


def main():
    print("→ 抓取美股指數 ...")
    indices = {}
    for symbol, name in US_INDICES.items():
        data = fetch_close_and_change(symbol)
        if data:
            indices[name] = data
            sign = "↑" if data["change_pct"] >= 0 else "↓"
            print(f"  {sign} {name}: {data['close']} ({data['change_pct']:+.2f}%)")

    print("\n→ 抓取台股 ADR ...")
    adrs = {}
    for symbol, name in TW_ADRS.items():
        data = fetch_close_and_change(symbol)
        if data:
            data["ticker"] = symbol
            adrs[name] = data
            sign = "↑" if data["change_pct"] >= 0 else "↓"
            print(f"  {sign} {name}({symbol}): ${data['close']} ({data['change_pct']:+.2f}%)")

    output = {
        "fetched_at": datetime.now(tz=TAIPEI_TZ).isoformat(),
        "us_indices": indices,
        "tw_adrs": adrs,
    }
    with open("market_raw.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"\n市場數據已寫入 market_raw.json")


if __name__ == "__main__":
    main()
