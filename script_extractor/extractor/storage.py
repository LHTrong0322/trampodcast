"""Ghi transcript ra thư mục: mỗi video một thư mục riêng."""
import json

from . import clean
from .config import TRANSCRIPTS_DIR
from .platforms import safe_name


def out_dir(platform, video_id):
    d = TRANSCRIPTS_DIR / platform / safe_name(video_id)
    d.mkdir(parents=True, exist_ok=True)
    return d


def write(platform, video_id, meta, segs):
    """Ghi 5 file:
    meta.json        thông tin video + cách trích xuất
    raw.txt          lời thoại gốc, đúng chữ nguồn trả về
    clean.md         bản sạch (chỉ chỉnh cơ học, có ghi rõ đã chỉnh gì)
    timestamps.srt   bản có mốc thời gian để đối chiếu
    segments.json    dữ liệu chi tiết từng đoạn (độ tin cậy Whisper...)
    """
    d = out_dir(platform, video_id)
    (d / "raw.txt").write_text(clean.to_raw(segs), encoding="utf-8")
    (d / "timestamps.srt").write_text(clean.to_srt(segs), encoding="utf-8")
    (d / "segments.json").write_text(json.dumps(segs, ensure_ascii=False, indent=1), encoding="utf-8")

    header = [
        f"# {meta.get('title') or 'Không rõ tiêu đề'}",
        "",
        f"- Nguồn: {meta.get('source_url') or 'unknown'}",
        f"- Nền tảng: {platform} | ID: {video_id}",
        f"- Kênh/người đăng: {meta.get('creator') or 'unknown'}",
        f"- Độ dài: {_dur(meta.get('duration'))} | Ngôn ngữ: {meta.get('language') or 'unknown'}",
        f"- Cách lấy: {meta.get('method')} ({meta.get('model') or '-'}) | Ngày lấy: {meta.get('extracted_at')}",
        "",
        "> Bản SẠCH do máy chỉnh theo luật cố định, không dùng AI viết lại. Đã chỉnh: "
        + "; ".join(clean.CLEAN_RULES) + ".",
        "> Lời thoại gốc chưa chỉnh nằm ở raw.txt, mốc thời gian ở timestamps.srt.",
        "",
        "---",
        "",
    ]
    (d / "clean.md").write_text("\n".join(header) + clean.to_clean(segs), encoding="utf-8")
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return d


def write_meta(platform, video_id, meta):
    d = out_dir(platform, video_id)
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return d


def _dur(sec):
    if sec is None:
        return "unknown"
    sec = int(round(sec))
    return f"{sec // 60}:{sec % 60:02d}"
