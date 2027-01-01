"""Đổi caption Facebook của bài đã hẹn (Trọng 01/01/2027: caption = 1 title ngắn 2 đến 6 từ).
python fb_caption.py <file {mã bài: title}> [chỉ 1 mã]  Đọc trước, đổi, đọc lại để kiểm. Không đụng giờ đăng."""
import json, os, sys, time
import requests

API = "https://graph.facebook.com/v25.0/"
TOK = os.environ["FB_PAGE_TOKEN"].strip()
FIELDS = "description,title,published,scheduled_publish_time"


def doc(i):
    r = requests.get(API + i, params={"fields": FIELDS, "access_token": TOK}, timeout=30)
    return r.json() if r.ok else {"loi": r.text[:250]}


ds = json.load(open(sys.argv[1], encoding="utf-8"))
mot = sys.argv[2] if len(sys.argv) > 2 else ""
ok, hong, lien = 0, [], 0
for ma, t in ds.items():
    if mot and ma != mot:
        continue
    plan = json.load(open(f"scripts/posts/{ma}.json", encoding="utf-8"))
    i = json.load(open(f"scripts/posts/{ma}.state.json", encoding="utf-8"))["fb_id"]
    cu = doc(i)
    print("CŨ", ma, json.dumps(cu, ensure_ascii=False))
    data = {"access_token": TOK, "description": t}
    if plan["facebook"].get("item") == "long":
        data["name"] = t
    loi = cu.get("loi")
    if not loi and (cu.get("description") != t or ("name" in data and cu.get("title") != t)):
        r = requests.post(API + i, data=data, timeout=60)
        loi = None if r.ok else r.text[:250]
        time.sleep(1.5)
    moi = {} if loi else doc(i)
    gio = moi.get("scheduled_publish_time") == cu.get("scheduled_publish_time") or moi.get("published")
    if not loi and moi.get("description") == t and gio and ("name" not in data or moi.get("title") == t):
        ok, lien = ok + 1, 0
        print("OK", ma, json.dumps(moi, ensure_ascii=False))
    else:
        hong.append(ma); lien += 1
        print("HỎNG", ma, loi or json.dumps(moi, ensure_ascii=False))
        if lien == 3:
            print("DỪNG: 3 bài lỗi liên tiếp"); break
print(f"XONG: {ok} đúng, {len(hong)} hỏng {hong}")
sys.exit(bool(hong))
