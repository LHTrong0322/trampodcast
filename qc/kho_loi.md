# Kho lõi: góc nhìn của Smart Penguin

Mỗi dòng là MỘT quan điểm của Trọng, viết bằng chữ của Trọng. Biên kịch (Claude) chỉ được lấy góc nhìn của kênh từ đây,
không tự nghĩ ra quan điểm rồi gán cho kênh.

Cách dùng khi viết kịch bản (cả clone dịch 100% lẫn học khung):
- Chọn 1 dòng hợp nhất làm góc nhìn của video. Câu kết nói đúng ý dòng đó, giữ chữ của Trọng.
- Không dòng nào hợp thì ghi "Lõi đề xuất: ..." trong nháp để Trọng chốt. Trọng duyệt thì thêm dòng đó vào đây.

## Các dòng lõi

- Tiết kiệm chỉ giúp bạn sống sót qua biến cố; chỉ khi giữ quỹ dự phòng làm nền và học đầu tư đều đặn, đồng tiền mới thật sự làm việc cho bạn. (07/12/2026)

## 29/12 video kinh tế VN (khung thật, run 52479269134)
- Phụ đề né sợi dây (mũi tên không đầu ở đáy khung) nên bị đẩy lên đè ngang thân nhân vật: đã sửa gốc ở `short_cut.overlay_boxes` (nét không đầu không tính là vật cần né), test `tests/test_board_subtitles.py`.
- Hai cụm phụ đề in chồng nhau ("ngGiá cả leo thangng.") khi mốc câu sau bắt đầu trước khi câu trước hết: đã sửa gốc ở `short_cut.long_sub_ass` (cụm trước tắt trước khi cụm sau hiện), có test.
- Cảnh riêng cho câu 3 chữ ("Du lịch bùng nổ.") cắt trễ, chớp 0,6 giây sau khi đã đọc xong. Chưa tìm ra gốc (không đọc được log khớp mốc). Cách tránh: câu rất ngắn thì gộp vào cảnh trước, neo chip bằng `at`. Các câu ngắn khác (câu hỏi Cánh cụt, "Không phải vậy.") vẫn khớp, nên chưa chặn bằng code.
