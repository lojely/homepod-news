# -*- coding: utf-8 -*-
"""fetch_news.py - 從 RSS 抓取新聞並輸出 JSON"""

import json
import time
from datetime import datetime, timedelta, timezone

import feedparser

from config import NEWS_SOURCES

TAIPEI_TZ = timezone(timedelta(hours=8))


def fetch_from_source(source):
    """從單一 RSS 來源抓取新聞。"""
    print(f"→ 抓取 {source['name']} ...")
    try:
        feed = feedparser.parse(source["url"])
    except Exception as exc:
        print(f"  ✗ 失敗: {exc}")
        return []

    items = []
    cutoff = datetime.now(tz=TAIPEI_TZ) - timedelta(hours=24)
    for entry in feed.entries[: source["max_items"] * 2]:  # 先取多一點,後面過濾
        # 只取 24 小時內的新聞
        published = None
        if hasattr(entry, "published_parsed") and entry.published_parsed:
            published = datetime.fromtimestamp(
                time.mktime(entry.published_parsed), tz=timezone.utc
            ).astimezone(TAIPEI_TZ)
        if published and published < cutoff:
            continue

        items.append(
            {
                "source": source["name"],
                "category": source["category"],
                "title": entry.get("title", "").strip(),
                "summary": entry.get("summary", "").strip()[:500],
                "link": entry.get("link", ""),
                "published": published.isoformat() if published else None,
            }
        )
        if len(items) >= source["max_items"]:
            break

    print(f"  ✓ 取得 {len(items)} 則")
    return items


def main():
    all_items = []
    for source in NEWS_SOURCES:
        all_items.extend(fetch_from_source(source))

    # 儲存為 JSON,供下一步摘要使用
    output = {
        "fetched_at": datetime.now(tz=TAIPEI_TZ).isoformat(),
        "items": all_items,
    }
    with open("news_raw.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"\n總共抓到 {len(all_items)} 則新聞,已寫入 news_raw.json")


if __name__ == "__main__":
    main()
