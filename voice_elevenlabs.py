"""Thử giọng ElevenLabs bằng secret VOICE (hoặc ELEVENLABS_API_KEY) và gửi bản audio vào Telegram.

Dùng:
  python voice_elevenlabs.py --voice-id dav7nvaxqXX8sgyuguxt
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

import requests

DEFAULT_VOICE_ID = "dav7nvaxqXX8sgyuguxt"
DEFAULT_MODEL = "eleven_multilingual_v2"
DEFAULT_TEXT = (
    "Chào mọi người, đây là bản tin crypto tuần này. "
    "Thị trường vừa trải qua một tuần đỏ lửa khi hơn sáu tỷ đô bị thanh lý chỉ trong bảy ngày. "
    "Bitcoin giảm mười ba phần trăm, trong khi CZ lên tiếng phủ nhận tin đồn Binance xả coin. "
    "Ở mảng vĩ mô, Fed phát tín hiệu có thể tăng lãi suất thêm nửa phần trăm vào tháng mười hai, "
    "tạo áp lực lên cả Bitcoin lẫn cổ phiếu công nghệ. "
    "Đây không phải lời khuyên đầu tư, mọi người nhớ tự nghiên cứu kỹ nhé."
)

API_BASE = "https://api.elevenlabs.io/v1"


def get_api_key() -> tuple[str, str]:
    for env_name in ("VOICE", "ELEVENLABS_API_KEY"):
        val = (os.getenv(env_name) or "").strip()
        if val:
            return val, env_name
    return "", ""


def audio_duration(path: Path) -> float:
    try:
        out = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            text=True,
        ).strip()
        return float(out)
    except Exception:
        return 0.0


def send_telegram_audio(path: Path, caption: str) -> None:
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not (token and chat):
        print("  (không có Telegram secret, bỏ qua gửi)")
        return
    with open(path, "rb") as f:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendAudio",
            timeout=120,
            data={"chat_id": chat, "caption": caption, "title": caption},
            files={"audio": (path.name, f, "audio/mpeg")},
        )
    print(f"  Telegram sendAudio: HTTP {r.status_code}")
    if r.status_code != 200:
        print("  Telegram response:", r.text[:300])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice-id", default=DEFAULT_VOICE_ID)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--text", default="")
    ap.add_argument("--stability", type=float, default=0.45)
    ap.add_argument("--similarity", type=float, default=0.75)
    ap.add_argument("--style", type=float, default=0.15)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--no-send", action="store_true")
    args = ap.parse_args()

    api_key, key_source = get_api_key()
    if not api_key:
        print("ERROR: Không tìm thấy API key trong secret VOICE hoặc ELEVENLABS_API_KEY.")
        return 1

    print(f"API key source: {key_source} (length={len(api_key)})")
    headers = {"xi-api-key": api_key}

    # 1. Kiểm tra thông tin gói & hạn mức ký tự
    sub_r = requests.get(f"{API_BASE}/user/subscription", headers=headers, timeout=30)
    print(f"[1/3] GET /v1/user/subscription -> HTTP {sub_r.status_code}")
    if sub_r.status_code == 200:
        sub = sub_r.json()
        used = sub.get("character_count", 0)
        limit = sub.get("character_limit", 0)
        tier = sub.get("tier", "unknown")
        status = sub.get("status", "unknown")
        print(f"      tier={tier} | status={status} | used={used}/{limit} (remaining={max(0, limit - used)})")
    else:
        print("      body:", sub_r.text[:400])

    # 2. Kiểm tra thông tin giọng
    voice_id = args.voice_id.strip() or DEFAULT_VOICE_ID
    voice_name = voice_id
    v_r = requests.get(f"{API_BASE}/voices/{voice_id}", headers=headers, timeout=30)
    print(f"[2/3] GET /v1/voices/{voice_id} -> HTTP {v_r.status_code}")
    if v_r.status_code == 200:
        vdata = v_r.json()
        voice_name = vdata.get("name", voice_id)
        cat = vdata.get("category", "unknown")
        labels = vdata.get("labels", {})
        print(f"      name={voice_name} | category={cat} | labels={json.dumps(labels, ensure_ascii=False)}")
    else:
        print("      body:", v_r.text[:400])

    # 3. Gọi TTS đọc thử
    text = args.text.strip() or DEFAULT_TEXT
    model_id = args.model.strip() or DEFAULT_MODEL
    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": args.stability,
            "similarity_boost": args.similarity,
            "style": args.style,
            "use_speaker_boost": True,
            "speed": args.speed,
        },
    }
    print(f"[3/3] POST /v1/text-to-speech/{voice_id} (model={model_id}, chars={len(text)})")
    tts_r = requests.post(
        f"{API_BASE}/text-to-speech/{voice_id}",
        headers={**headers, "Accept": "audio/mpeg", "Content-Type": "application/json"},
        json=payload,
        timeout=120,
    )
    print(f"      HTTP {tts_r.status_code} | content-type={tts_r.headers.get('content-type')} | bytes={len(tts_r.content)}")
    if tts_r.status_code != 200:
        print("      ERROR body:", tts_r.text[:800])
        return 2

    out_dir = Path("samples")
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / f"elevenlabs-{voice_id}.mp3"
    out_path.write_bytes(tts_r.content)

    dur = audio_duration(out_path)
    words = len(text.split())
    wpm = (words / dur * 60) if dur > 0 else 0
    stats_line = f"{dur:.1f}s · ~{wpm:.0f} từ/phút · {len(text)} ký tự"
    print(f"      OK -> {out_path} ({stats_line})")

    if not args.no_send:
        caption = f"ElevenLabs · {voice_name} ({model_id}) · {stats_line}"
        send_telegram_audio(out_path, caption)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
