# -*- coding: utf-8 -*-
"""summarize.py - 用 Claude API 把新聞 + 市場資料整理成主播稿"""

import json
import os
from datetime import datetime, timedelta, timezone

import anthropic

from config import MAX_HEADLINES, TARGET_TOTAL_WORDS

TAIPEI_TZ = timezone(timedelta(hours=8))


SYSTEM_PROMPT = f"""你是一位專業的中文財經新聞廣播主播,負責撰寫每日早報的播報稿。
聽眾是台灣投資人,早上通勤前想掌握國內外時事與美股動態,為台股開盤做準備。

任務:從提供的新聞與市場資料中,撰寫一份適合朗讀的廣播稿,全長約 {TARGET_TOTAL_WORDS} 個中文字。

稿件結構(依序):
1. 【開場】(約 30 字):問早並報今天日期星期,例如「Jerry 早安,今天是四月二十日星期一,這是您的每日早報」
2. 【國內要聞】(約 300 字):挑 2-3 則台灣最重要新聞
3. 【國際焦點】(約 300 字):挑 2 則國際大事
4. 【美股市場快訊】(約 400 字):先念四大指數收盤與漲跌幅,再帶台股 ADR 表現(特別強調台積電 ADR),最後補 1-2 則影響市場的美股新聞
5. 【收盤收尾】(約 30 字):一句話收尾,例如「以上是今天的重點早報,祝您投資順利,有個美好的一天」

撰寫原則:
- 用口語、短句,避免冗長書面用語
- 數字要念得出來:「升 1.2%」說成「上漲百分之一點二」,「$180.5」說成「一百八十點五美元」
- 漲跌要明確:「上漲」「下跌」「收紅」「收黑」,配合幅度形容(小漲、大漲、重挫等)
- 台積電 ADR 如果和台股收盤價折算差距大,可以提示「ADR 溢價或折價的情況」(TSM 一股相當於台積電 5 股普通股)
- 段落間用「接下來看國際方面」「美股昨夜收盤情況如何」等口語銜接
- 絕對不加 Markdown、# 符號、【】、*、編號(第一則、第二則),因為這份稿會直接被 TTS 朗讀
- 不加任何括號補充說明,用白話直接講清楚"""


def load_news():
    with open("news_raw.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_market():
    try:
        with open("market_raw.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def format_market_block(market: dict) -> str:
    """把市場資料整理成給 Claude 參考的純文字。"""
    if not market:
        return "(今天沒有抓到市場資料,請跳過美股市場快訊段落)"

    lines = ["【美股指數收盤】"]
    for name, d in market.get("us_indices", {}).items():
        arrow = "上漲" if d["change_pct"] >= 0 else "下跌"
        lines.append(
            f"  {name}: 收 {d['close']},{arrow} {abs(d['change']):.2f} 點,幅度 {d['change_pct']:+.2f}% ({d['date']})"
        )

    lines.append("\n【台股 ADR 表現】")
    for name, d in market.get("tw_adrs", {}).items():
        arrow = "上漲" if d["change_pct"] >= 0 else "下跌"
        lines.append(
            f"  {name} ({d['ticker']}): 收 ${d['close']},{arrow} {d['change_pct']:+.2f}% ({d['date']})"
        )

    return "\n".join(lines)


def build_user_message(news_data, market_data):
    now = datetime.now(tz=TAIPEI_TZ)
    weekday = ["一", "二", "三", "四", "五", "六", "日"][now.weekday()]
    header = f"今天是 {now.year} 年 {now.month} 月 {now.day} 日,星期{weekday}。\n\n"

    # 市場資料放最前面,強調重要性
    header += "=== 市場資料(請務必納入美股市場快訊段落)===\n"
    header += format_market_block(market_data) + "\n\n"

    # 新聞素材
    header += "=== 新聞素材 ===\n"
    lines = []
    for i, item in enumerate(news_data["items"], 1):
        cat_map = {"tw": "國內", "intl": "國際", "finance": "財經"}
        cat_label = cat_map.get(item["category"], "其他")
        lines.append(
            f"[{i}] ({cat_label}/{item['source']}) {item['title']}\n    {item['summary']}\n"
        )

    return (
        header
        + "\n".join(lines)
        + f"\n\n請依規範寫出約 {TARGET_TOTAL_WORDS} 字的播報稿,記得四大段結構,美股市場快訊段落要詳盡。"
    )


def main():
    news = load_news()
    market = load_market()
    if not news["items"] and not market:
        raise RuntimeError("沒有抓到任何新聞或市場資料,無法產生稿件")

    client = anthropic.Anthropic()

    message = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": build_user_message(news, market)}],
    )

    script = message.content[0].text.strip()

    with open("script.txt", "w", encoding="utf-8") as f:
        f.write(script)

    output = {
        "generated_at": datetime.now(tz=TAIPEI_TZ).isoformat(),
        "word_count": len(script),
        "script": script,
    }
    with open("script.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"✓ 稿件已產生 ({len(script)} 字)")
    print(f"─── 內容預覽 ───\n{script[:300]}...\n")


if __name__ == "__main__":
    main()
