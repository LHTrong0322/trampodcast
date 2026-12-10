"""Kiểm tra từng key Gemini còn lượt đọc giọng (TTS) và lượt viết chữ không. Mỗi key thử 1 câu rất ngắn. Không in khoá ra log."""
import os

import requests

import sys
only = [x.strip() for x in sys.argv[1].split(",") if x.strip()] if len(sys.argv) >= 2 else []
NAMES = [n for n in (["INSIGHT_GEMINI_API_KEY", "GEMINI_API_KEY", "GEMINI_API_KEY2"] + [f"GEMINI_API_KEY{i}" for i in range(3, 10)])
         if not only or n in only]
URL = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"


def probe(key: str, model: str, tts: bool) -> str:
    body = {"contents": [{"parts": [{"text": ("Đọc tự nhiên: Chào mừng mọi người đã quay trở lại với Smart Penguin Insights. ""Hôm nay mình phân tích một thesis về altcoin, revenue và buyback.") if tts else "Trả lời đúng 1 chữ: ok"}]}]}
    if tts:
        body["generationConfig"] = {"responseModalities": ["AUDIO"],
                                    "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Ludo"}}}}
    try:
        r = requests.post(URL.format(m=model), params={"key": key}, json=body, timeout=30)
    except requests.Timeout:
        return "TIMEOUT (30s)"
    except requests.RequestException as e:
        return f"LỖI MẠNG: {str(e)[:100]}"
    if r.status_code == 200:
        return "CÒN LƯỢT"
    msg = r.json().get("error", {}).get("message", "")[:120] if r.headers.get("content-type", "").startswith("application/json") else r.text[:120]
    if r.status_code == 429:
        return "HẾT LƯỢT (429)" + (" trong ngày" if "PerDay" in r.text or "per day" in r.text.lower() else ", có thể chỉ giới hạn mỗi phút")
    return f"LỖI {r.status_code}: {msg}"


seen = {}
report = []
for n in NAMES:
    k = os.getenv(n, "").strip()
    if not k:
        line = f"{n}: TRỐNG (chưa cài secret)"
        print(line, flush=True)
        report.append(line)
        continue
    if k in seen:
        line = f"{n}: TRÙNG với {seen[k]}"
        print(line, flush=True)
        report.append(line)
        continue
    seen[k] = n
    line = (f"{n}: TTS = {probe(k, 'gemini-3.8-flash-tts', True)} | "
            f"Text = {probe(k, 'gemini-3.8-flash', False)}")
    print(line, flush=True)
    report.append(line)

summary = "\n".join(report)
enc = summary.replace("%", "%25").replace("\n", "%0A")
print(f"::notice title=Kết quả kiểm tra key Gemini::{enc}", flush=True)
tok, chat = os.getenv("TELEGRAM_BOT_TOKEN", "").strip(), os.getenv("TELEGRAM_CHAT_ID", "").strip()
if tok and chat:
    try:
        requests.post(f"https://api.telegram.org/bot{tok}/sendMessage",
                      data={"chat_id": chat, "text": "🔑 Kiểm tra dàn key Gemini:\n\n" + summary}, timeout=20)
    except Exception:
        pass
