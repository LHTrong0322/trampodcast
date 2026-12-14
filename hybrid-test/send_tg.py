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
        # Telegram bot chỉ nhận video dưới 50MB: video ngắn nén nhẹ, video dài (vd full 11 phút) tính bitrate theo độ dài, hạ 720p.
        send = mp4.with_name(mp4.stem + "-tg.mp4")
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                                   capture_output=True, text=True, check=True).stdout.strip() or 0)
        target = 44_000_000
        for scale in (1.0, 0.85, 0.7):
            vk = int((target * 8 / max(dur, 1)) / 1000 * scale) - 96
            if vk >= 4000:
                cmd = ["-c:v", "libx264", "-crf", "27", "-preset", "veryfast"]
            else:
                vk = max(vk, 250)
                cmd = ["-vf", "scale=-2:720", "-c:v", "libx264", "-b:v", f"{vk}k", "-maxrate", f"{int(vk * 1.3)}k",
                       "-bufsize", f"{vk * 2}k", "-preset", "medium"]
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), *cmd, "-c:a", "aac", "-b:a", "96k",
                            "-movflags", "+faststart", str(send)], check=True)
            print(f"Bản gửi Telegram: {send.stat().st_size / 1e6:.1f}MB")
            if send.stat().st_size < 49_000_000:
                break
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
