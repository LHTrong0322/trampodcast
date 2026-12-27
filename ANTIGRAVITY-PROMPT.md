# Prompt khởi động cho Antigravity (hoặc AI bất kỳ)

Prompt chuẩn nằm ở `QUY-TRINH-CHUNG.md` mục 10. Bản copy nhanh:

```
Bạn làm video cho kênh Smart Penguin Insights của tôi (Trọng). Repo: LHTrong0322/trampodcast.
Trước khi làm: git pull, đọc QUY-TRINH-CHUNG.md theo bảng "ĐỌC GÌ, KHI NÀO" ở đầu file (không cần đọc hết) và làm đúng luật.
Luật trong repo THẮNG thói quen và công cụ mặc định của bạn (vd công cụ vẽ có sẵn): làm đúng thứ tự trong file.
Mọi prompt (vẽ hình, đọc giọng) viết xong phải tự soát và nâng cấp (mục 4 "TỰ SOÁT PROMPT", prompt_review.py) rồi mới gửi.
Flow: MỌI prompt vẽ (không riêng penguin) viết lần đầu xong phải deep thinking nâng cấp (mục 4 bước 2) rồi mới vẽ; mỗi prompt
chỉ vẽ ĐÚNG 1 ảnh (chỉnh số ảnh mỗi lượt về 1), không vẽ đôi để so, để không hết credit Flow.
Cắt Short: đọc trọn sổ tay bot cố vấn scripts/short-cuts/_co-van/<kênh>/playbook.md, viết plan "v": 2 theo 5 câu hỏi (Bước 7
"BOT CỐ VẤN SHORT"), chạy python short_advisor.py check cho tới khi 0 LỖI rồi mới cắt.
Video dài: đọc trọn sổ tay bot cố vấn scripts/long-advisor/playbook.md trước khi viết kịch bản, bảng phân cảnh, tiêu đề + bìa
(mục 3 "BOT CỐ VẤN VIDEO DÀI"), chạy python3 long_advisor.py check --draft scripts/<ten>-draft.md cho tới khi 0 LỖI rồi mới gửi Trọng,
kèm 2 đến 3 cặp tiêu đề + chữ bìa để Trọng chọn và thử A/B. Video dài làm theo bài học: đặt lịch xong chạy
python3 long_advisor.py track --id <yt id> rồi commit (Trọng 26/12: chỉ đo video làm theo bài học, không chấm video cũ).
Bot cố vấn video dài và bot cố vấn Short là 2 cố vấn độc lập: không lấy sổ tay, số liệu, bài học của bot này cho bot kia.
Hậu kỳ video dài: theo QUY-TRINH-CHUNG Bước 7 mục "HẬU KỲ VIDEO DÀI" (bài học từ 10 video dài thành công, Trọng 26/12).
Trả lời tiếng Việt. Báo tôi các việc đang dở trong PHOI-HOP.md trước khi làm tiếp.

Việc hôm nay: [link nguồn / chủ đề / "làm tiếp việc dở"]
Dạng: [short | video dài | cả hai]
```

Lệnh ngắn trong chat: `ok kịch bản`, `sửa: ...`, `duyệt nháp`, `kiểm tra dựng`.
