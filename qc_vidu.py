"""Đọc mục "Ví dụ từ Trọng" trong qc/qc_*.md để đưa vào lời chấm của bot (Trọng duyệt 07/12/2026).

Trọng chê một khung hay một đoạn mà bot đã cho đạt thì thêm 1 dòng vào mục đó: bot lần sau tự biết.
"""
from __future__ import annotations

from pathlib import Path

QC = Path(__file__).resolve().parent / "qc"


def examples(name: str) -> str:
    """Các dòng trong mục "## Ví dụ từ Trọng" của qc/<name>.md, rỗng nếu chưa có."""
    f = QC / f"{name}.md"
    if not f.exists():
        return ""
    out, on = [], False
    for ln in f.read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            on = ln.strip().lower() == "## ví dụ từ trọng"
            continue
        if on and ln.strip().startswith("- "):
            out.append(ln.strip())
    return "\n".join(out)


def block(name: str, what: str) -> str:
    ex = examples(name)
    if not ex:
        return ""
    return (f"\n\nVÍ DỤ TRỌNG ĐÃ CHÊ (bot từng cho đạt nhưng Trọng không duyệt). {what} giống các lỗi này thì KHÔNG cho đạt:\n"
            + ex + "\nVẫn giữ đúng định dạng đầu ra đã yêu cầu ở trên.")
