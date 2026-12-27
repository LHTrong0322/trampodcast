# CLAUDE.md: Trạm Podcast Crypto + Smart Penguin Insights

## 0. Bot chạy tự động: ĐỌC TRƯỚC

Nếu bạn đang chạy không có người (`claude -p` trong GitHub Actions: chấm kịch bản, xác nhận tin nóng, review video, growth report...):
BỎ QUA toàn bộ các mục bên dưới. Làm đúng và chỉ đúng prompt được giao, giữ nguyên định dạng đầu ra (ví dụ chỉ in JSON khi được yêu cầu).
Không hỏi lại, không in phần "ASSUMPTIONS", không gọi skill engineering.

Các mục dưới đây chỉ áp dụng cho phiên code có Trọng (sửa code, thêm tính năng, sửa lỗi).

## 1. Chủ dự án

- Trọng (@Trong0322), không có nền code, làm theo kiểu vibe coding. Giải thích bằng tiếng Việt dễ hiểu, hướng dẫn từng bước rõ ràng.
- Tuyệt đối không dùng dấu gạch dài (em dash, en dash) ở bất cứ đâu: code, comment, commit message, text video, caption. Dùng dấu phẩy hoặc dấu hai chấm.
- Luật và quy trình làm video DÙNG CHUNG với Antigravity nằm ở `QUY-TRINH-CHUNG.md` (nguồn luật duy nhất, thắng HANDOFF.md khi lệch).
  Đầu mỗi phiên làm video: đọc theo bảng "ĐỌC GÌ, KHI NÀO" ở đầu file đó (không đọc hết mọi file). Luật mới Trọng chốt thì sửa ngay file đó.
- Mọi prompt (vẽ hình Flow/Codex, câu gửi đọc giọng, prompt sinh khác) viết xong phải tự soát và nâng cấp rồi mới gửi
  (Trọng 19/12): `QUY-TRINH-CHUNG.md` mục 4 "TỰ SOÁT PROMPT", lệnh `python3 prompt_review.py`.
  Google Flow: MỌI prompt vẽ (không riêng penguin) viết lần đầu xong phải deep thinking nâng cấp (mục 4 bước 2) rồi mới vẽ.
  Nâng cấp ở prompt, không ở số lần vẽ: Flow mỗi prompt vẽ đúng 1 ảnh (số ảnh mỗi lượt = 1).
- Cắt Short (Trọng 25/12): bot cố vấn Short `short_advisor.py` + sổ tay `scripts/short-cuts/_co-van/<kênh>/playbook.md` (thuật toán,
  hành vi người xem, mẫu Short thành công, kết quả kênh). Đọc trọn sổ tay trước khi chọn đoạn; plan `"v": 2` phải qua
  `python short_advisor.py check` 0 LỖI. Chi tiết: `QUY-TRINH-CHUNG.md` Bước 7 "BOT CỐ VẤN SHORT".
- Video dài (Trọng 25/12): bot cố vấn video dài `long_advisor.py` + sổ tay `scripts/long-advisor/playbook.md` (thuật toán, hành vi
  người xem, 9 luật Trọng duyệt, mẫu video dài thành công, kết quả kênh). Đọc trọn sổ tay trước khi viết kịch bản, bảng phân cảnh,
  tiêu đề + bìa; nháp phải qua `python3 long_advisor.py check --draft ...` 0 LỖI trước khi gửi Trọng.
  Trọng 26/12: bot chỉ học từ video thành công (sổ tay mục 4: thoại chen, kết vòng về hook, đổi hình 2 đến 4 giây, nhãn số),
  không chấm video dài cũ; chỉ đo video trong `scripts/long-advisor/theo-doi.json` (`long_advisor.py track --id ...` khi đặt lịch).
  Bot cố vấn video dài và bot cố vấn Short là 2 cố vấn ĐỘC LẬP: không import nhau, sổ tay, dữ liệu, bài học lưu riêng.
  Hậu kỳ video dài (Trọng 26/12): làm theo QUY-TRINH-CHUNG Bước 7 mục "HẬU KỲ VIDEO DÀI" (bìa 1 đến 4 chữ, pinned_comment hỏi chọn phe, câu cuối nhắc video kế tiếp).
  Chi tiết: `QUY-TRINH-CHUNG.md` mục 3 "BOT CỐ VẤN VIDEO DÀI".
- Lịch sử quyết định cũ nằm ở `HANDOFF.md`: đọc khi cần bối cảnh.

## 2. Quy trình code: bộ agent-skills (addyosmani/agent-skills)

Bộ skill nằm sẵn trong `.claude/skills/` (phiên bản ghi ở `.claude/AGENT-SKILLS-VERSION`).

- Trước mọi task code, áp dụng skill `using-agent-skills` để chọn đúng quy trình.
- Feature mới: `/spec` → `/plan` → `/build` → `/test` → `/review` → `/ship`.
- Lỗi, bot chạy fail, workflow đỏ: dùng `debugging-and-error-recovery` (tái hiện, tìm nguyên nhân gốc, sửa tối thiểu, chặn lỗi quay lại).
- Ý tưởng còn mơ hồ: dùng `interview-me` để hỏi Trọng cho rõ trước khi code.
- Đụng tới key/token/secret (Gemini, Telegram, YouTube, Facebook, Claude): áp dụng `security-and-hardening`. Không bao giờ in secret ra log.

## 3. Điều chỉnh cho dự án này

- Test: chỉ viết test cho logic quan trọng (lọc tin, chấm điểm, lịch đăng, xử lý key dự phòng). Không bắt buộc TDD cho phần dựng hình, giọng đọc, giao diện.
- Pipeline podcast chạy mỗi ngày khoảng 5:00 sáng giờ VN: không được làm hỏng nó. Thay đổi lớn ở `podcast.py`, `news_flash.py`, `insight*.py`, `.github/workflows/` phải nói rõ rủi ro và cách quay lại trước khi làm.
- Chat dài hoặc chuyển sang việc mới: Trọng gõ `/impact` (skill `.claude/skills/impact/`) để lấy bản tóm tắt bàn giao, dán sang chat mới cho đỡ tốn credit.
- Những việc không hoàn tác được (đăng bài thật lên YouTube/Facebook/TikTok, xoá video, đổi secret): phải hỏi Trọng trước.
- Giữ phạm vi: chỉ sửa đúng phần được giao, thấy chỗ khác cần cải thiện thì ghi lại và hỏi.
