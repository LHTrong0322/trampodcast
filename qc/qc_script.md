# Tiêu chí chấm kịch bản (QC kịch bản)

Bot chấm kịch bản (`script_review.py`) đọc mục "Ví dụ từ Trọng" bên dưới và đưa vào lời chấm.
Luật chính đã nằm sẵn trong lời chấm của bot. File này là chỗ thêm ví dụ mỗi lần Trọng chê
một kịch bản mà bot đã cho đạt (từ 8 điểm), để lần sau bot không cho đạt kiểu đó nữa.

## Luật chính (tóm tắt để đọc, bot đã có)

1. Hook 3 giây đầu có con số hoặc nghịch lý, nói rõ người xem được gì.
2. Luật giá trị: mỗi câu mang một điều mới. Câu lặp số, câu đệm, câu hỏi tu từ không trả lời thì viết lại hoặc bỏ.
3. Số liệu real time: giá, vốn hoá, báo cáo kéo trực tiếp, ghi ngày kéo, kéo lại trước khi dựng.
4. Không hô hào mua bán. Không đọc câu "không phải lời khuyên đầu tư" (màn cuối đã hiện).
5. Clone từ video khác: giữ khung và dữ kiện, nhưng góc nhìn và câu kết là của Smart Penguin (lấy từ `qc/kho_loi.md`).
6. Mỗi kịch bản riêng biệt, không bê giọng, nhân vật, khung của kịch bản cũ.

## Ví dụ từ Trọng

Mỗi dòng: đoạn bot cho đạt, vì sao Trọng chê, nên viết thế nào.

- Kịch bản Nvidia bản 2 bỏ câu "gần 6 nghìn tỷ đô tháng 10/2026" vì chỉ nhìn vốn hoá hiện tại. Sai: chưa kéo giá thật. Kéo dữ liệu mới thấy đỉnh ~5,8 nghìn tỷ và cú sập 42%, đó mới là góc thời sự. (05/12)
- NVIDIA bản 3 (nháp 10/12) mở bằng chuỗi 6 con số ($1.000, 9,6 triệu, 4,3 triệu, 5,8 nghìn tỷ, 90%, 80%) và 11 phần kể theo năm như sách. Trọng chê "quá tệ, mở đầu thiếu hấp dẫn". (10/12)
- NVIDIA v4 (viết lại 10/12) mở bằng "Ông chủ công ty từng gần 6 nghìn tỷ đô vừa nhận lương 1 đô một năm" rồi chuyện Jensen rời ghế, quay lại, +31%. Trọng chê "quá tệ, kịch bản như shit": câu Việt vụng như dịch máy, hook là chi tiết lá cải lệch khỏi câu chuyện chính, thân bài vẫn kể biên niên dày số với "Bài học thứ N" rập khuôn. Trọng chọn clone dịch 100% bản tiếng Anh gốc (mở bằng "3 người ngồi quán Denny's... giờ đáng hơn cả thị trường chứng khoán nhiều nước"). (10/12)
- Kịch bản kể chuyện tài chính không được trôi tuột như mì ăn liền: những chỗ nói về lương, tiết kiệm, đầu tư phải có bảng/chart phân tích và đoạn nghỉ ngắn để người xem suy ngẫm, đọng lại trên 20% giá trị sau khi xem xong. (08/12)
