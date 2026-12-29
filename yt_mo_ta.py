"""Đọc / thay riêng MÔ TẢ video YouTube, giữ nguyên tiêu đề và thẻ đang có thật trên kênh.
(Khác `update_seo` của social_schedule.py: lệnh đó ghi đè cả tiêu đề và thẻ theo file plan.)
  python yt_mo_ta.py list                 -> yt-mo-ta.json: mọi video của kênh, kể cả bài hẹn giờ
  python yt_mo_ta.py apply <file.json>    -> file dạng {id: mô tả mới}; sửa xong đọc lại từ kênh để kiểm
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

API = "https://www.googleapis.com/youtube/v3/"
KEEP = ("title", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage")


def token():
    r = requests.post("https://oauth2.googleapis.com/token", timeout=60, data={
        "client_id": os.environ["YT_CLIENT_ID"].strip(), "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
        "refresh_token": os.environ["YT_REFRESH_TOKEN"].strip(), "grant_type": "refresh_token"})
    r.raise_for_status()
    return r.json()["access_token"]


def get(H, path, **params):
    r = requests.get(API + path, params=params, headers=H, timeout=60)
    if not r.ok:
        raise RuntimeError(f"{path}: {r.status_code} {r.text[:300]}")
    return r.json()


def read(H, ids, part="snippet,status,contentDetails,fileDetails"):
    chunks = [ids[i:i + 50] for i in range(0, len(ids), 50)]
    with ThreadPoolExecutor(4) as ex:
        return [v for d in ex.map(lambda c: get(H, "videos", part=part, id=",".join(c)), chunks) for v in d["items"]]


def all_ids(H):
    up = get(H, "channels", part="contentDetails", mine="true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    while True:
        d = get(H, "playlistItems", part="contentDetails", playlistId=up, maxResults=50, **({"pageToken": page} if page else {}))
        ids += [i["contentDetails"]["videoId"] for i in d["items"]]
        page = d.get("nextPageToken")
        if not page:
            break
    # 29/12: YouTube trả trang bị lặp và sót bài, nên gộp thêm id trong file lịch rồi bỏ trùng
    ids += [json.loads(p.read_text(encoding="utf-8")).get("yt_id") for p in Path("scripts/posts").glob("*.state.json")]
    return list(dict.fromkeys(i for i in ids if i))


def main():
    H = {"Authorization": f"Bearer {token()}"}
    if sys.argv[1] == "list":
        rows = []
        for v in read(H, all_ids(H)):
            s, st = v["snippet"], v["status"]
            vs = (v.get("fileDetails", {}).get("videoStreams") or [{}])[0]
            rows.append({"id": v["id"], "title": s["title"], "description": s.get("description", ""), "tags": s.get("tags", []),
                         "privacy": st["privacyStatus"], "publish_at": st.get("publishAt"), "published": s["publishedAt"],
                         "duration": v["contentDetails"].get("duration"), "w": vs.get("widthPixels"), "h": vs.get("heightPixels")})
        Path("yt-mo-ta.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print("SỐ VIDEO:", len(rows))
        return 0
    new = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    live = {v["id"]: v["snippet"] for v in read(H, list(new), "snippet")}
    for i, sn in live.items():   # ghi lần lượt, không ghi song song vào cùng một kênh
        if sn.get("description", "") == new[i]:
            continue
        body = {k: sn[k] for k in KEEP if k in sn} | {"description": new[i]}
        r = requests.put(API + "videos?part=snippet", headers=H, json={"id": i, "snippet": body}, timeout=60)
        if not r.ok:
            print("LỖI", i, r.status_code, r.text[:200])
            if "quota" in r.text.lower():
                break
    after = {v["id"]: v["snippet"] for v in read(H, list(new), "snippet")}
    bad = [i for i in new if i not in live or i not in after or after[i].get("description") != new[i]
           or after[i]["title"] != live[i]["title"] or after[i].get("tags", []) != live[i].get("tags", [])]
    print(f"KẾT QUẢ: đúng {len(new) - len(bad)}/{len(new)}", "| chưa đúng: " + " ".join(bad) if bad else "")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
