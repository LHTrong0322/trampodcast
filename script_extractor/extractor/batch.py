"""Batch: hàng đợi, chạy song song có giới hạn, chạy tiếp sau khi bị ngắt, báo cáo tổng hợp."""
import fcntl
import json
import os
import signal
import threading
import time
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime

from .config import CACHE_DIR, LOG_DIR
from .pipeline import process

_PRINT = threading.Lock()
_HELD = []


def read_inputs(paths_or_items):
    """Nhận link/file trực tiếp hoặc file .txt chứa mỗi dòng một link. Bỏ dòng trống, dòng #, link trùng."""
    out = []
    for x in paths_or_items:
        x = x.strip()
        if x.endswith(".txt") and not x.startswith("http"):
            from pathlib import Path
            p = Path(x).expanduser()
            if p.exists():
                out += [l.strip() for l in p.read_text(encoding="utf-8").splitlines()]
                continue
        out.append(x)
    seen, items = set(), []
    for x in out:
        if x and not x.startswith("#") and x not in seen:
            seen.add(x)
            items.append(x)
    return items


def _bar(done, total, width=24):
    fill = int(width * done / total) if total else width
    return "[" + "#" * fill + "." * (width - fill) + f"] {done}/{total}"


# Tuỳ chọn của batch được lưu lại để lệnh resume chạy tiếp đúng như lần đầu.
BATCH_OPTIONS = ("engine", "language", "prefer_native_subtitles", "fetch_workers")


def _single_run_lock():
    """Chỉ cho 1 batch chạy mỗi lúc: 2 batch cùng chạy sẽ giẫm lên file tạm của nhau và tranh RAM/GPU."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    fh = open(CACHE_DIR / "run.lock", "w")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("Đang có một batch khác chạy. Đợi nó xong (hoặc dừng nó bằng Ctrl+C) rồi chạy lại.")
        raise SystemExit(3)
    return fh


def run(lib, cfg, items=None, source="cli", resume_id=None, force=False):
    _HELD.append(_single_run_lock())  # giữ khoá tới khi tiến trình kết thúc
    if resume_id:
        batch_id = resume_id
        saved = json.loads((lib.batch(batch_id) or {}).get("options") or "{}")
        force = saved.pop("force", force)
        cfg.update(saved)
        lib.reset_unfinished(batch_id)
        rows = lib.batch_items(batch_id)
        todo = [r for r in rows if r["status"] not in ("done", "cached")]
        total = len(rows)
        finished = total - len(todo)
        print(f"Chạy tiếp batch {batch_id}: còn {len(todo)}/{total} video")
    else:
        batch_id = datetime.now().strftime("%Y%m%d-%H%M%S")
        opts = {k: cfg.get(k) for k in BATCH_OPTIONS}
        opts["force"] = force
        lib.create_batch(batch_id, source, items, opts)
        rows = lib.batch_items(batch_id)
        todo, total, finished = rows, len(rows), 0
        print(f"Batch {batch_id}: {total} video, {cfg['fetch_workers']} luồng tải song song, Whisper 1 video mỗi lúc")

    log_file = LOG_DIR / f"batch-{batch_id}.log"
    counter = {"n": finished}

    def log(msg):
        with _PRINT:
            print(msg, flush=True)
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(msg + "\n")

    def work(row):
        lib.set_item(batch_id, row["position"], status="running")
        try:
            r = process(row["input"], cfg, lib, force=force, log=log)
        except Exception as e:  # không để 1 video làm sập cả batch
            r = {"key": None, "status": "failed", "error": f"Lỗi ngoài dự kiến: {e}", "seconds": 0}
        lib.set_item(batch_id, row["position"], status=r["status"], key=r.get("key"), error=r.get("error"),
                     seconds=r.get("seconds"), method=r.get("method"))
        with _PRINT:
            counter["n"] += 1
        mark = {"done": "OK ", "cached": "CÓ SẴN", "failed": "LỖI"}.get(r["status"], r["status"])
        detail = r.get("method") or r.get("error") or ""
        log(f"{_bar(counter['n'], total)}  {mark} {r.get('key') or row['input']}  {detail}  ({r.get('seconds', 0)}s)")
        return r

    def _stop(signum, frame):
        raise KeyboardInterrupt

    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):  # Ctrl+C, đóng Terminal, tắt máy
        signal.signal(sig, _stop)

    t0 = time.time()
    pool = ThreadPoolExecutor(max_workers=max(1, int(cfg["fetch_workers"])))
    try:
        pending = {pool.submit(work, r) for r in todo}
        while pending:  # chờ theo nhịp 1 giây để Ctrl+C luôn được nhận ngay
            finished_now, pending = wait(pending, timeout=1, return_when=FIRST_COMPLETED)
            for f in finished_now:
                f.result()
    except KeyboardInterrupt:
        # Dừng hẳn: luồng đang chạy Whisper không tự dừng, nên thoát cả tiến trình.
        lib.reset_unfinished(batch_id)
        log(f"\nĐã dừng. Video xong giữ nguyên, còn lại chạy tiếp bằng:  ./se resume {batch_id}")
        os._exit(130)
    pool.shutdown(wait=True)
    lib.finish_batch(batch_id)
    return report(lib, batch_id, time.time() - t0)


def report(lib, batch_id, elapsed=None):
    rows = lib.batch_items(batch_id)
    st = Counter(r["status"] for r in rows)
    methods = Counter(r["method"] for r in rows if r["status"] in ("done", "cached") and r["method"])
    fails = [r for r in rows if r["status"] == "failed"]
    lines = [
        f"# Báo cáo batch {batch_id}",
        "",
        f"- Tổng: {len(rows)} | Xong mới: {st.get('done', 0)} | Có sẵn trong cache: {st.get('cached', 0)} | Lỗi: {st.get('failed', 0)}",
    ]
    if elapsed is not None:
        lines.append(f"- Thời gian chạy: {elapsed / 60:.1f} phút")
    if methods:
        lines.append("- Cách lấy: " + ", ".join(f"{k} {v}" for k, v in methods.most_common()))
    lines += ["", "| # | Link/file | Kết quả | Cách lấy | Giây | Thư mục / lỗi |", "|---|---|---|---|---|---|"]
    for r in rows:
        rec = lib.get(r["key"]) if r["key"] else None
        where = (rec or {}).get("out_dir") or ""
        if r["status"] == "failed":
            where = r["error"] or ""
        lines.append(f"| {r['position'] + 1} | {r['input']} | {r['status']} | {r['method'] or ''} | {r['seconds'] or ''} | {where} |")
    if fails:
        lines += ["", "## Video lỗi: cách xử lý",
                  "- Lỗi mạng/429: chạy lại `./se resume " + batch_id + "`.",
                  "- Đòi đăng nhập: bật `cookies_from_browser` trong config/settings.json hoặc tải file về rồi `./se file <đường dẫn>`.",
                  "- Riêng tư/đã xoá/DRM: không lấy được, hệ thống không vượt qua."]
    text = "\n".join(lines) + "\n"
    (LOG_DIR / f"batch-{batch_id}-report.md").write_text(text, encoding="utf-8")
    (LOG_DIR / f"batch-{batch_id}-report.json").write_text(
        json.dumps({"batch": batch_id, "counts": dict(st), "items": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n" + text)
    print(f"Báo cáo: logs/batch-{batch_id}-report.md")
    return rows
