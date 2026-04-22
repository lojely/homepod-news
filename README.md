# Jerry 的每日早報 (HomePod 自製新聞 Podcast)

自動化流程:每天凌晨抓新聞 → Claude 摘要 → Azure TTS 轉語音 → 發布成 Podcast → HomePod 早上自動播放。

## 架構

```
GitHub Actions (06:30 台灣時間)
    ↓
fetch_news.py   抓 RSS(中央社、BBC、Reuters、Yahoo Finance、CNBC)
fetch_market.py 抓美股指數 + 台股 ADR 收盤價(yfinance)
    ↓
summarize.py    Claude API 整理成四段式主播稿
                (國內要聞 → 國際焦點 → 美股市場快訊 → 收尾)
    ↓
tts.py          Azure TTS 轉 mp3(台灣口音女聲,newscast 風格)
    ↓
publish.py      更新 feed.xml
    ↓
GitHub Pages    託管 mp3 與 RSS
    ↓
HomePod 訂閱 Podcast,「家庭」App 排程早上播放
```

## 每日內容

- **國內要聞** 2-3 則:來自中央社政治、財經
- **國際焦點** 2 則:來自 BBC、Reuters
- **美股市場快訊**:
  - 四大指數收盤:S&P 500、Nasdaq、道瓊、費半
  - 台股 ADR:台積電、聯電、日月光、中華電
  - 1-2 則影響美股的財經新聞(Yahoo Finance / CNBC)
- 全長約 4-5 分鐘

## 一次性設定步驟

### 1. 建立 GitHub 專案

在 GitHub 新建一個 repo,例如 `homepod-news`,把這整個資料夾 push 上去。

### 2. 開啟 GitHub Pages

- Repo → Settings → Pages
- Source 選擇 `Deploy from a branch`,branch 選 `main` 的 `/ (root)`
- 開啟後你會拿到一個網址,例如 `https://你的帳號.github.io/homepod-news`
- 把這個網址填進 `config.py` 的 `PODCAST_BASE_URL`

### 3. 申請 API Keys

**Anthropic API Key**(Claude 用)
- 到 https://console.anthropic.com/ 申請,拿到 `sk-ant-...` 開頭的 key

**Azure TTS Key**(文字轉語音,免費額度夠用)
- 到 https://portal.azure.com/ 建立免費帳號
- 搜尋並建立 `Speech Service` 資源,Region 選 `East Asia`
- 免費方案:F0,每月 50 萬字元免費
- 建立後在「Keys and Endpoint」複製 KEY 1

### 4. 把 Keys 放進 GitHub Secrets

Repo → Settings → Secrets and variables → Actions → New repository secret,新增兩個:
- `ANTHROPIC_API_KEY` = 你的 Anthropic key
- `AZURE_TTS_KEY` = 你的 Azure Speech key

### 5. 手動測試一次

Repo → Actions → `Daily News Podcast` → `Run workflow`

跑完後你應該能在 `episodes/2026-04-20.mp3` 看到第一集,也能在瀏覽器打開 `https://你的帳號.github.io/homepod-news/feed.xml` 看到 RSS。

### 6. 在 iPhone 訂閱這個 Podcast

- 打開「Podcast」app → 搜尋列旁邊點「...」→「依據網址加入節目」
- 貼上 `https://你的帳號.github.io/homepod-news/feed.xml`
- 現在你就訂閱了你的私人新聞節目

### 7. 在「家庭」App 設定早上自動化

- 打開「家庭」app → 自動化 → ＋ → 加入自動化操作
- 選「時間」→ 設 07:00 → 重複:每天
- 配件選 HomePod(兩台都勾)
- 動作 1:播放 Apple Music(選一首 3 分鐘的輕音樂)
- 再建一個 07:04 的自動化
- 動作 2:播放 Podcast → 選「Jerry 的每日早報」→ 最新一集

### 8. 自訂語音(可選)

想換男聲?改 `config.py` 的 `AZURE_TTS_VOICE`:
- `zh-TW-HsiaoChenNeural` 女聲 新聞主播感(預設)
- `zh-TW-YunJheNeural` 男聲 穩重
- `zh-TW-HsiaoYuNeural` 女聲 年輕活潑

## 本地測試

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="sk-ant-..."
export AZURE_TTS_KEY="..."
python fetch_news.py
python fetch_market.py
python summarize.py
python tts.py
python publish.py
```

## 成本估算

- GitHub Actions:每天 ~2 分鐘,每月 ~60 分鐘,遠低於免費額度 2000 分鐘
- GitHub Pages:免費
- Anthropic API:Claude Opus 每次 ~$0.03,一個月約 $1
- Azure TTS:F0 免費方案每月 50 萬字元,每天 1500 字 × 30 天 = 4.5 萬字,免費額度內

**月成本約 $1 美金(只有 Claude API)**,其他全部免費。

## 疑難排解

**GitHub Actions 跑失敗?**
到 Actions 頁面點進失敗的 run 看 log,常見原因:
- Secrets 名稱打錯
- Azure TTS region 不符(`config.py` 的 region 要跟你 Azure 資源建立時選的一致)
- RSS 來源暫時失效(隔天會自動恢復)

**HomePod 沒抓到新集數?**
Podcast app 預設每小時才更新一次。在 iPhone 的 Podcast app 下拉刷新就會立刻抓。

**想調整新聞比重?**
改 `config.py` 的 `NEWS_SOURCES`,每個來源的 `max_items` 控制取幾則。

**想加減股票 ADR 或指數?**
改 `fetch_market.py` 最上面的 `US_INDICES` 和 `TW_ADRS` 字典。想追蹤個股 Nvidia、蘋果?直接加進去:
```python
US_STOCKS = {
    "NVDA": "輝達",
    "AAPL": "蘋果",
}
```
然後在 `main()` 裡加一個抓取區塊即可。

**要加台股大盤嗎?**
yfinance 有 `^TWII`(加權指數),但因為台股開盤時腳本已跑完,抓到的是前一天收盤,實用性不如美股。如果要「昨天台股 vs 今早美股」的對照,可以加進去:
```python
TW_INDICES = {
    "^TWII": "台股加權",
    "^TWOII": "櫃買指數",
}
```
# homepod-news
