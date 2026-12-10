# DIEM-CAN-REVIEW.md: điểm tệ / chưa tốt, chờ Trọng review trước khi sửa

Lập 10/12/2026 sau khi Claude đối chiếu code thật với bàn giao của Antigravity. Trọng review và chốt cùng ngày.
Luật: mục nào chưa có quyết định ở cột "Trọng chốt" thì KHÔNG AI được sửa. Mục mới thêm vào cuối nhóm.

## A. Gấp: đang làm hỏng việc hoặc đốt lượt

| # | Vấn đề | Đã làm | Trọng chốt |
|---|---|---|---|
| A1 | Bản chính Buffett lỗi 3 lần, đốt key. Gốc: câu 63 "Warren gật đầu." chỉ 3 chữ, Whisper nghe "Warren" thành "oa ren" nên bị tính đọc thừa 133%. Giọng không sai, máy kiểm quá khắt khe. | Sửa `tts_qa.py`: câu từ 5 chữ trở xuống so theo mặt chữ (5 test). Chạy bản chính lại sau 15:00 ngày mới, sau khi Trọng xem nháp (A2). | Triển khai 10/12 |
| A2 | Khung nháp Buffett bị sửa sau khi gửi nháp (commit 197ee0b) rồi chạy thẳng bản chính | Chạy lại NHÁP giọng free trên đúng khung đã sửa để Trọng xem. Duyệt nháp rồi mới chạy bản chính. | Triển khai 10/12 |
| A3 | Gộp 3 câu: Whisper không khớp số chữ thì máy chia theo tỉ lệ ký tự, có thể cắt ngang chữ | `dialogue.py`: cụm không khớp thì đọc lẻ từng câu (2 test) | Triển khai 10/12 |
| A4 | Sửa 1 câu trong cụm thì cả cụm đọc lại | Giữ nguyên, chỉ ghi chú khi ước lượt | Triển khai 10/12 (chấp nhận) |

## B. Chất lượng kênh

| # | Vấn đề | Đã làm | Trọng chốt |
|---|---|---|---|
| B1 | Thẻ: 13 tag cố định cho mọi video, không có thẻ riêng theo chủ đề. Phát hiện thêm: `publish_plan.py` viết CỨNG mô tả và hashtag của video tiết kiệm cho MỌI video. | Thẻ 3 lớp (`seo_tags` riêng đứng đầu + 13 tag xanh; thẻ dưới 60 điểm vẫn bị loại ở mọi lớp theo luật 07/12), mô tả lấy từ kịch bản từng video (`seo_description`, `seo_takeaways`, `hashtags`), template có thêm các trường này (3 test). | Triển khai 10/12 |
| B2 | Kiểu nhãn chữ bị cứng 1 kiểu nền tối | Trường `label_style` (`clean` mặc định / `sticker` kiểu Lóng), từng nhãn tự chọn được. Đã dựng thử ảnh tĩnh cả 2 kiểu. "Vibe OG" là câu chữ, không phải khung. | Linh hoạt, font sạch đẹp (10/12) |
| B3 | Lab hybrid dùng 1 nhân vật + phông lặp | Giữ làm lab (QUY-TRINH-CHUNG.md mục 7) | Giữ làm lab |
| B4 | Lab hybrid có `ai_video.py` gọi fal.ai / Veo (tốn tiền) | Cấm chạy khi Trọng chưa OK ngân sách (mục 7) | Giữ luật cấm |
| B5 | Câu "không phải lời khuyên đầu tư" trong mô tả YouTube | Bỏ khỏi `publish_plan.py`, `insight_publish.py`, bỏ nhắc trong `compliance.py`. Video tiết kiệm đã hẹn giờ vẫn còn câu cũ: sửa trên YouTube cần lệnh `update_seo`, chờ Trọng OK. | Bỏ (10/12) |

## C. Phối hợp, quy trình

| # | Vấn đề | Đã làm | Trọng chốt |
|---|---|---|---|
| C1 | Hai bản repo, không biết bên kia làm gì | QUY-TRINH-CHUNG.md + PHOI-HOP.md | Đã làm 10/12 |
| C2 | Commit đều ký "Trong" | Tiền tố `[Claude]` / `[AG]` | Đã làm 10/12 |
| C3 | Sửa `podcast.py` (vùng đỏ) không báo rủi ro | Giữ thay đổi 54a386d (nhỏ, đúng). Luật vùng đỏ mục 2.6. | Giữ |
| C4 | Bàn giao không cập nhật kết quả thật | Trạng thái chỉ ghi ở PHOI-HOP.md | Đã làm 10/12 |
| C5 | Lab hybrid không có git | | Đang thử nghiệm, giữ nguyên |
| C6 | Lint/bot chấm có thể còn ép Short 20 đến 50 giây | | Đang thử nghiệm, giữ nguyên |
| C7 | `highlight_bot.py` gắn key vào đường link, model viết cứng, chưa nối workflow | Đổi sang bộ Gemini chung. Thiết kế lại: chọn theo CÂU đã duyệt thay vì theo giây, nối vào `render_shorts` qua `"highlight": true`, bản chính dùng đúng Short của nháp (8 test). | Triển khai 10/12 |
| C8 | Bàn giao của AG ghi Buffett "cần theo dõi" dù đã lỗi | Trạng thái chỉ ghi ở PHOI-HOP.md | Đã làm 10/12 |

## D. Claude tự nhận

| # | Vấn đề | Đã làm | Trọng chốt |
|---|---|---|---|
| D1 | Luật để trong file chưa commit và bộ nhớ riêng | Chuyển hết vào QUY-TRINH-CHUNG.md | Đã làm 10/12 |
| D2 | `tts_qa` chặn câu đọc thừa nhưng không có lối thoát | Sửa gốc ở A1; lỗi cuối giờ in nguyên câu bị lỗi để biết sửa chữ nào (`insight_lab.py`, chỉ đổi dòng báo lỗi) | Triển khai 10/12 |
| D3 | Claude hay hết lượt giữa chừng | Mục 9 QUY-TRINH-CHUNG.md: AI kia tiếp quản | Đã làm 10/12 |

## E. Còn mở (mới phát hiện, CHƯA sửa)

| # | Vấn đề | Đề xuất | Trọng chốt |
|---|---|---|---|
| E1 | 7 test cũ đã hỏng từ trước 10/12 (kiểm lại trên commit c296e0f): 3 ở `test_dialogue.py`, 2 ở `test_news_dialogue.py`, 1 ở `test_render_timeline.py`, 1 ở `test_story_auto.py` | Soát lại khi rảnh: sửa test hoặc bỏ test của khuôn cũ | |
| E2 | `build_chapters` trong publish_plan ước mốc chương theo số ký tự, có thể lệch vài giây | Lấy mốc thật từ Whisper của bản chính khi có | |
| E3 | Lưu nháp short xoá mất khung video dài; thêm trường SEO sau nháp làm mất khung | ĐÃ SỬA 10/12 trong `nhap.py` (test kèm) | Triển khai 10/12 |
| E4 | Caption Facebook của 3 Short tiết kiệm vẫn còn câu miễn trừ (Reel đã hẹn giờ; code chưa có lệnh sửa caption Facebook) | Thêm chế độ sửa caption Facebook vào `social_schedule.py`, hoặc Trọng sửa tay trong Meta Business Suite | |
| A3b | AG phản biện: cụm 3 câu nghe lệch số chữ thì đọc lẻ cả 3 (tốn 1 + 3 = 4 lượt) | ĐÃ SỬA 10/12: cắt theo khoảng lặng giữa câu, Whisper nghe lại TỪNG đoạn, chỉ câu lỗi mới đọc lẻ (thường 1 lượt, tệ nhất 2) | Triển khai 10/12 |
| F1 | NVIDIA nháp 10/12: bot chấm khung vòng đầu 5,2/10, 121/129 câu dưới 8, vòng sửa lỗi vì Claude hết lượt, vậy mà tin nháp vẫn như thường | ĐÃ SỬA: cửa khung (`story_review.gate`), tin Telegram mở đầu ⛔ KHUNG CHƯA ĐẠT + lý do | Triển khai 10/12 |
| F2 | Điểm khung vòng đầu thấp (5,2/10) trùng lúc rút gọn 80% danh mục đồ nghề trong lời đạo diễn (9/12) và lúc đạo diễn chạy bằng GPT thay Claude | Đề xuất: đo lại 1 nháp với danh mục đầy đủ, so điểm vòng đầu; nếu cao hơn thì lọc danh mục theo CẢNH (từng phần) thay vì cắt cứng 80% | |
| F3 | Hết lượt Claude giữa lúc chấm/sửa khung thì dừng luôn | Đề xuất: không chạy nháp video dài khi Claude còn dưới 1 giờ lượt (preflight), hoặc chuyển cả đạo diễn + chấm sang Gemini Vision cùng lúc | |
| F4 | 30 ảnh lặp quá 3 lần (NVIDIA) | Đề xuất: đạo diễn nhận danh sách món đã dùng đủ 3 lần để tránh ngay lúc chọn, thay vì chỉ chấm sau | |
| F5 | Từ 08/12, gần như MỌI lần dựng đạo diễn hình đều chạy bằng GPT: Claude trên GitHub báo hết lượt tuần/5 giờ, hoặc lỗi "Argument list too long". Lần Claude tự đạo diễn (07/12, run 47774280897): vòng đầu 7,0/10, còn 2 câu dưới 7. Lần GPT đạo diễn: 4,7 đến 5,3/10, 140 đến 200 câu dưới chuẩn | ĐÃ SỬA lỗi dòng lệnh (gửi lời qua stdin, 10/12). Còn lượt Claude: Trọng chốt dành lượt cho bot dựng (tách tài khoản/gói, hoặc chỉ dựng nháp khi Claude còn lượt) | |
