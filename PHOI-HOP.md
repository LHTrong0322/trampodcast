# PHOI-HOP.md: sổ phối hợp giữa các AI

Luật dùng sổ: xem `QUY-TRINH-CHUNG.md` mục 8 và 9.
- Nhận việc: thêm 1 dòng `ĐANG LÀM`, commit + push ngay. Xong/lỗi: sửa đúng dòng đó với kết quả THẬT.
- Trạng thái dùng: `ĐANG LÀM`, `XONG`, `LỖI`, `CHỜ TRỌNG`, `CẦN SOÁT`, `CẦN CLAUDE`, `CẦN AG`, `TIẾP QUẢN`.
- Dòng mới thêm lên TRÊN CÙNG bảng. Giờ là giờ Việt Nam.
- Giữ sổ ngắn: dòng `XONG` cũ hơn 3 ngày chuyển xuống `PHOI-HOP-CU.md` (AI nào mở phiên thấy thì chuyển luôn).

| Ngày giờ | Ai | Video / việc | Trạng thái | Ghi chú (run id, nguyên nhân, việc tiếp theo) |
|---|---|---|---|---|
| 10/12 18:30 | Claude | NVIDIA clone dịch 100% (`scripts/nvidia-clone-approved.json`): NHÁP giọng Hải Đăng, xếp SAU Buffett | ĐANG LÀM | Trọng "ok kịch bản" 10/12. dung.json đã trỏ bản clone (draft + fresh), thay lệnh HOÃN đang chờ. ĐỪNG đẩy dung.json khác trước khi run NVIDIA bắt đầu. Bỏ v4 (Trọng chê). |
| 10/12 17:30 | Claude | (HUỶ, thay bằng bản clone 18:30; HOÃN 18:00: Trọng chê v4, bỏ v4, đổi sang CLONE DỊCH 100% bản tiếng Anh gốc: scripts/nvidia-clone-draft.md) NVIDIA v4 (`scripts/nvidia-v4-draft.md`) | HUỶ | Trọng chê nháp NVIDIA "quá tệ". dung.json đã đổi sang nvidia-v4 (draft + fresh); GitHub tự xếp hàng sau run Buffett 48514656287 (concurrency dialogue-render). ĐỪNG đẩy dung.json khác trước khi run NVIDIA bắt đầu, sẽ thay mất hàng chờ. Bot siết: cửa khung 10%, mở đầu từ 9, bot khán giả bằng mô hình, kiểm logo, chống lặp giữa các phần, hook kịch bản từ 9. CẦN SOÁT (AG): story_review.py, story_long.py, story_bot.py, script_review.py |
| 10/12 17:10 | Claude | Đồng bộ lịch YouTube, Facebook, TikTok (Trọng duyệt) | XONG | FB video dài tiết kiệm 19:30 10/12 (id 2227291031470744, sửa lỗi tải file lớn). TikTok qua vidIQ: video dài 19:30 10/12, Short 1/2/3 19:30 12, 13, 14/12, Chu kỳ 4 năm dời sang 19:30 11/12. Mã bài vidIQ ghi ở *.state.json (`tiktok_vidiq_post`). |
| 10/12 19:30 | Claude | Thêm lại 1 dòng miễn trừ nhỏ cuối mô tả YouTube (code + 4 video tiết kiệm) | XONG | Trọng chốt lại sau phản biện AG. Đạo diễn: sửa lỗi Argument list too long (DIEM-CAN-REVIEW F5). |
| 10/12 16:05 | AG | Nâng cấp thị giác miễn phí (Story.tsx) + tự xuất .srt (story.py) | CẦN SOÁT | Đổ bóng nhân vật/đạo cụ, ánh sáng điện ảnh + nhấn mạnh 15s Hook đầu, chuyển cảnh mượt 4 frame trong Story.tsx; tự xuất file .srt khớp giọng trong story.py (3 test mới qua). Không đụng vùng đỏ, không đụng dung.json. |
| 10/12 19:00 | Claude | Sửa theo AG phản biện: cụm 3 câu cắt theo khoảng lặng (A3b); cửa khung báo ⛔ trong tin nháp (F1); đầu phiên đọc theo bảng | XONG | Repo AG nhớ `git pull`. Đề xuất F2 đến F4 chờ Trọng. |
| 10/12 16:27 | Claude | Warren Buffett: BẢN CHÍNH giọng Ludo | ĐANG LÀM | Trọng bỏ qua nháp, chốt chạy thẳng. Nháp 48504285279 đã huỷ. Key-check 16:25: 6 key còn lượt TTS (3, 7, 8 lỗi 403; 9 trống). Run 48514656287 (commit 437675d), tự gửi Telegram. Khung dùng drafts/warren-buffett-approved (bản AG sửa 197ee0b), chưa qua bot chấm khung. |
| 10/12 18:00 | Claude | Nối highlight_bot vào máy dựng Short; sửa nhap.py; cập nhật repo AG | XONG | `"highlight": true` trong kịch bản (QUY-TRINH-CHUNG.md Bước 3). Repo AG đã kéo tới 714524c. |
| 10/12 18:00 | Claude | Bỏ câu miễn trừ khỏi mô tả YouTube 4 video tiết kiệm | XONG | update_seo thành công (run 48509265573, 48509457797, 48509652040 + s3). Caption Facebook chưa sửa được (DIEM-CAN-REVIEW E4). |
| 10/12 17:00 | Claude | Warren Buffett: chạy lại NHÁP giọng free trên khung đã sửa (A2) | HUỶ | Trọng bỏ, chạy thẳng bản chính. Run 48504285279 (commit dfb020e), 30 đến 90 phút, tự gửi Telegram. Trọng xem nháp, nhắn "duyệt nháp" thì chạy bản chính sau 15:00 ngày còn lượt (đã sửa lỗi câu ngắn A1). |
| 10/12 16:45 | Claude | Triển khai DIEM-CAN-REVIEW: A1, A3, B1, B2, B5, C7, D2 | XONG | tts_qa câu ngắn, gộp 3 câu đọc lẻ khi lệch, SEO theo từng video + thẻ 3 lớp, label_style, bỏ câu miễn trừ trong mô tả, highlight_bot dùng Gemini chung. 10 test mới đều qua. AG: `git pull` rồi đọc lại QUY-TRINH-CHUNG.md mục 4, 5. |
| 10/12 15:30 | Claude | Đồng bộ quy trình 2 AI | XONG | Tạo QUY-TRINH-CHUNG.md (nguồn luật duy nhất), sổ này, DIEM-CAN-REVIEW.md. Trọng chốt: nhãn chữ linh hoạt theo nội dung, Short dài theo khung AG, không đọc câu "không phải lời khuyên đầu tư". |
| 10/12 14:21 | AG | Warren Buffett, bản chính Gemini Ludo | LỖI | Run 48494974228 (lần lỗi thứ 3 trong ngày, sau 48478411446 và 48483952347). Câu đầu (đoạn 0) Gemini đọc thừa 133% đến 167%, tts_qa chặn đúng. Key 4 lỗi 403, key 5 và 6 hết lượt. KHÔNG chạy lại y nguyên: xem DIEM-CAN-REVIEW.md mục A1, A2. |
| 10/12 14:16 | AG | tiet-kiem-dau-tu-0912: SEO + 13 tag xanh | XONG | Video dài + 3 Short đã tải lên và hẹn giờ (Short 19:30 ngày 12, 13, 14/12). Cách xếp thẻ đang chờ Trọng chốt: DIEM-CAN-REVIEW.md mục B1. |
| 10/12 14:15 | AG | Lab hybrid: 10 mô hình kinh doanh (Penguin #9) | CHỜ TRỌNG | `~/.gemini/antigravity/scratch/trampodcast-hybrid-test/out/10-mo-hinh-haidang-whale.mp4` + `.srt`. Thư mục chưa có git. |
| 10/12 13:14 | AG | Code: gộp 3 câu/lượt TTS (dialogue.py), xoay key (podcast.py) | XONG | Commit 50efca2, 54a386d, 713eac7. Claude đã đọc diff: giữ, có 2 điểm cần lưới an toàn (DIEM-CAN-REVIEW.md mục A3, A4). |
| 10/12 12:15 | AG | Warren Buffett: sửa khung nháp + kiểu nhãn Story.tsx | CHỜ TRỌNG | Commit 197ee0b sửa drafts/warren-buffett-approved/hinh-long.json và kiểu nhãn chung. Trọng cần xem lại bản nháp trước khi chạy bản chính (mục A2). |
| 10/12 12:03 | ? | NVIDIA bản nháp giọng free | HUỶ | Trọng chê "quá tệ" 10/12, thay bằng NVIDIA v4. |
| 06/12 | Claude | Short "cha giàu cha nghèo" | CHỜ TRỌNG | Nháp `scripts/cha-giau-cha-ngheo-draft.md` chỉ nằm trên Mac của Claude, chưa commit. Trọng quyết làm tiếp hay bỏ. |
