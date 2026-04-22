# -*- coding: utf-8 -*-
"""每日新聞 Podcast 設定檔"""

# === 新聞 RSS 來源(台灣 + 國際 + 財經) ===
NEWS_SOURCES = [
    # 台灣
    {"name": "中央社國內政治", "url": "https://feeds.feedburner.com/rsscna/politics", "category": "tw", "max_items": 2},
    {"name": "中央社財經", "url": "https://feeds.feedburner.com/rsscna/finance", "category": "tw", "max_items": 2},
    # 國際
    {"name": "BBC World", "url": "https://feeds.bbci.co.uk/news/world/rss.xml", "category": "intl", "max_items": 2},
    {"name": "Reuters World", "url": "https://www.reutersagency.com/feed/?best-topics=business-finance&post_type=best", "category": "intl", "max_items": 2},
    # 美股與財經
    {"name": "Yahoo Finance 頭條", "url": "https://finance.yahoo.com/news/rssindex", "category": "finance", "max_items": 3},
    {"name": "CNBC Top News", "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114", "category": "finance", "max_items": 2},
]

# === TTS 設定 ===
AZURE_TTS_REGION = "eastasia"  # 台灣用東亞 region 最快
AZURE_TTS_VOICE = "zh-TW-HsiaoChenNeural"  # 女性主播,中性自然
AZURE_TTS_RATE = "+5%"  # 語速稍快,新聞口吻
AZURE_TTS_STYLE = "newscast"  # 新聞播報風格

# === Podcast 設定 ===
PODCAST_TITLE = "Jerry 的每日早報"
PODCAST_DESCRIPTION = "每天早上由 AI 自動彙整的重點新聞,涵蓋台灣與國際時事。"
PODCAST_AUTHOR = "Jerry"
PODCAST_LANGUAGE = "zh-tw"
PODCAST_CATEGORY = "News"
# 這個 URL 要改成你自己的 GitHub Pages 網址
PODCAST_BASE_URL = "https://YOUR_GITHUB_USERNAME.github.io/homepod-news"

# === 摘要長度控制 ===
TARGET_TOTAL_WORDS = 1600  # 中文字數,約 4-5 分鐘(含市場快訊)
MAX_HEADLINES = 10  # 最多幾則新聞
