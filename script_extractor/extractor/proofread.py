"""Soát chính tả transcript bằng Claude, ra file riêng proofread.md.

Nguyên tắc: Claude KHÔNG viết lại transcript. Claude chỉ trả danh sách sửa
[{"goc": "...", "sua": "...", "ly_do": "..."}]; code áp đúng từng chỗ đó lên bản sạch.
Chỗ nào không khớp chữ trong bản sạch thì bị từ chối. raw.txt và clean.md giữ nguyên.
"""
import json
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

PROMPT = """Bạn là người soát chính tả transcript tiếng Việt cho kênh Smart Penguin Insights (crypto, tài chính, đầu tư).
Transcript dưới đây do máy nghe (Whisper hoặc phụ đề tự động) nên có chữ bị NGHE NHẦM vì âm gần giống,
ví dụ "thị trường tranh" thay vì "thị trường chanh", "người dùng thận" thay vì "người dùng thật",
"cụ phần" thay vì "cổ phần", tên dự án/người bị phiên âm sai ("Kai" thay vì "Kyle", "Bify" thay vì "DeFi").

Nhiệm vụ: chỉ tìm chữ bị nghe nhầm. KHÔNG sửa văn phong, KHÔNG thêm bớt ý, KHÔNG sửa ngữ pháp người nói,
KHÔNG đổi số liệu trừ khi chắc chắn là nghe nhầm (khi đó ghi rõ lý do). Không chắc thì KHÔNG sửa.
Bỏ qua các đoạn [không rõ: ...] trừ khi ngữ cảnh làm rõ hoàn toàn.

Trả về DUY NHẤT một mảng JSON, không giải thích thêm:
[{{"goc": "cụm chữ y nguyên trong transcript, đủ 3 đến 8 chữ xung quanh để chỉ có 1 chỗ khớp",
  "sua": "cùng cụm đó sau khi sửa",
  "ly_do": "ngắn gọn, vì sao chắc là nghe nhầm",
  "chac": "cao" hoặc "vua"}}]
Không có lỗi thì trả [].

Tiêu đề video: {title}
Kênh: {creator}

TRANSCRIPT:
{body}
"""


def _body(clean_md):
    return clean_md.split("\n---\n", 1)[-1].strip()


def build_prompt(out_dir):
    d = Path(out_dir)
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    body = _body((d / "clean.md").read_text(encoding="utf-8"))
    prompt = PROMPT.format(title=meta.get("title") or "unknown", creator=meta.get("creator") or "unknown", body=body)
    p = d / "proofread-prompt.md"
    p.write_text(prompt, encoding="utf-8")
    return p


def parse_fixes(text):
    """Lấy mảng JSON từ câu trả lời (chấp nhận cả khi bị bọc trong ```json)."""
    m = re.search(r"\[.*\]", text, re.S)
    if not m:
        raise ValueError("Không thấy mảng JSON trong câu trả lời")
    fixes = json.loads(m.group(0))
    out = []
    for f in fixes:
        if not isinstance(f, dict) or not f.get("goc") or "sua" not in f:
            continue
        out.append({"goc": str(f["goc"]), "sua": str(f["sua"]), "ly_do": str(f.get("ly_do", "")),
                    "chac": str(f.get("chac", ""))})
    return out


def apply_fixes(body, fixes):
    """Áp từng chỗ sửa. Trả về (văn bản mới có đánh dấu, danh sách đã áp, danh sách bị từ chối)."""
    applied, rejected = [], []
    for f in fixes:
        goc, sua = f["goc"], f["sua"]
        if goc == sua:
            continue
        n = body.count(goc)
        if n != 1:
            rejected.append(dict(f, vi_sao="không thấy trong bản sạch" if n == 0 else f"khớp {n} chỗ, chưa đủ rõ"))
            continue
        idx = len(applied) + 1
        body = body.replace(goc, _mark(goc, sua, idx), 1)
        applied.append(dict(f, so=idx))
    return body, applied, rejected


def _mark(goc, sua, idx):
    """In đậm đúng phần chữ bị đổi, gắn số [n] ngay sau nó, phần ngữ cảnh giữ nguyên."""
    a, b = goc.split(" "), sua.split(" ")
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    j = 0
    while j < min(len(a), len(b)) - i and a[-1 - j] == b[-1 - j]:
        j += 1
    head, mid, tail = b[:i], b[i:len(b) - j], b[len(b) - j:]
    mid_txt = ("**" + " ".join(mid) + "**" if mid else "**(bỏ chữ)**") + f"<sup>[{idx}]</sup>"
    return " ".join(head + [mid_txt] + tail)


def write(out_dir, fixes, source="claude"):
    d = Path(out_dir)
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    body = _body((d / "clean.md").read_text(encoding="utf-8"))
    new_body, applied, rejected = apply_fixes(body, fixes)
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    lines = [
        f"# {meta.get('title') or 'Không rõ tiêu đề'} (bản đã soát chính tả)",
        "",
        f"> Bản này do AI ({source}) soát chữ nghe nhầm lúc {now}. Chữ **in đậm** kèm số [n] là chỗ AI đã sửa,",
        "> xem bảng cuối file. Lời thoại gốc chưa sửa: raw.txt. Bản sạch do máy chỉnh: clean.md.",
        f"> Đã sửa {len(applied)} chỗ, từ chối {len(rejected)} chỗ không khớp.",
        "",
        "---",
        "",
        new_body,
        "",
        "---",
        "",
        "## Các chỗ AI đã sửa",
        "",
        "| # | Máy nghe | Sửa thành | Độ chắc | Lý do |",
        "|---|---|---|---|---|",
    ]
    lines += [f"| {f['so']} | {f['goc']} | {f['sua']} | {f['chac']} | {f['ly_do']} |" for f in applied]
    if rejected:
        lines += ["", "## Đề xuất bị từ chối (không áp được)", "", "| Máy nghe | Đề xuất | Lý do từ chối |", "|---|---|---|"]
        lines += [f"| {f['goc']} | {f['sua']} | {f['vi_sao']} |" for f in rejected]
    (d / "proofread.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (d / "proofread.json").write_text(json.dumps({"at": now, "source": source, "applied": applied, "rejected": rejected},
                                                 ensure_ascii=False, indent=1), encoding="utf-8")
    meta["proofread"] = {"at": now, "source": source, "applied": len(applied), "rejected": len(rejected)}
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return d / "proofread.md", applied, rejected


def run_claude(prompt_path):
    exe = shutil.which("claude")
    if not exe:
        raise RuntimeError("Không thấy lệnh claude trên máy")
    r = subprocess.run([exe, "-p"], input=Path(prompt_path).read_text(encoding="utf-8"),
                       capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        raise RuntimeError("claude -p lỗi: " + (r.stderr or r.stdout)[-400:])
    return r.stdout
