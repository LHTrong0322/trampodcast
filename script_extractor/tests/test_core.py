"""Test logic quan trọng: chạy bằng  .venv/bin/python -m pytest tests -q"""
from extractor import clean
from extractor.errors import classify
from extractor.native import parse_json3, parse_vtt, pick_track
from extractor.platforms import detect_platform, quick_id


def test_platform_and_ids():
    assert quick_id("https://www.youtube.com/watch?v=jNQXAC9IVRw&t=3") == "jNQXAC9IVRw"
    assert quick_id("https://youtu.be/jNQXAC9IVRw?si=x") == "jNQXAC9IVRw"
    assert quick_id("https://www.youtube.com/shorts/abcdefghijk") == "abcdefghijk"
    assert quick_id("https://www.tiktok.com/@user/video/7300000000000000000") == "7300000000000000000"
    assert quick_id("https://www.instagram.com/reel/C1a2b3/") == "C1a2b3"
    assert quick_id("https://www.facebook.com/reel/123456789") == "123456789"
    assert detect_platform("https://vm.tiktok.com/ZM123/") == "tiktok"
    assert quick_id("https://vm.tiktok.com/ZM123/") is None  # link rút gọn: hỏi yt-dlp


def test_pick_track_never_takes_translation():
    info = {"language": "vi", "subtitles": {},
            "automatic_captions": {"en": [{"ext": "vtt"}], "vi-orig": [{"ext": "vtt"}], "vi": [{"ext": "vtt"}]}}
    assert pick_track(info)[:2] == ("native_auto", "vi-orig")
    # Không có bản gốc, ngôn ngữ gốc không rõ, nhiều bản dịch: không chọn bừa
    info = {"language": None, "subtitles": {}, "automatic_captions": {"en": [{}], "fr": [{}], "de": [{}]}}
    assert pick_track(info) is None


def test_pick_track_prefers_official():
    info = {"language": "en", "subtitles": {"en-US": [{"ext": "vtt"}], "de": [{}]},
            "automatic_captions": {"en-orig": [{}]}}
    assert pick_track(info)[:2] == ("native_official", "en-US")
    assert pick_track({"language": "en", "subtitles": {}, "automatic_captions": {"en-orig": [{}]}},
                      accept_auto=False) is None


ROLLING_VTT = """WEBVTT

00:00:00.000 --> 00:00:02.000
<c>xin chào</c> các bạn

00:00:02.000 --> 00:00:02.010
xin chào các bạn

00:00:02.010 --> 00:00:04.000
xin chào các bạn
hôm nay nói về bitcoin

00:00:04.000 --> 00:00:06.000
hôm nay nói về bitcoin
và giá vàng
"""


def test_rolling_vtt_dedupe():
    segs = clean.prepare(parse_vtt(ROLLING_VTT), from_vtt=True)
    assert [s["text"] for s in segs] == ["xin chào các bạn", "hôm nay nói về bitcoin", "và giá vàng"]
    assert segs[0]["start"] == 0.0 and segs[1]["start"] == 2.01


def test_json3():
    data = '{"events":[{"tStartMs":0,"dDurationMs":1500,"segs":[{"utf8":"hello"},{"utf8":" world"}]},{"tStartMs":1500,"segs":[{"utf8":"\\n"}]}]}'
    assert parse_json3(data) == [{"start": 0.0, "end": 1.5, "text": "hello world"}]


def test_clean_keeps_words_and_marks_unclear():
    segs = [
        {"start": 0, "end": 2, "text": "giá bitcoin hôm nay ,tăng 5 %"},
        {"start": 2.2, "end": 4, "text": "giá bitcoin hôm nay ,tăng 5 %"},  # trùng liền kề
        {"start": 6, "end": 8, "text": "xyz abc", "unclear": True},
        {"start": 8.1, "end": 9, "text": "hãy đăng ký kênh", "suspect": True},
    ]
    out = clean.to_clean(clean.prepare(segs))
    assert out.count("bitcoin") == 1
    assert "Giá bitcoin hôm nay, tăng 5%" in out
    assert "[không rõ: xyz abc]" in out
    assert "[nghi Whisper tự thêm, kiểm lại: hãy đăng ký kênh]" in out
    raw = clean.to_raw(clean.prepare(segs))
    assert "giá bitcoin hôm nay ,tăng 5 %" in raw  # bản thô giữ nguyên chữ nguồn


def test_srt_format():
    srt = clean.to_srt([{"start": 61.5, "end": 3725.25, "text": "a"}])
    assert "00:01:01,500 --> 01:02:05,250" in srt


def test_error_classes():
    assert classify(Exception("ERROR: [youtube] x: Private video. Sign in")).reason == "private"
    e = classify(Exception("HTTP Error 429: Too Many Requests"))
    assert e.reason == "rate_limit" and e.transient
    assert classify(Exception("Read timed out")).transient
    assert not classify(Exception("Video unavailable. This video has been removed")).transient


def test_vietnamese_auto_subs_go_to_whisper():
    from extractor.native import native_transcript
    info = {"language": "vi", "subtitles": {}, "automatic_captions": {"vi-orig": [{"ext": "vtt", "url": "x"}]}}
    assert native_transcript(info, {"accept_auto_subtitles": True, "whisper_over_auto_langs": ["vi"]}) is None
    # Phụ đề chủ kênh tự đăng tiếng Việt vẫn được dùng (không bị đẩy sang Whisper)
    from extractor.native import pick_track
    official = {"language": "vi", "subtitles": {"vi": [{}]}, "automatic_captions": {}}
    assert pick_track(official)[0] == "native_official"


def test_proofread_only_applies_listed_fixes():
    from extractor.proofread import apply_fixes, parse_fixes
    body = "Kai gọi crypto là thị trường tranh. Không có người dùng thận. Nhớ thận trọng nhé, thận trọng."
    fixes = parse_fixes('```json\n[{"goc": "thị trường tranh", "sua": "thị trường chanh", "ly_do": "lemon market"},'
                        '{"goc": "người dùng thận", "sua": "người dùng thật", "ly_do": "ngữ cảnh"},'
                        '{"goc": "thận trọng", "sua": "x", "ly_do": "khớp 2 chỗ"},'
                        '{"goc": "không hề có", "sua": "y", "ly_do": "không có trong bài"}]\n```')
    new, applied, rejected = apply_fixes(body, fixes)
    assert "thị trường **chanh**<sup>[1]</sup>" in new
    assert "người dùng **thật**<sup>[2]</sup>" in new
    assert "Kai gọi crypto" in new  # chỗ không được đề xuất thì giữ nguyên
    assert len(applied) == 2 and len(rejected) == 2


def test_overlap_catches_copying():
    from extractor.overlap import compare, draft_speech
    src = "kyle gọi crypto là một thị trường chanh tức là người mua không phân biệt được hàng tốt hay hàng xấu"
    copied = draft_speech("Tiêu đề: abc\nLời đọc: Kyle gọi crypto là một thị trường chanh, tức là người mua không phân biệt được hàng tốt.")
    assert not compare(src, copied)["ok"]
    own = "Lời đọc: Mua coin mà không biết đâu là hàng thật, bạn sẽ coi mọi dự án như nhau. Đó là cái bẫy của altcoin."
    r = compare(src, draft_speech(own))
    assert r["ok"] and r["copied_words"] == 0
