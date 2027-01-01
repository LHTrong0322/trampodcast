"""Đổi caption Facebook của bài đã hẹn (Trọng 01/01/2027: caption = 1 title ngắn 2 đến 6 từ).
python fb_caption.py <file {mã bài: title}> [1 mã | LIST]   LIST = chỉ đọc, không đổi gì.
Sửa Reel đã hẹn trong Business Suite làm Reel đổi mã, fb_id trong state có thể cũ, nên tìm bài theo giờ hẹn + câu đầu."""
import json, os, sys, time
import requests

API = "https://graph.facebook.com/v25.0/"
TOK, PAGE = os.environ["FB_PAGE_TOKEN"].strip(), os.environ["FB_PAGE_ID"].strip()


def dang_hen():
    ra, url = [], API + PAGE + "/scheduled_posts"
    p = {"fields": "id,message,scheduled_publish_time,attachments{target}", "limit": 50, "access_token": TOK}
    while url:
        r = requests.get(url, params=p, timeout=60)
        if not r.ok:
            sys.exit("Không đọc được danh sách: " + r.text[:300])
        j = r.json(); ra += j.get("data", [])
        url, p = (j.get("paging") or {}).get("next"), None
    return ra


def video_id(x):
    return (((x.get("attachments") or {}).get("data") or [{}])[0].get("target") or {}).get("id")


def tim(ds, fb, t):
    dau = fb["caption"][:25]
    k = [x for x in ds if x.get("scheduled_publish_time") == fb["publish_unix"]
         and ((x.get("message") or "").startswith(dau) or x.get("message") == t)]
    return k[0] if len(k) == 1 else None


ds = json.load(open(sys.argv[1], encoding="utf-8"))
mot = sys.argv[2] if len(sys.argv) > 2 else ""
if mot and mot != "LIST":
    ds = {mot: ds[mot]}
plan = {m: json.load(open(f"scripts/posts/{m}.json", encoding="utf-8"))["facebook"] for m in ds}
truoc, lien = dang_hen(), 0
print("Đang hẹn trên Trang:", len(truoc))
for m, t in ds.items() if mot != "LIST" else []:
    x = tim(truoc, plan[m], t)
    if not x:
        print("KHÔNG THẤY", m); continue
    print("CŨ", m, json.dumps(x, ensure_ascii=False))
    if x.get("message") == t:
        continue
    if plan[m].get("item") == "long":   # video dài có ô tiêu đề riêng
        r = requests.post(API + video_id(x), data={"access_token": TOK, "description": t, "name": t}, timeout=60)
    else:
        r = requests.post(API + x["id"], data={"access_token": TOK, "message": t}, timeout=60)
    lien = 0 if r.ok else lien + 1
    print("GỬI", m, r.status_code, "" if r.ok else r.text[:300])
    if lien == 3:
        print("DỪNG: 3 bài lỗi liên tiếp"); break
    time.sleep(1)
if mot != "LIST":
    time.sleep(5)
sau, dung = dang_hen(), 0   # đọc lại từ Facebook
for m, t in ds.items():
    x = tim(sau, plan[m], t)
    dat = bool(x) and x["message"] == t
    dung += dat
    them = ""
    if x and plan[m].get("item") == "long":
        them = requests.get(API + video_id(x), params={"fields": "title,description", "access_token": TOK}, timeout=30).text[:300]
    if mot == "LIST":   # mã trong state có khớp mã thật, và mã thật có đọc được không
        st = json.load(open(f"scripts/posts/{m}.state.json", encoding="utf-8")).get("fb_id")
        v = video_id(x) if x else None
        r = requests.get(API + str(v), params={"fields": "id", "access_token": TOK}, timeout=30) if v else None
        print("MÃ", m, v, r.status_code if r is not None else "-", "KHỚP" if v == st else "LỆCH")
    print("ĐÚNG" if dat else "CHƯA", m, "|", x["message"][:60] if x else "không thấy bài", "|", video_id(x) if x else "", them)
print(f"KẾT QUẢ: {dung}/{len(ds)} đúng, Trang đang hẹn {len(sau)} bài")
sys.exit(mot != "LIST" and dung != len(ds))
