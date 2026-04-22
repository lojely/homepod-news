# -*- coding: utf-8 -*-
"""publish.py - 產生/更新 Podcast RSS feed,供 HomePod 訂閱"""

import os
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

from config import (
    PODCAST_AUTHOR,
    PODCAST_BASE_URL,
    PODCAST_CATEGORY,
    PODCAST_DESCRIPTION,
    PODCAST_LANGUAGE,
    PODCAST_TITLE,
)

TAIPEI_TZ = timezone(timedelta(hours=8))
KEEP_DAYS = 30  # RSS 只保留最近 30 集


def load_script_preview():
    try:
        with open("script.txt", "r", encoding="utf-8") as f:
            script = f.read().strip()
        return script[:300] + ("..." if len(script) > 300 else "")
    except FileNotFoundError:
        return ""


def list_episodes():
    """列出 episodes/ 下所有 mp3,依日期排序(新→舊)。"""
    if not os.path.isdir("episodes"):
        return []
    files = sorted(
        [f for f in os.listdir("episodes") if f.endswith(".mp3")],
        reverse=True,
    )
    episodes = []
    cutoff = datetime.now(tz=TAIPEI_TZ) - timedelta(days=KEEP_DAYS)
    for fn in files:
        try:
            date_str = fn.replace(".mp3", "")
            pub_date = datetime.strptime(date_str, "%Y-%m-%d").replace(
                hour=7, minute=0, tzinfo=TAIPEI_TZ
            )
        except ValueError:
            continue
        if pub_date < cutoff:
            continue
        path = os.path.join("episodes", fn)
        size = os.path.getsize(path)
        episodes.append(
            {
                "date_str": date_str,
                "pub_date": pub_date,
                "filename": fn,
                "size": size,
            }
        )
    return episodes


def build_rss():
    episodes = list_episodes()
    preview = load_script_preview()

    now_str = format_datetime(datetime.now(tz=TAIPEI_TZ))

    items_xml = []
    for ep in episodes:
        url = f"{PODCAST_BASE_URL}/episodes/{ep['filename']}"
        title = f"{ep['date_str']} 每日早報"
        desc = preview if ep == episodes[0] else f"{ep['date_str']} 每日重點新聞彙整"
        items_xml.append(f"""    <item>
      <title>{escape(title)}</title>
      <description>{escape(desc)}</description>
      <pubDate>{format_datetime(ep['pub_date'])}</pubDate>
      <guid isPermaLink="false">{ep['date_str']}</guid>
      <enclosure url="{escape(url)}" length="{ep['size']}" type="audio/mpeg"/>
      <itunes:duration>300</itunes:duration>
      <itunes:author>{escape(PODCAST_AUTHOR)}</itunes:author>
      <itunes:explicit>false</itunes:explicit>
    </item>""")

    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
     xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"
     xmlns:content="http://purl.org/rss/1.0/modules/content/">
  <channel>
    <title>{escape(PODCAST_TITLE)}</title>
    <link>{escape(PODCAST_BASE_URL)}</link>
    <description>{escape(PODCAST_DESCRIPTION)}</description>
    <language>{PODCAST_LANGUAGE}</language>
    <lastBuildDate>{now_str}</lastBuildDate>
    <itunes:author>{escape(PODCAST_AUTHOR)}</itunes:author>
    <itunes:summary>{escape(PODCAST_DESCRIPTION)}</itunes:summary>
    <itunes:category text="{PODCAST_CATEGORY}"/>
    <itunes:explicit>false</itunes:explicit>
    <itunes:image href="{escape(PODCAST_BASE_URL)}/cover.jpg"/>
{chr(10).join(items_xml)}
  </channel>
</rss>
"""

    with open("feed.xml", "w", encoding="utf-8") as f:
        f.write(rss)
    print(f"✓ RSS feed 已更新,共 {len(episodes)} 集")


def cleanup_old():
    """刪掉超過保留天數的 mp3,節省 GitHub 儲存空間。"""
    if not os.path.isdir("episodes"):
        return
    cutoff = datetime.now(tz=TAIPEI_TZ) - timedelta(days=KEEP_DAYS)
    for fn in os.listdir("episodes"):
        if not fn.endswith(".mp3"):
            continue
        try:
            date_str = fn.replace(".mp3", "")
            file_date = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=TAIPEI_TZ)
        except ValueError:
            continue
        if file_date < cutoff:
            os.remove(os.path.join("episodes", fn))
            print(f"  ✗ 刪除舊集數: {fn}")


def main():
    cleanup_old()
    build_rss()


if __name__ == "__main__":
    main()
