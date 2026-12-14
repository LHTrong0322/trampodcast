"""Gửi 1 video xem thử về Telegram (dùng cho workflow thử phong cách). Không in token ra log."""
import os
import subprocess
import sys
from pathlib import Path

import requests


def main() -> int:
    mp4, cap = Path(sys.argv[1]), sys.argv[2]
    tok = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not tok or not chat:
        print("Thiếu TELEGRAM_BOT_TOKEN hoặc TELEGRAM_CHAT_ID, bỏ qua.")
        return 0
    run = f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{os.environ.get('GITHUB_REPOSITORY', '')}/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}"
    cap = f"{cap}\nBản gốc nét: {run}"
    send = mp4
    if mp4.stat().st_size > 46_000_000:
        send = mp4.with_name(mp4.stem + "-tg.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-c:v", "libx264", "-crf", "27", "-preset", "veryfast",
                        "-c:a", "aac", "-b:a", "128k", str(send)], check=True)
    api = f"https://api.telegram.org/bot{tok}"
    with send.open("rb") as f:
        r = requests.post(f"{api}/sendVideo", timeout=600, data={"chat_id": chat, "caption": cap[:1000], "supports_streaming": "true"},
                          files={"video": (send.name, f, "video/mp4")})
    print("Telegram:", r.status_code)
    if not r.ok:
        requests.post(f"{api}/sendMessage", data={"chat_id": chat, "text": cap[:4000]}, timeout=30)
    return 0


if __name__ == "__main__":
    sys.exit(main())
