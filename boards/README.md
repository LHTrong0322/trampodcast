# Bảng phân cảnh tay cho video dài

Mỗi video dài có 1 file `boards/<tên kịch bản>.py` (hoặc `.json`), cùng tên với `scripts/<tên>-approved.json`.
AI đang làm việc với Trọng (Claude, Antigravity...) đọc trọn kịch bản rồi tự tay viết, theo vibe bản thử 1 (Trọng chốt 15/12).

Cách viết, vibe cần giữ, lệnh soát và gửi duyệt: `QUY-TRINH-CHUNG.md`, Bước 2b.
Hàm viết bảng: `board_kit.py`. Máy khớp giờ và dựng: `board_long.py`.
Mẫu thật: `hybrid-test/rig-nvda60.json` (60 giây đầu NVDA) và `hybrid-test/nvda_full_board.py` (phần còn lại).
