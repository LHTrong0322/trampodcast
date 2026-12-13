"""Sổ bài học của bot đạo diễn hình (Trọng duyệt 13/12/2026: "Thêm luôn").

Mỗi lượt dựng có bot chấm khung, máy ghi vào qc/bai_hoc_hinh.json các lỗi bot chấm khung và bot khán giả
hay trừ điểm nhất ở VÒNG 0 (lúc bot đạo diễn vừa dựng xong, chưa sửa: đúng thứ đạo diễn hay làm sai).
Lần dựng sau, bot đạo diễn đọc các lỗi lặp lại nhiều nhất của vài lượt gần đây (note()) trước khi chọn hình.
Không gọi thêm mô hình nào, không tốn thêm credit. Lưu về nhánh main ở bước save_kit.sh (python bai_hoc.py --sync <thư mục main>).

Trọng muốn bỏ 1 bài học sai: xoá dòng đó trong qc/bai_hoc_hinh.json, hoặc ghi vào "bo_qua" (khớp theo chữ, không phân biệt hoa thường).
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path

FILE = Path(__file__).resolve().parent / "qc" / "bai_hoc_hinh.json"
KEEP_RUNS = 12      # giữ bài học của 12 lượt gần nhất
NOTE_RUNS = 6       # đạo diễn đọc lỗi của 6 lượt gần nhất
NOTE_TOP = 10       # tối đa 10 dòng, đỡ dài lời dặn
TOP_PER_RUN = 8

# lời máy tự ghi (không phải lời chấm của mô hình), gom về 1 câu chung, bỏ tên ảnh cụ thể
_MACHINE = [
    (re.compile(r"^ảnh .* lặp quá 3 lần", re.I), "Dùng 1 ảnh/phông quá 3 lần trong video"),
    (re.compile(r"^khán giả muốn lướt qua", re.I), None),   # đã lấy riêng ở phần khán giả
]


def _norm(msg: str) -> str:
    """Bỏ số câu, số thứ tự cú hình, khoảng trắng thừa: để cùng 1 lỗi ở các câu khác nhau đếm chung."""
    s = re.sub(r"\b(câu|cú|khung|shot|line)\s*\d+\b[:,]?", "", msg, flags=re.I)
    s = re.sub(r"\s+", " ", s).strip(" .;:,")
    for pat, rep in _MACHINE:
        if pat.search(s):
            return rep or ""
    return s[:110]


def _data() -> dict:
    try:
        d = json.loads(FILE.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _top(msgs: list[str], k: int) -> list[list]:
    c = Counter(m for m in (_norm(x) for x in msgs) if len(m) >= 8)
    return [[m, n] for m, n in c.most_common(k)]


def record(story: dict, video: str = "", path: Path | None = None) -> dict | None:
    """Ghi bài học của 1 lượt (đọc story["review"]["history"][0]). Không có vòng 0 thì không ghi."""
    path = path or FILE
    hist = ((story.get("review") or {}).get("history") or [])
    if not hist or hist[0].get("round") != 0:
        return None
    h0 = hist[0]
    frames = [p for x in h0.get("low") or [] for p in str(x.get("issue") or "").split(";") if p.strip()]
    aud = [str(f) for f in h0.get("aud") or [] if str(f).strip()]
    ar = story.get("audience_review") or {}
    entry = {
        "id": os.getenv("GITHUB_RUN_ID") or str(int(time.time())),
        "ngay": time.strftime("%d/%m/%Y", time.gmtime(time.time() + 7 * 3600)),
        "video": (video or story.get("title") or "")[:80],
        "tb_vong0": h0.get("avg"),
        "khung_duoi_chuan_vong0": len(h0.get("low") or []),
        "hook_3s": ar.get("hook_3s"),
        "giu_15s": ar.get("giu_15s"),
        "loi_khung": _top(frames, TOP_PER_RUN),
        "khan_gia_che": _top(aud, 5),
    }
    d = _data() if path == FILE else (json.loads(path.read_text(encoding="utf-8")) if path.exists() else {})
    runs = [r for r in d.get("runs") or [] if r.get("id") != entry["id"]] + [entry]
    d["runs"] = runs[-KEEP_RUNS:]
    d.setdefault("bo_qua", [])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return entry


def note(path: Path | None = None) -> str:
    """Lời dặn cho bot đạo diễn: lỗi lặp lại nhiều nhất ở các lượt gần đây. Rỗng nếu chưa có sổ."""
    d = _data() if path is None else (json.loads(path.read_text(encoding="utf-8")) if path.exists() else {})
    skip = [str(s).lower() for s in d.get("bo_qua") or [] if str(s).strip()]
    runs = (d.get("runs") or [])[-NOTE_RUNS:]
    c: Counter = Counter()
    seen_in: Counter = Counter()
    for r in runs:
        for key in ("loi_khung", "khan_gia_che"):
            for m, n in r.get(key) or []:
                if any(s in m.lower() for s in skip):
                    continue
                c[m] += int(n)
                seen_in[m] += 1
    # ưu tiên lỗi lặp lại ở nhiều lượt, rồi tới số lần bị trừ
    top = sorted(c, key=lambda m: (seen_in[m], c[m]), reverse=True)[:NOTE_TOP]
    if not top:
        return ""
    return ("\n\nBÀI HỌC TỪ CÁC VIDEO TRƯỚC (bot chấm khung và khán giả đã trừ điểm đạo diễn vì các lỗi này, TRÁNH NGAY TỪ ĐẦU):\n"
            + "\n".join(f"- {m}" + (f" (lặp ở {seen_in[m]} lượt)" if seen_in[m] > 1 else "") for m in top))


def sync(dst_root: Path) -> bool:
    """Gộp lượt mới của bản đang chạy vào sổ ở thư mục main mới nhất (không ghi đè lượt người khác vừa thêm)."""
    mine = _data().get("runs") or []
    dst = dst_root / "qc" / FILE.name
    try:
        d = json.loads(dst.read_text(encoding="utf-8")) if dst.exists() else {}
    except Exception:
        d = {}
    have = {r.get("id") for r in d.get("runs") or []}
    new = [r for r in mine if r.get("id") not in have]
    if not new:
        return False
    d["runs"] = ((d.get("runs") or []) + new)[-KEEP_RUNS:]
    d.setdefault("bo_qua", _data().get("bo_qua") or [])
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return True


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--sync":
        print("Sổ bài học:", "đã gộp lượt mới" if sync(Path(sys.argv[2])) else "không có gì mới")
    else:
        print(note() or "(sổ bài học còn trống)")
