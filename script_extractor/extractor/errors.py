"""Phân loại lỗi: lỗi tạm thời thì thử lại, lỗi cố định thì báo rõ nguyên nhân."""
import re


class ExtractError(Exception):
    def __init__(self, reason, message, transient=False):
        super().__init__(message)
        self.reason = reason
        self.transient = transient

    def human(self):
        return f"{REASONS.get(self.reason, self.reason)}: {self}"


REASONS = {
    "private": "Video riêng tư hoặc chỉ dành cho thành viên",
    "removed": "Video đã bị xoá hoặc không tồn tại",
    "login": "Nền tảng đòi đăng nhập (bật cookies_from_browser trong config hoặc gửi file trực tiếp)",
    "geo": "Video bị chặn theo khu vực",
    "drm": "Video có DRM hoặc nội dung trả phí: không vượt qua",
    "age": "Video giới hạn độ tuổi, cần đăng nhập",
    "unsupported": "Link không được hỗ trợ",
    "network": "Lỗi mạng tạm thời",
    "rate_limit": "Nền tảng đang giới hạn tốc độ (429)",
    "no_video": "Bài đăng không có video (có thể là bài ảnh hoặc livestream đã hết)",
    "no_audio": "Không tìm thấy luồng âm thanh",
    "no_speech": "Không nhận ra lời thoại nào trong âm thanh",
    "file": "Không đọc được file",
    "unknown": "Lỗi chưa phân loại",
}

_RULES = [
    ("drm", ("drm", "this video is drm protected", "paid", "purchase", "rental")),
    ("private", ("private video", "members-only", "join this channel", "this video is private")),
    ("removed", ("video unavailable", "video is unavailable", "no longer available", "has been removed", "does not exist", "404", "not found", "account associated")),
    ("age", ("confirm your age", "age-restricted", "inappropriate for some users")),
    ("login", ("login required", "log in", "sign in", "cookies", "requested content is not available", "rate-limit reached or login")),
    ("geo", ("not available in your country", "geo restrict", "geo-restricted")),
    ("rate_limit", ("429", "too many requests")),
    ("network", ("timed out", "timeout", "connection", "temporary failure", "500", "502", "503", "504", "reset by peer", "eof occurred", "incompleteread")),
    ("unsupported", ("unsupported url", "no suitable")),
    ("no_video", ("no video formats",)),
]


def classify(exc):
    if isinstance(exc, ExtractError):
        return exc
    msg = str(exc)
    low = msg.lower()
    for reason, keys in _RULES:
        if any(k in low for k in keys):
            return ExtractError(reason, _short(msg), transient=reason in ("network", "rate_limit"))
    return ExtractError("unknown", _short(msg), transient=False)


_NOISE = re.compile(r"(;?\s*please report this issue.*|\s*See\s+https?://\S+.*|\s*Check if this post is accessible.*|\s*Confirm you are on the latest.*)$",
                    re.I | re.S)


def _short(msg):
    msg = msg.replace("ERROR: ", "").strip()
    msg = _NOISE.sub("", msg).strip()
    return msg[:250]
