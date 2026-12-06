"""Lệnh dùng hằng ngày. Chạy qua file ./se ở thư mục script_extractor."""
import argparse
import sys

from .config import ensure_dirs, load_settings


def main(argv=None):
    ap = argparse.ArgumentParser(prog="se", description="Script Extractor: lấy lời thoại từ video/audio")
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name, helptext in (("get", "Lấy transcript từ 1 hoặc nhiều link/file (hoặc file .txt chứa danh sách link)"),
                           ("file", "Lấy transcript từ file mp4/mov/mp3/wav/m4a trên máy")):
        p = sub.add_parser(name, help=helptext)
        p.add_argument("items", nargs="+")
        p.add_argument("--force", action="store_true", help="Làm lại dù đã có trong cache")
        p.add_argument("--engine", choices=["mlx", "faster"])
        p.add_argument("--lang", help="Ép ngôn ngữ, ví dụ vi hoặc en (mặc định tự nhận)")
        p.add_argument("--whisper", action="store_true", help="Bỏ qua phụ đề gốc, luôn chạy Whisper")
        p.add_argument("--workers", type=int, help="Số video tải song song")

    p = sub.add_parser("resume", help="Chạy tiếp batch bị ngắt (không ghi id = batch gần nhất)")
    p.add_argument("batch_id", nargs="?")

    p = sub.add_parser("report", help="In lại báo cáo của một batch")
    p.add_argument("batch_id")

    p = sub.add_parser("list", help="Xem thư viện transcript")
    p.add_argument("--status")
    p.add_argument("--platform")
    p.add_argument("-n", type=int, default=30)

    p = sub.add_parser("show", help="In bản sạch của một video (key dạng youtube:abc hoặc link)")
    p.add_argument("key")
    p.add_argument("--raw", action="store_true")

    p = sub.add_parser("analyze", help="Phân tích nội dung 1 hoặc nhiều video đã có transcript")
    p.add_argument("keys", nargs="+", help="key, link, hoặc 'batch:<id>' để lấy cả batch")
    p.add_argument("--run", action="store_true", help="Gọi claude -p (gói Pro) để viết phân tích luôn")
    p.add_argument("--name", help="Tên file kết quả khi phân tích nhiều video")

    p = sub.add_parser("proofread", help="Soát chữ nghe nhầm bằng Claude, ra proofread.md (không đụng raw/clean)")
    p.add_argument("key", help="key (youtube:abc), link, hoặc 'batch:<id>' để soạn cho cả batch")
    p.add_argument("--apply", metavar="FILE", help="File JSON danh sách sửa do Claude trả về (dùng '-' để đọc từ bàn phím)")
    p.add_argument("--run", action="store_true", help="Tự gọi claude -p (tốn hạn mức gói Pro)")

    p = sub.add_parser("overlap", help="Đo độ trùng chữ giữa kịch bản nháp và video gốc (chặn chép nguyên văn)")
    p.add_argument("draft", help="File kịch bản nháp .md")
    p.add_argument("sources", nargs="+", help="key/link video gốc, hoặc 'batch:<id>'")

    p = sub.add_parser("bench", help="So sánh tốc độ MLX Whisper và faster-whisper trên máy này")
    p.add_argument("sample", help="File audio/video mẫu")
    p.add_argument("ref", nargs="?", help="File .txt chứa lời đúng để đo sai số")

    a = ap.parse_args(argv)
    ensure_dirs()
    from .db import Library
    lib = Library()

    if a.cmd in ("get", "file"):
        from . import batch
        cfg = load_settings({"engine": a.engine, "language": a.lang, "fetch_workers": a.workers})
        if a.whisper:
            cfg["prefer_native_subtitles"] = False
        items = batch.read_inputs(a.items)
        if not items:
            print("Không có link/file nào.")
            return 1
        rows = batch.run(lib, cfg, items, source=" ".join(a.items)[:300], force=a.force)
        return 0 if all(r["status"] != "failed" for r in rows) else 2

    if a.cmd == "resume":
        from . import batch
        b = lib.batch(a.batch_id) if a.batch_id else lib.last_unfinished_batch()
        if not b:
            print("Không có batch nào đang dở.")
            return 0
        batch.run(lib, load_settings(), resume_id=b["id"])
        return 0

    if a.cmd == "report":
        from . import batch
        batch.report(lib, a.batch_id)
        return 0

    if a.cmd == "list":
        for r in lib.stats():
            print(f"{r['platform']:<10} {r['status']:<8} {r['n']}")
        print()
        for r in lib.list(a.status, a.platform, a.n):
            print(f"{r['status']:<7} {r['key']:<32} {r['method'] or '':<16} {(r['language'] or ''):<4} {(r['title'] or '')[:60]}")
        return 0

    if a.cmd == "show":
        rec = _resolve(lib, a.key)
        if not rec or not rec.get("out_dir"):
            print("Chưa có transcript cho", a.key)
            return 1
        from pathlib import Path
        print(Path(rec["out_dir"], "raw.txt" if a.raw else "clean.md").read_text(encoding="utf-8"))
        return 0

    if a.cmd == "analyze":
        from . import analysis
        recs = []
        for k in a.keys:
            if k.startswith("batch:"):
                for row in lib.batch_items(k[6:]):
                    rec = lib.get(row["key"]) if row["key"] else None
                    if rec and rec["status"] == "done":
                        recs.append(rec)
                continue
            rec = _resolve(lib, k)
            if not rec or rec["status"] != "done":
                print("Bỏ qua (chưa có transcript):", k)
                continue
            recs.append(rec)
        if not recs:
            return 1
        out = analysis.analyze_one(recs[0], a.run) if len(recs) == 1 else analysis.analyze_many(recs, a.run, a.name)
        for k, v in out.items():
            print(f"{k}: {v}")
        return 0

    if a.cmd == "proofread":
        from . import proofread
        if a.key.startswith("batch:"):
            recs = [lib.get(r["key"]) for r in lib.batch_items(a.key[6:]) if r["key"]]
        else:
            recs = [_resolve(lib, a.key)]
        recs = [r for r in recs if r and r["status"] == "done" and r.get("out_dir")]
        if not recs:
            print("Chưa có transcript cho", a.key)
            return 1
        if a.apply and len(recs) > 1:
            print("--apply chỉ dùng cho 1 video mỗi lần")
            return 1
        for rec in recs:
            prompt = proofread.build_prompt(rec["out_dir"])
            if a.apply:
                text = sys.stdin.read() if a.apply == "-" else open(a.apply, encoding="utf-8").read()
                src = "Claude trong chat"
            elif a.run:
                print(f"{rec['key']}: đang nhờ claude -p soát...")
                text, src = proofread.run_claude(prompt), "claude -p"
            else:
                print(f"{rec['key']}: prompt soát chính tả ở {prompt}")
                continue
            out, applied, rejected = proofread.write(rec["out_dir"], proofread.parse_fixes(text), src)
            print(f"{rec['key']}: sửa {len(applied)} chỗ, từ chối {len(rejected)} chỗ -> {out}")
            for f in applied:
                print(f"   [{f['so']}] {f['goc']}  =>  {f['sua']}   ({f['ly_do']})")
            for f in rejected:
                print(f"   TỪ CHỐI: {f['goc']} => {f['sua']} ({f['vi_sao']})")
        return 0

    if a.cmd == "overlap":
        from . import overlap
        dirs = []
        for k in a.sources:
            recs = [lib.get(r["key"]) for r in lib.batch_items(k[6:]) if r["key"]] if k.startswith("batch:") else [_resolve(lib, k)]
            dirs += [r["out_dir"] for r in recs if r and r.get("out_dir") and r["status"] == "done"]
        if not dirs:
            print("Chưa có transcript gốc cho", a.sources)
            return 1
        r = overlap.check(dirs, a.draft)
        verdict = "ĐẠT" if r["ok"] else "TRÙNG QUÁ NHIỀU, phải viết lại các đoạn dưới"
        print(f"Trùng nguyên văn: {r['ratio']:.1%} ({r['copied_words']}/{r['words']} chữ lời đọc), ngưỡng {overlap.LIMIT:.0%}: {verdict}")
        for p_ in r["passages"][:15]:
            print("   chép:", p_)
        return 0 if r["ok"] else 4

    if a.cmd == "bench":
        from .bench import main as bench_main
        return bench_main(a.sample, a.ref)


def _resolve(lib, k):
    rec = lib.get(k)
    if rec:
        return rec
    key = lib.key_for_input(k)
    if key:
        return lib.get(key)
    from .platforms import detect_platform, make_key, quick_id
    vid = quick_id(k)
    return lib.get(make_key(detect_platform(k), vid)) if vid else None


if __name__ == "__main__":
    sys.exit(main())
