"""Trọng 14/12: "hướng dẫn tôi truy cập file kho đồ nghề dựng video để tôi xoá những cái kém chất lượng".

Sinh các trang xem ảnh kho đồ nghề trên GitHub (thư mục assets/kit/xem/), mỗi ảnh có số thứ tự để Trọng nhắn lại số.
Trọng nhắn số ảnh kém, Claude gửi danh sách để Trọng duyệt, duyệt xong mới xoá file + bỏ khỏi kit.json (không xoá tay
trên GitHub để kit.json không trỏ vào ảnh đã mất). Ảnh lặp KHÔNG xoá, chỉ ảnh kém chất lượng.

    python kit_gallery.py        # sinh lại sau mỗi lần thêm hay xoá ảnh trong kho
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KIT = ROOT / "assets" / "kit"
OUT = KIT / "xem"
PER_PAGE = 120
COLS = 4


def items() -> list[tuple[str, str, str, str]]:
    """[(mã số, nhóm, tên, đường dẫn tương đối từ assets/kit/xem)].

    Mã GIỮ CỐ ĐỊNH theo ma-so.json cũ (Trọng 14/12 nhắn mã để xoá): ảnh xoá để lại lỗ trống, ảnh mới lấy số kế tiếp,
    nên mã Trọng đã ghi lại không bị dịch sau mỗi lần thêm hay xoá ảnh."""
    kit = json.loads((KIT / "kit.json").read_text(encoding="utf-8"))
    old_map = OUT / "ma-so.json"
    old = json.loads(old_map.read_text(encoding="utf-8")) if old_map.exists() else {}
    code_of = {v: k for k, v in old.items()}
    found = []
    for f in sorted((KIT / "props").glob("*.png")):
        found.append(("M", "Món (props)", f.stem, "props", f"../props/{f.name}"))
    for name in sorted(kit["sets"]):
        f = KIT / "sets_wide" / f"{name}.jpg"
        if not f.exists():
            f = KIT / "sets" / f"{name}.jpg"
        if f.exists():
            found.append(("P", "Phông (sets)", name, f.parent.name, f"../{f.parent.name}/{f.name}"))
    top = {"M": 0, "P": 0}
    for k in old:
        if k[1:].isdigit():
            top[k[0]] = max(top[k[0]], int(k[1:]))
    out = []
    for pre, group, name, folder, rel in found:
        code = code_of.get(f"{folder}/{name}") or (code_of.get(f"sets/{name}") if pre == "P" else None) \
            or (code_of.get(f"sets_wide/{name}") if pre == "P" else None)
        if not code:
            top[pre] += 1
            code = f"{pre}{top[pre]}"
        out.append((code, group, name, rel))
    out.sort(key=lambda x: (x[0][0] != "M", int(x[0][1:])))
    return out


def page(rows: list[tuple[str, str, str, str]], title: str, nav: str) -> str:
    lines = [f"# {title}", "", nav, "", "| " + " | ".join([" "] * COLS) + " |", "|" + "---|" * COLS]
    for k in range(0, len(rows), COLS):
        cells = [f'<img src="{p}" width="170"><br><b>{code}</b> {name}' for code, _g, name, p in rows[k:k + COLS]]
        cells += [" "] * (COLS - len(cells))
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", nav, ""]
    return "\n".join(lines)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.md"):
        old.unlink()
    all_items = items()
    pages = []
    for group, prefix in (("Món (props)", "mon"), ("Phông (sets)", "phong")):
        rows = [x for x in all_items if x[1] == group]
        for k in range(0, len(rows), PER_PAGE):
            part = rows[k:k + PER_PAGE]
            pages.append((f"{prefix}-{k // PER_PAGE + 1}.md", f"{group}: {part[0][0]} đến {part[-1][0]}", part))
    for n, (fname, title, part) in enumerate(pages):
        prev = f"[← trang trước]({pages[n - 1][0]})" if n else ""
        nxt = f"[trang sau →]({pages[n + 1][0]})" if n + 1 < len(pages) else ""
        nav = " · ".join(x for x in (prev, "[mục lục](README.md)", nxt) if x)
        (OUT / fname).write_text(page(part, title, nav), encoding="utf-8")
    idx = ["# Kho đồ nghề dựng video", "",
           "Mỗi ảnh có một mã: **M** là món (nhân vật, đạo cụ), **P** là phông nền. Thấy ảnh nào kém chất lượng (méo, sai nét, "
           "lỗi chữ, mờ, không phải vector Pudgy) thì nhắn Claude các mã đó, ví dụ `M12, M240, P7`. Claude gửi lại danh sách "
           "kèm ảnh để bạn duyệt, duyệt xong mới xoá. Ảnh chỉ bị lặp nhiều thì KHÔNG cần xoá, máy đã tự giới hạn số lần dùng. "
           "Mã giữ cố định: ảnh đã xoá để lại số trống, ảnh mới lấy số kế tiếp. "
           "Đừng xoá tay trên GitHub, vì danh sách kho (kit.json) vẫn trỏ vào ảnh đã mất và bot đạo diễn sẽ chọn nhầm.", "",
           f"Tổng: {sum(1 for x in all_items if x[0][0] == 'M')} món, {sum(1 for x in all_items if x[0][0] == 'P')} phông.", ""]
    idx += [f"- [{t}]({f})" for f, t, _ in pages]
    (OUT / "README.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
    (OUT / "ma-so.json").write_text(json.dumps({c: f"{p.split('/')[1]}/{n}" for c, _g, n, p in all_items}, ensure_ascii=False, indent=0),
                                    encoding="utf-8")
    print(f"{len(all_items)} ảnh, {len(pages)} trang -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
