# -*- coding: utf-8 -*-
"""tts.py - 用 Azure TTS 把稿件轉成 mp3"""

import html
import os
from datetime import datetime, timedelta, timezone

import requests

from config import AZURE_TTS_RATE, AZURE_TTS_REGION, AZURE_TTS_STYLE, AZURE_TTS_VOICE

TAIPEI_TZ = timezone(timedelta(hours=8))


def get_access_token():
    """取得 Azure TTS 的短期 access token(有效期 10 分鐘)。"""
    key = os.environ["AZURE_TTS_KEY"]
    url = f"https://{AZURE_TTS_REGION}.api.cognitive.microsoft.com/sts/v1.0/issueToken"
    resp = requests.post(url, headers={"Ocp-Apim-Subscription-Key": key}, timeout=10)
    resp.raise_for_status()
    return resp.text


def build_ssml(script: str) -> str:
    """包裝 SSML,使用 newscast 風格。"""
    safe_text = html.escape(script)
    return f"""<speak version='1.0' xml:lang='zh-TW' xmlns:mstts='https://www.w3.org/2001/mstts'>
  <voice name='{AZURE_TTS_VOICE}'>
    <mstts:express-as style='{AZURE_TTS_STYLE}'>
      <prosody rate='{AZURE_TTS_RATE}'>{safe_text}</prosody>
    </mstts:express-as>
  </voice>
</speak>"""


def synthesize(script: str, output_path: str):
    """呼叫 Azure TTS,輸出 mp3。"""
    token = get_access_token()
    url = f"https://{AZURE_TTS_REGION}.tts.speech.microsoft.com/cognitiveservices/v1"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/ssml+xml",
        "X-Microsoft-OutputFormat": "audio-24khz-96kbitrate-mono-mp3",
        "User-Agent": "homepod-news-podcast",
    }
    ssml = build_ssml(script)

    resp = requests.post(url, headers=headers, data=ssml.encode("utf-8"), timeout=120)
    resp.raise_for_status()

    with open(output_path, "wb") as f:
        f.write(resp.content)

    size_kb = len(resp.content) / 1024
    print(f"✓ 音訊檔已產生: {output_path} ({size_kb:.1f} KB)")


def main():
    with open("script.txt", "r", encoding="utf-8") as f:
        script = f.read().strip()

    # 檔名用日期
    today_str = datetime.now(tz=TAIPEI_TZ).strftime("%Y-%m-%d")
    os.makedirs("episodes", exist_ok=True)
    output_path = f"episodes/{today_str}.mp3"

    synthesize(script, output_path)


if __name__ == "__main__":
    main()
