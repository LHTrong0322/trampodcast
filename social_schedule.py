"""Đặt lịch đăng theo file kế hoạch Trọng đã duyệt (scripts/posts/<tag>.json).

  python social_schedule.py post scripts/posts/20261120-1915.json   # tải lên ngay, hẹn giờ công khai
  python social_schedule.py comments                                 # đăng bình luận đã tới giờ (chạy mỗi giờ)

YouTube: dùng tính năng Lên lịch chính thức (privacyStatus=private + publishAt), đúng giờ YouTube tự công khai
và gửi thông báo như video mới. Facebook Reel: video_state=SCHEDULED + scheduled_publish_time.
Trạng thái (id video, bình luận đã đăng chưa) lưu ở scripts/posts/<tag>.state.json. Không in khoá ra log.
"""
from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

import social_post as SP
import social_upload as SU

FB = SU.FB_VER


def _state_path(plan_path: Path) -> Path:
    return plan_path.with_name(plan_path.stem + ".state.json")


def long_url(tag: str, posts: Path = Path("scripts/posts")) -> str | None:
    """Link video dài YouTube cùng mã video (tìm trong các file kế hoạch đã đăng)."""
    for pp in sorted(posts.glob("*.json")):
        if pp.name.endswith(".state.json") or not _state_path(pp).exists():
            continue
        try:
            pl = json.loads(pp.read_text(encoding="utf-8"))
            st = json.loads(_state_path(pp).read_text(encoding="utf-8"))
        except Exception:
            continue
        if pl.get("tag") == tag and (pl.get("youtube") or {}).get("item", "long") == "long" and st.get("yt_id"):
            return f"https://youtu.be/{st['yt_id']}"
    return None


# Trọng 23/11 23:56: TikTok đã nối vidIQ, Claude đặt lịch TikTok qua vidIQ (cùng giờ, caption Reel). Tắt gửi tay qua Telegram.
TIKTOK_TELEGRAM = False


def tiktok_caption(plan: dict) -> str | None:
    """Caption TikTok cho short: lấy plan["tiktok"]["caption"], không có thì dùng caption Reel Facebook (đã sạch link)."""
    tt = plan.get("tiktok") or {}
    if tt.get("caption"):
        return SU.strip_links(tt["caption"])[:2200]
    fb = plan.get("facebook") or {}
    if fb.get("caption") and str(fb.get("item", "")).startswith("short"):
        return SU.strip_links(fb.get("caption_cu") or fb["caption"])[:2200]
    return None


def tiktok_handoff(plan: dict, rel: dict, st: dict) -> str | None:
    """Trọng 23/11: TikTok chưa đăng tự động được (app chưa qua kiểm duyệt). Máy gửi sẵn qua Telegram
    file short + caption + giờ đăng; Trọng mở TikTok, đăng hoặc hẹn giờ trong app."""
    if not TIKTOK_TELEGRAM or st.get("tiktok_sent"):
        return None
    item = next((c.get("item") for c in (plan.get("facebook") or {}, plan.get("youtube") or {})
                 if str(c.get("item", "")).startswith("short")), None)
    cap = tiktok_caption(plan)
    if not item or not cap or not rel.get(item):
        return None
    fb, y = plan.get("facebook") or {}, plan.get("youtube") or {}
    if fb.get("publish_unix"):
        when = datetime.fromtimestamp(fb["publish_unix"], timezone.utc)
    else:
        when = datetime.fromisoformat(y["publish_at"].replace("Z", "+00:00"))
    vn = when.astimezone(timezone(timedelta(hours=7)))
    thu = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"][vn.weekday()]
    try:
        import insight_publish as PB
        PB.tg_video(Path(rel[item]), f"🎵 TIKTOK: đăng {thu} {vn:%d/%m} lúc {vn:%H:%M}. Tải video này, caption ở tin nhắn tiếp theo.")
        PB.tg_text(cap)
        tk = SU.cta_comment(fb.get("comment") or y.get("comment") or "")
        PB.tg_text(f"💬 Bình luận TikTok (đăng xong dán vào bình luận rồi ghim):\n\n{tk}")
    except Exception as ex:
        return f"TikTok: gửi Telegram lỗi {str(ex)[:120]}"
    st["tiktok_sent"] = True
    return f"TikTok: đã gửi video + caption qua Telegram, Trọng đăng {thu} {vn:%d/%m} {vn:%H:%M}"


def fb_long_upload(page: str, tok: str, path: Path, fb: dict) -> str:
    """Đăng video dài lên Trang, hẹn giờ công khai. 10/12: video 302 MB gửi 1 lần bị Facebook trả lỗi rỗng,
    nên tải theo từng mẩu (resumable: start, transfer, finish) như hướng dẫn của Facebook cho file lớn."""
    url = f"https://graph-video.facebook.com/{FB}/{page}/videos"
    size = path.stat().st_size
    r = requests.post(url, data={"access_token": tok, "upload_phase": "start", "file_size": str(size)}, timeout=120)
    if not r.ok:
        raise RuntimeError(f"Facebook video dài (bắt đầu) lỗi {r.status_code}: {r.text[:300]}")
    j = r.json()
    sid, vid = j["upload_session_id"], j.get("video_id", "")
    start, end = int(j["start_offset"]), int(j["end_offset"])
    with open(path, "rb") as f:
        while start < end:
            f.seek(start)
            chunk = f.read(end - start)
            for k in range(3):
                t = requests.post(url, data={"access_token": tok, "upload_phase": "transfer", "upload_session_id": sid,
                                             "start_offset": str(start)},
                                  files={"video_file_chunk": ("chunk.mp4", chunk, "application/octet-stream")}, timeout=600)
                if t.ok:
                    break
                if k == 2:
                    raise RuntimeError(f"Facebook video dài (tải mẩu {start}) lỗi {t.status_code}: {t.text[:300]}")
                time.sleep(5 * (k + 1))
            start, end = int(t.json()["start_offset"]), int(t.json()["end_offset"])
    r = requests.post(url, data={"access_token": tok, "upload_phase": "finish", "upload_session_id": sid,
                                 "title": fb.get("title", "")[:250], "description": SU.strip_links(fb["caption"])[:5000],
                                 "published": "false", "scheduled_publish_time": str(fb["publish_unix"])}, timeout=300)
    if not r.ok or not r.json().get("success", True):
        raise RuntimeError(f"Facebook video dài (hoàn tất) lỗi {r.status_code}: {r.text[:300]}")
    return vid


def short_comment(plan: dict, posts: Path = Path("scripts/posts")) -> dict | None:
    """Trọng 23/11: short đăng lên YouTube LUÔN phải có bình luận. Kế hoạch không ghi thì máy tự tạo:
    câu hỏi mồi bàn luận, không link (Trọng 01/01/2027), đăng 5 phút sau giờ công khai."""
    y = plan.get("youtube") or {}
    if not y.get("publish_at") or y.get("comment"):   # 26/11: mọi video (dài + short) đều có bình luận
        return None
    text = SU.cta_comment("Bạn thấy điều nào khó áp dụng nhất? Comment cho mình biết nhé 👇",
                          seed=f"{plan.get('tag', '')}-{y.get('item', '')}")
    at = datetime.fromisoformat(y["publish_at"].replace("Z", "+00:00")) + timedelta(minutes=5)
    return {"comment": text, "comment_at": at.strftime("%Y-%m-%dT%H:%M:%SZ")}


def _tg(msg: str):
    try:
        import insight_publish as PB
        PB.tg_text(msg)
    except Exception:
        pass


def with_endcard(path: Path, card: Path) -> Path:
    """Trọng 22/11: cuối short có thẻ "Xem bản đầy đủ" 3 giây (ảnh tĩnh, mờ dần vào)."""
    import subprocess
    out = path.with_name(path.stem + "-endcard.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(path), "-loop", "1", "-t", "3", "-i", str(card),
                    "-f", "lavfi", "-t", "3", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
                    "[1:v]scale=1080:1920,format=yuv420p,fps=30,fade=t=in:st=0:d=0.35[e];[0:v]fps=30,format=yuv420p[a];"
                    "[a][0:a][e][2:a]concat=n=2:v=1:a=1[v][au]", "-map", "[v]", "-map", "[au]", "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
    return out


def yt_existing(tok: str, title: str) -> str | None:
    """Tìm video cùng tiêu đề trong 15 video tải lên gần nhất (kể cả riêng tư/hẹn giờ)."""
    ch = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "contentDetails", "mine": "true"},
                      headers={"Authorization": f"Bearer {tok}"}, timeout=60).json()
    try:
        up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    except (KeyError, IndexError):
        return None
    r = requests.get("https://www.googleapis.com/youtube/v3/playlistItems", params={"part": "snippet", "playlistId": up, "maxResults": 15},
                     headers={"Authorization": f"Bearer {tok}"}, timeout=60).json()
    return next((i["snippet"]["resourceId"]["videoId"] for i in r.get("items", []) if i["snippet"]["title"] == title), None)


def post(plan_path: Path):
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    rel = SP.fetch_release(plan["tag"], Path("rel"), plan.get("artifact"), plan.get("release"), plan.get("file"))   # plan có "artifact": {run_id, name} thì lấy video từ Artifacts
    for ext in ("png", "jpg"):   # Trọng 26/11: ảnh bìa đã chốt lại sau khi dựng nằm ở scripts/posts/thumbs/<mã>.png, ưu tiên hơn ảnh trong Release
        own = Path("scripts/posts/thumbs") / f"{str(plan['tag']).replace('insight-', '')}.{ext}"
        if own.exists():
            rel["thumb"] = own
            break
    st = json.loads(_state_path(plan_path).read_text(encoding="utf-8")) if _state_path(plan_path).exists() else {}
    report = []
    save = lambda: _state_path(plan_path).write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    y = plan.get("youtube")
    same = None
    if y and not st.get("yt_id"):
        tok = SU._yt_token()
        pl = SP.yt_playlist(tok, y.get("playlist", ""))
        if "{LONG_URL}" in y["description"]:   # short: link bản đầy đủ lấy từ video dài cùng mã (phải đăng video dài trước)
            lu = long_url(plan["tag"])
            if not lu:
                raise RuntimeError("Chưa có video dài YouTube cùng mã, đặt lịch video dài trước rồi mới đặt short")
            y = {**y, "description": y["description"].replace("{LONG_URL}", lu)}
        desc = y["description"].replace("{PLAYLIST_URL}", f"https://www.youtube.com/playlist?list={pl}" if pl else "")
        meta = {"snippet": {"title": y["title"][:100], "description": desc[:4900], "tags": y.get("tags", []), "categoryId": "27",
                            "defaultLanguage": "vi", "defaultAudioLanguage": "vi"},
                "status": {"privacyStatus": "private", "publishAt": y["publish_at"], **SU.YT_STATUS_BASE}}
        same = yt_existing(tok, y["title"][:100])
        if same in st.get("replaced_yt", []):   # bản cũ vừa xoá (lệnh replace) có thể còn trong danh sách vài phút: không dùng lại
            same = None
    if y and not st.get("yt_id") and same:   # lần chạy trước đã tải lên nhưng chưa kịp lưu trạng thái: dùng lại, không tải trùng
        st["yt_id"] = same
        save()
        report.append(f"YouTube: đã có sẵn từ lần chạy trước, lịch {y['publish_at']}. Link: https://youtu.be/{same}")
    if y and not st.get("yt_id"):
        path = rel[y.get("item", "long")]
        if y.get("endcard"):
            path = with_endcard(path, Path(y["endcard"]))
        size = path.stat().st_size
        r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                          headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                                   "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)}, data=json.dumps(meta), timeout=60)
        if not r.ok:   # in lý do YouTube trả về (vd uploadLimitExceeded: hết lượt tải lên trong ngày)
            raise RuntimeError(f"YouTube từ chối tải lên ({r.status_code}): {r.text[:300]}")
        with open(path, "rb") as f:
            up = requests.put(r.headers["Location"], headers={"Content-Type": "video/mp4", "Content-Length": str(size)}, data=f, timeout=900)
        up.raise_for_status()
        vid = up.json()["id"]
        st["yt_id"] = vid
        save()
        th = Path(y["thumb"]) if y.get("thumb") else (rel.get("thumb") if y.get("item", "long") == "long" else None)
        if th:   # short dùng bìa riêng của short, không dùng bìa video dài
            st["thumb_ok"] = SU.yt_thumb(tok, vid, th)
        SP.yt_add(tok, pl, vid)
        report.append(f"YouTube: đã tải lên, tự công khai lúc {y['publish_at']} (giờ VN +7). Link: https://youtu.be/{vid}")
        # Trọng 26/11: API không gắn được "Video liên quan" cho Short và không ghim được bình luận, nhắc Trọng làm tay trong Studio
        if str(y.get("item", "long")).startswith("short"):
            report.append("👉 Việc tay trong YouTube Studio: gắn 'Video liên quan' (Related video) của Short này trỏ về video dài, rồi ghim bình luận câu hỏi")
        else:
            report.append("👉 Việc tay trong YouTube Studio: ghim bình luận câu hỏi khi bot đăng xong (API không ghim được)")
    th =(Path(y["thumb"]) if y and y.get("thumb") else rel.get("thumb") if y and y.get("item", "long") == "long" else None)
    if y and st.get("yt_id") and not st.get("thumb_ok") and th:   # gắn lại ảnh bìa nếu lần trước bị chặn
        st["thumb_ok"] = SU.yt_thumb(SU._yt_token(), st["yt_id"], th)
        report.append("YouTube ảnh bìa: " + ("đã gắn" if st["thumb_ok"] else "vẫn bị chặn, kênh chưa xác minh xong"))
    if y and st.get("yt_id") and y.get("update_seo"):
        tok = SU._yt_token()
        desc = y["description"]
        if "{LONG_URL}" in desc:
            desc = desc.replace("{LONG_URL}", long_url(plan["tag"]) or "")
        sn = {"title": y["title"][:100], "description": desc[:4900], "tags": y.get("tags", []),
              "categoryId": "27", "defaultLanguage": "vi", "defaultAudioLanguage": "vi"}
        ur = requests.put("https://www.googleapis.com/youtube/v3/videos?part=snippet",
                          headers={"Authorization": f"Bearer {tok}"}, json={"id": st["yt_id"], "snippet": sn}, timeout=60)
        report.append("YouTube SEO: " + ("đã cập nhật" if ur.ok else f"lỗi {ur.status_code} {ur.text[:150]}"))
    fb0 = plan.get("facebook") or {}
    if st.get("fb_id") and st.get("fb_thumb_ok") is False and fb0.get("thumb"):   # Trọng 24/11: đổi ảnh bìa video dài Facebook đã đặt lịch
        try:
            with open(fb0["thumb"], "rb") as fh:
                mime = "image/png" if str(fb0["thumb"]).endswith(".png") else "image/jpeg"
                tr = requests.post(f"https://graph.facebook.com/{FB}/{st['fb_id']}/thumbnails",
                                   params={"access_token": os.environ["FB_PAGE_TOKEN"].strip(), "is_preferred": "true"},
                                   files={"source": (Path(fb0["thumb"]).name, fh, mime)}, timeout=120)
            st["fb_thumb_ok"] = tr.ok
            report.append("Facebook ảnh bìa mới: " + ("đã gắn" if tr.ok else f"lỗi {tr.status_code}"))
        except Exception as ex:
            report.append(f"Facebook ảnh bìa mới lỗi: {ex}")
    fb = plan.get("facebook")
    if fb and not st.get("fb_id") and fb.get("item") == "long":   # video dài 16:9: video thường của Trang, hẹn giờ công khai
        page, tok = os.environ["FB_PAGE_ID"].strip(), os.environ["FB_PAGE_TOKEN"].strip()
        st["fb_id"] = fb_long_upload(page, tok, Path(rel["long"]), fb)
        st["fb_caption_clean"] = True
        save()
        th = Path(fb["thumb"]) if fb.get("thumb") else rel.get("thumb")
        if th:
            try:
                with open(th, "rb") as fh:
                    mime = "image/png" if str(th).endswith(".png") else "image/jpeg"
                    tr = requests.post(f"https://graph.facebook.com/{FB}/{st['fb_id']}/thumbnails", params={"access_token": tok, "is_preferred": "true"},
                                       files={"source": (Path(th).name, fh, mime)}, timeout=120)
                report.append("Facebook ảnh bìa video dài: " + ("đã gắn" if tr.ok else f"lỗi {tr.status_code}"))
            except Exception as ex:
                report.append(f"Facebook ảnh bìa lỗi: {ex}")
        when = datetime.fromtimestamp(fb["publish_unix"], timezone.utc).isoformat()
        report.append(f"Facebook video dài: đã đặt lịch đăng lúc {when} (giờ VN +7), id {st['fb_id']}")
    if fb and not st.get("fb_id"):
        page, tok = os.environ["FB_PAGE_ID"].strip(), os.environ["FB_PAGE_TOKEN"].strip()
        s0 = requests.post(f"https://graph.facebook.com/{FB}/{page}/video_reels", json={"upload_phase": "start", "access_token": tok}, timeout=60)
        s0.raise_for_status()
        rid = s0.json()["video_id"]
        path = rel[fb.get("item", "short1")]
        if fb.get("endcard"):
            path = with_endcard(path, Path(fb["endcard"]))
        size = path.stat().st_size
        with open(path, "rb") as f:
            u = requests.post(f"https://rupload.facebook.com/video-upload/{FB}/{rid}",
                              headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size)}, data=f, timeout=600)
        u.raise_for_status()
        fin = requests.post(f"https://graph.facebook.com/{FB}/{page}/video_reels", params={
            "access_token": tok, "video_id": rid, "upload_phase": "finish", "video_state": "SCHEDULED",
            "scheduled_publish_time": str(fb["publish_unix"]), "description": SU.strip_links(fb["caption"])[:2200]}, timeout=60)
        if not fin.ok:
            raise RuntimeError(f"Facebook đặt lịch lỗi: {fin.text[:300]}")
        st["fb_id"] = rid
        save()
        if fb.get("thumb"):   # bìa riêng cho Reel
            try:
                with open(fb["thumb"], "rb") as fh:
                    tr = requests.post(f"https://graph.facebook.com/{FB}/{rid}/thumbnails", params={"access_token": tok, "is_preferred": "true"},
                                       files={"source": (Path(fb["thumb"]).name, fh, "image/jpeg")}, timeout=120)
                report.append("Facebook bìa Reel: " + ("đã gắn" if tr.ok else f"lỗi {tr.status_code}"))
            except Exception as ex:
                report.append(f"Facebook bìa Reel lỗi: {ex}")
        when = datetime.fromtimestamp(fb["publish_unix"], timezone.utc).isoformat()
        report.append(f"Facebook Reel: đã đặt lịch đăng lúc {when} (giờ VN +7), id {rid}")
    line = tiktok_handoff(plan, rel, st)
    if line:
        report.append(line)
    elif not st.get("tiktok_vidiq_post") and (st.get("yt_id") or st.get("fb_id")):
        when_tt = (y or {}).get("publish_at") or ""
        report.append(f"🎵 TikTok (vidIQ): CHƯA ĐỒNG BỘ cho {plan.get('tag', '')} (cần đặt lịch cùng giờ YouTube {when_tt})")
    st.setdefault("comments_done", [])
    _state_path(plan_path).write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    if st.get("yt_id") or st.get("fb_id"):
        _mark_public(plan)
    for line in report:
        print("KẾT QUẢ:", line)
    if report:
        _tg("🗓 ĐÃ ĐẶT LỊCH ĐĂNG\n" + "\n".join(report))


def _mark_public(plan: dict) -> None:
    """Trọng 05/12: chỉ video đăng công khai mới tính vào nhật ký cảnh (tránh 2 video cạnh nhau trùng phông).
    plan["story"] (tuỳ chọn): kịch bản hình dựng tay, ghi thẳng thành công khai."""
    try:
        import draw_kit as DK
        y, fb = plan.get("youtube") or {}, plan.get("facebook") or {}
        when = y.get("publish_at") or (datetime.fromtimestamp(fb["publish_unix"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                                      if fb.get("publish_unix") else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        item = y.get("item") or fb.get("item") or "short1"
        tag = str(plan.get("tag", ""))
        if plan.get("story") and Path(plan["story"]).exists():
            sets, props = DK.story_parts(json.loads(Path(plan["story"]).read_text(encoding="utf-8")))
            DK.record_usage(f"{tag}|{item}", plan.get("youtube", {}).get("title", tag), sets, props, tag=tag, item=item, public_at=when)
        else:
            DK.mark_public(tag, item, when)
    except Exception as ex:   # nhật ký cảnh hỏng không được làm hỏng việc đăng
        print("   ! ghi nhật ký cảnh lỗi:", str(ex)[:150], flush=True)


def comments():
    now = datetime.now(timezone.utc)
    for plan_path in sorted(Path("scripts/posts").glob("*.json")):
        if plan_path.name.endswith(".state.json"):
            continue
        sp = _state_path(plan_path)
        if not sp.exists():
            continue
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        st = json.loads(sp.read_text(encoding="utf-8"))
        done = st.setdefault("comments_done", [])
        yt_url = f"https://youtu.be/{st['yt_id']}" if st.get("yt_id") else "kênh YouTube Smart Penguin Insights"
        for key in ("youtube",):   # Trọng 01/01/2027: Facebook không cần bình luận (bật lại thì lọc bài cũ kẻo đăng bù hàng loạt)
            c = plan.get(key) or {}
            if key == "youtube" and plan.get("youtube"):
                c = {**c, **(short_comment(plan) or {})}
            if key == "facebook" and c and not c.get("comment") and c.get("publish_unix"):
                at = datetime.fromtimestamp(c["publish_unix"], timezone.utc) + timedelta(minutes=5)
                c = {**c, "comment": SU.cta_comment(seed=f"{plan.get('tag', '')}-fb-{c.get('item', '')}"), "comment_at": at.strftime("%Y-%m-%dT%H:%M:%SZ")}
            if not c.get("comment") or key in done:
                continue
            if datetime.fromisoformat(c["comment_at"].replace("Z", "+00:00")) > now:
                continue
            text = c["comment"].replace("{YT_URL}", yt_url)
            if "{LONG_URL}" in text:
                text = text.replace("{LONG_URL}", long_url(plan.get("tag", "")) or yt_url)
            text = SU.cta_comment(text)   # Trọng 01/01/2027: câu mồi bàn luận, không kéo về Telegram
            if key == "facebook" and text == SU.BAIT_COMMENT:   # Facebook không có câu riêng: dùng câu hỏi của bản YouTube
                text = SU.cta_comment((plan.get("youtube") or {}).get("comment", ""))
            ok, err = False, ""
            try:
                if key == "youtube" and st.get("yt_id"):
                    tok = SU._yt_token()
                    r = requests.post("https://www.googleapis.com/youtube/v3/commentThreads", params={"part": "snippet"},
                                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
                                      data=json.dumps({"snippet": {"videoId": st["yt_id"], "topLevelComment": {"snippet": {"textOriginal": text}}}}), timeout=60)
                    ok, err = r.ok, r.text[:200]
                elif key == "facebook" and st.get("fb_id"):
                    r = requests.post(f"https://graph.facebook.com/{FB}/{st['fb_id']}/comments",
                                      data={"access_token": os.environ["FB_PAGE_TOKEN"].strip(), "message": text}, timeout=60)
                    ok, err = r.ok, r.text[:200]
            except Exception as ex:
                err = str(ex)[:200]
            done.append(key)   # chỉ thử 1 lần; lỗi thì gửi Telegram để Trọng dán tay
            where = f"https://youtu.be/{st.get('yt_id')}" if key == "youtube" else "Reel trên Trang Facebook"
            if ok:
                msg = f"💬 Đã đăng bình luận {key} ({where}). Vào bấm ⋮ > Ghim nhé."
            else:
                msg = (f"💬 Máy không đăng được bình luận {key} ({err[:120]}). Dán tay rồi Ghim ở {where}:\n\n{text}"
                       if key == "youtube" else f"💬 Facebook chưa có quyền bình luận nên đã BỎ QUA link (không gắn link vào bài). Lỗi: {err[:120]}")
            print("BÌNH LUẬN:", key, "OK" if ok else "LỖI " + err)
            _tg(msg)
        # Trọng 21/11: Facebook bóp bài có link, nên caption Reel đã đăng phải sạch link (link chỉ ở bình luận)
        if st.get("fb_id") and not st.get("fb_caption_clean") and (plan.get("facebook") or {}).get("caption"):
            try:
                r = requests.post(f"https://graph.facebook.com/{FB}/{st['fb_id']}", timeout=60, data={
                    "access_token": os.environ["FB_PAGE_TOKEN"].strip(), "description": SU.strip_links(plan["facebook"]["caption"])[:2200]})
                print("FACEBOOK CAPTION SẠCH LINK:", "OK" if r.ok else f"LỖI {r.text[:200]}")
                if r.ok:
                    st["fb_caption_clean"] = True
            except Exception as ex:
                print("FACEBOOK CAPTION lỗi:", str(ex)[:150])
        # Trọng 12/12: đổi tiêu đề video dài Facebook đã đặt lịch (state "fb_title_v2": false = cần đổi theo plan)
        fbp = plan.get("facebook") or {}
        if st.get("fb_id") and st.get("fb_title_v2") is False and fbp.get("title") and fbp.get("item") == "long":
            try:
                r = requests.post(f"https://graph.facebook.com/{FB}/{st['fb_id']}", timeout=60, data={
                    "access_token": os.environ["FB_PAGE_TOKEN"].strip(), "name": fbp["title"][:250]})
                print("FACEBOOK TIÊU ĐỀ MỚI:", "OK" if r.ok else f"LỖI {r.text[:200]}")
                if r.ok:
                    st["fb_title_v2"] = True
            except Exception as ex:
                print("FACEBOOK TIÊU ĐỀ lỗi:", str(ex)[:150])
        # Trọng 21/11: gỡ phụ đề tự động của YouTube (đè lên phụ đề có sẵn trong video). YouTube tạo nó vài phút
        # đến vài giờ sau khi đăng, nên cứ mỗi lần chạy thì thử lại cho tới khi gỡ được (tối đa 48 giờ).
        pub0 = (plan.get("youtube") or {}).get("publish_at", "")
        chua_cong_khai = bool(pub0) and now < datetime.fromisoformat(pub0.replace("Z", "+00:00"))
        # chưa tới giờ công khai thì chưa có phụ đề tự động: bỏ qua cho đỡ tốn quota YouTube (mỗi lần hỏi 50 điểm)
        if st.get("yt_id") and not st.get("asr_removed") and not chua_cong_khai:
            try:
                tok = SU._yt_token()
                H = {"Authorization": f"Bearer {tok}"}
                caps = requests.get("https://www.googleapis.com/youtube/v3/captions", params={"part": "snippet", "videoId": st["yt_id"]},
                                    headers=H, timeout=60).json().get("items", [])
                for c in caps:
                    if c["snippet"].get("trackKind") == "asr":
                        r = requests.delete("https://www.googleapis.com/youtube/v3/captions", params={"id": c["id"]}, headers=H, timeout=60)
                        if r.status_code in (200, 204):
                            st["asr_removed"] = True
                            print("PHỤ ĐỀ TỰ ĐỘNG: đã gỡ", st["yt_id"])
                pub = (plan.get("youtube") or {}).get("publish_at", "")
                if pub and now > datetime.fromisoformat(pub.replace("Z", "+00:00")) + timedelta(hours=48):
                    st["asr_removed"] = st.get("asr_removed") or "het_han"
            except Exception as ex:
                print("PHỤ ĐỀ TỰ ĐỘNG lỗi:", str(ex)[:150])
        # Trọng 14/12: ảnh bìa duyệt sau khi video đã đặt lịch. youtube.thumb_late = ảnh trong repo; đổi sang file khác thì máy gắn lại.
        yl = (plan.get("youtube") or {}).get("thumb_late")
        if st.get("yt_id") and yl and st.get("thumb_late_done") != yl and Path(yl).exists() and st.get("thumb_late_tries", 0) < 3:
            try:
                st["thumb_late_tries"] = st.get("thumb_late_tries", 0) + 1
                if SU.yt_thumb(SU._yt_token(), st["yt_id"], Path(yl)):
                    st["thumb_late_done"], st["thumb_late_tries"] = yl, 0
                    print("YOUTUBE ẢNH BÌA MỚI: đã gắn", st["yt_id"], yl)
                elif st["thumb_late_tries"] >= 3:
                    _tg(f"🖼 Máy không gắn được ảnh bìa mới cho https://youtu.be/{st['yt_id']} sau 3 lần, đổi tay trong YouTube Studio nhé")
            except Exception as ex:
                print("YOUTUBE ẢNH BÌA lỗi:", str(ex)[:150])
        # Trọng 20/12: bìa Facebook đồng bộ với bìa YouTube. facebook.thumb_late = ảnh trong repo, đổi sang file khác thì máy gắn lại.
        fl = (plan.get("facebook") or {}).get("thumb_late")
        if st.get("fb_id") and fl and st.get("fb_thumb_late_done") != fl and Path(fl).exists() and st.get("fb_thumb_late_tries", 0) < 3:
            st["fb_thumb_late_tries"] = st.get("fb_thumb_late_tries", 0) + 1
            try:
                with open(fl, "rb") as fh:
                    r = requests.post(f"https://graph.facebook.com/{FB}/{st['fb_id']}/thumbnails",
                                      params={"access_token": os.environ["FB_PAGE_TOKEN"].strip(), "is_preferred": "true"},
                                      files={"source": (Path(fl).name, fh, "image/png" if fl.endswith(".png") else "image/jpeg")}, timeout=120)
                if r.ok:
                    st["fb_thumb_late_done"], st["fb_thumb_late_tries"] = fl, 0
                print("FACEBOOK ẢNH BÌA MỚI:", st["fb_id"], fl, "đã gắn" if r.ok else f"LỖI {r.status_code} {r.text[:200]}")
            except Exception as ex:
                print("FACEBOOK ẢNH BÌA lỗi:", type(ex).__name__)   # không in ex: có thể kèm token trong URL
            if st["fb_thumb_late_tries"] >= 3:
                _tg(f"🖼 Máy không gắn được ảnh bìa Facebook cho {plan.get('tag', '')} sau 3 lần, đổi tay trong Meta Business Suite nhé")
        sp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


def replace(plan_path: Path):
    """Trọng 05/12 ("Thay đi"): thay short đã hẹn giờ bằng bản dựng lại. Xoá video YouTube và Reel Facebook cũ còn đang hẹn giờ
    (chưa công khai), xoá id trong trạng thái, rồi post() tải bản mới (Release có file mới) với đúng tiêu đề, mô tả, giờ cũ.
    Chạy lại sau khi lỗi giữa chừng vẫn an toàn: id cũ đã xoá thì không xoá lại."""
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    sp = _state_path(plan_path)
    st = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {}
    y, fb = plan.get("youtube") or {}, plan.get("facebook") or {}
    now_utc = datetime.now(timezone.utc)
    if y.get("publish_at") and datetime.fromisoformat(y["publish_at"].replace("Z", "+00:00")) <= now_utc + timedelta(minutes=30):
        raise RuntimeError(f"{plan_path.name}: sắp hoặc đã tới giờ đăng YouTube, không thay nữa")
    if fb.get("publish_unix") and fb["publish_unix"] <= now_utc.timestamp() + 1800:
        raise RuntimeError(f"{plan_path.name}: sắp hoặc đã tới giờ đăng Facebook, không thay nữa")
    report = []
    if st.get("yt_id"):
        tok = SU._yt_token()
        info = requests.get("https://www.googleapis.com/youtube/v3/videos", params={"part": "status", "id": st["yt_id"]},
                            headers={"Authorization": f"Bearer {tok}"}, timeout=60).json().get("items") or []
        if info and info[0]["status"].get("privacyStatus") != "private":
            raise RuntimeError(f"YouTube {st['yt_id']} đã công khai, không xoá")
        if y.get("replace_keep_old"):   # Trọng 15/12: không xoá bản cũ, chỉ gỡ giờ hẹn (để riêng tư), Trọng duyệt rồi mới xoá
            r = requests.put("https://www.googleapis.com/youtube/v3/videos?part=status", headers={"Authorization": f"Bearer {tok}"},
                             json={"id": st["yt_id"], "status": {"privacyStatus": "private", **SU.YT_STATUS_BASE}}, timeout=60)
            if not r.ok:
                raise RuntimeError(f"YouTube gỡ giờ hẹn bản cũ lỗi ({r.status_code}): {r.text[:300]}")
            if r.json().get("status", {}).get("publishAt"):
                raise RuntimeError(f"YouTube {st['yt_id']} vẫn còn giờ hẹn, dừng để không đăng trùng")
            report.append(f"YouTube: bản cũ {st['yt_id']} đã gỡ giờ hẹn, để riêng tư (KHÔNG xoá, chờ Trọng duyệt xoá)")
        else:
            r = requests.delete("https://www.googleapis.com/youtube/v3/videos", params={"id": st["yt_id"]},
                                headers={"Authorization": f"Bearer {tok}"}, timeout=60)
            if not (r.ok or r.status_code == 404):
                raise RuntimeError(f"YouTube xoá bản cũ lỗi ({r.status_code}): {r.text[:300]}")
            report.append(f"YouTube: đã xoá bản cũ đang hẹn giờ {st['yt_id']}")
        st.setdefault("replaced_yt", []).append(st.pop("yt_id"))
        for k in ("thumb_ok", "asr_removed"):
            st.pop(k, None)
        sp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    if st.get("fb_id"):
        tok = os.environ["FB_PAGE_TOKEN"].strip()
        r = requests.delete(f"https://graph.facebook.com/{FB}/{st['fb_id']}", params={"access_token": tok}, timeout=60)
        if not (r.ok or r.status_code == 404):
            raise RuntimeError(f"Facebook xoá Reel cũ lỗi ({r.status_code}): {r.text[:300]}")
        report.append(f"Facebook: đã xoá Reel cũ đang hẹn giờ {st['fb_id']}")
        st.setdefault("replaced_fb", []).append(st.pop("fb_id"))
        for k in ("fb_caption_clean", "fb_thumb_ok"):
            st.pop(k, None)
        sp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    st["comments_done"] = []
    st.pop("tiktok_sent", None)
    sp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    for line in report:
        print("KẾT QUẢ:", line, flush=True)
    post(plan_path)


def now(plan_path: Path):
    """Trọng 24/11 "sớm hơn được không": bài đã đặt lịch thì đưa lên NGAY (YouTube công khai, Reel Facebook đăng luôn),
    dời giờ bình luận về bây giờ."""
    st = json.loads(_state_path(plan_path).read_text(encoding="utf-8"))
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    report = []
    if st.get("yt_id"):
        tok = SU._yt_token()
        r = requests.put("https://www.googleapis.com/youtube/v3/videos?part=status", headers={"Authorization": f"Bearer {tok}"},
                         json={"id": st["yt_id"], "status": {"privacyStatus": "public", **SU.YT_STATUS_BASE}},
                         timeout=60)
        report.append(f"YouTube: {'đã công khai ngay' if r.ok else 'lỗi ' + r.text[:200]} https://youtu.be/{st['yt_id']}")
    if st.get("fb_id"):
        tok = os.environ["FB_PAGE_TOKEN"].strip()
        r = requests.post(f"https://graph.facebook.com/{FB}/{st['fb_id']}", data={"access_token": tok, "published": "true"}, timeout=60)
        if not r.ok:   # Reel hẹn giờ: thử dời giờ đăng về sớm nhất Facebook cho phép (10 phút)
            t = int(time.time()) + 11 * 60
            r2 = requests.post(f"https://graph.facebook.com/{FB}/{st['fb_id']}",
                               data={"access_token": tok, "scheduled_publish_time": str(t)}, timeout=60)
            report.append("Facebook: " + (f"không đăng ngay được, đã dời giờ đăng về {datetime.fromtimestamp(t, timezone.utc):%H:%M} UTC"
                                          if r2.ok else f"lỗi {r.text[:150]} / {r2.text[:150]}"))
        else:
            report.append("Facebook Reel: đã đăng ngay")
    soon = (datetime.now(timezone.utc) - timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ")   # bình luận đăng luôn trong lượt này
    for key in ("youtube", "facebook"):
        if (plan.get(key) or {}).get("comment_at"):
            plan[key]["comment_at"] = soon
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    for line in report:
        print("KẾT QUẢ:", line, flush=True)
    _tg("🚀 Đăng ngay " + plan.get("tag", "") + "\n" + "\n".join(report))


def retime(plan_path: Path):
    """Trọng 26/11: dời giờ công khai của bài đã đặt lịch theo giờ mới trong plan (YouTube publishAt, Facebook scheduled_publish_time)."""
    st = json.loads(_state_path(plan_path).read_text(encoding="utf-8"))
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    y, fb, report = plan.get("youtube") or {}, plan.get("facebook") or {}, []
    if st.get("yt_id") and y.get("publish_at"):
        tok = SU._yt_token()
        r = requests.put("https://www.googleapis.com/youtube/v3/videos?part=status", headers={"Authorization": f"Bearer {tok}"},
                         json={"id": st["yt_id"], "status": {"privacyStatus": "private", "publishAt": y["publish_at"],
                                                             **SU.YT_STATUS_BASE}}, timeout=60)
        report.append(f"YouTube: {'dời lịch sang ' + y['publish_at'] if r.ok else 'lỗi ' + r.text[:200]} https://youtu.be/{st['yt_id']}")
    if st.get("fb_id") and fb.get("publish_unix"):
        tok = os.environ["FB_PAGE_TOKEN"].strip()
        r = requests.post(f"https://graph.facebook.com/{FB}/{st['fb_id']}",
                          data={"access_token": tok, "scheduled_publish_time": str(fb["publish_unix"])}, timeout=60)
        when = datetime.fromtimestamp(fb["publish_unix"], timezone.utc).isoformat()
        report.append(f"Facebook: {'dời lịch sang ' + when if r.ok else 'lỗi ' + r.text[:200]} id {st['fb_id']}")
    if st.get("tiktok_vidiq_post") and y.get("publish_at"):
        report.append(f"🎵 TikTok (vidIQ): CẦN DỜI bài {st['tiktok_vidiq_post']} sang {y['publish_at']} (giờ VN +7)")
    for line in report:
        print("KẾT QUẢ:", line, flush=True)
    if report:
        _tg("🕒 ĐÃ DỜI LỊCH " + plan.get("tag", "") + "\n" + "\n".join(report))


if __name__ == "__main__":
    if sys.argv[1] == "post":
        # Trọng 26/11: nhận nhiều plan cách nhau dấu phẩy (gắn lại ảnh bìa hàng loạt trong 1 lượt chạy).
        # Lỗi ở 1 plan không chặn các plan sau; cuối cùng vẫn báo lỗi để workflow đỏ.
        errs = []
        for one in [x.strip() for x in sys.argv[2].split(",") if x.strip()]:
            try:
                post(Path(one))
            except Exception as ex:
                print("LỖI", one, ex)
                errs.append(one)
        if errs:
            raise SystemExit(f"Lỗi ở: {', '.join(errs)}")
    elif sys.argv[1] == "replace":
        errs = []
        for one in [x.strip() for x in sys.argv[2].split(",") if x.strip()]:
            try:
                replace(Path(one))
            except Exception as ex:
                print("LỖI", one, ex)
                errs.append(one)
        if errs:
            raise SystemExit(f"Lỗi ở: {', '.join(errs)}")
    elif sys.argv[1] == "now":
        now(Path(sys.argv[2]))
    elif sys.argv[1] == "retime":   # Trọng 05/12: dời nhiều bài 1 lượt (plan cách nhau dấu phẩy)
        for one in [x.strip() for x in sys.argv[2].split(",") if x.strip()]:
            retime(Path(one))
    else:
        comments()
