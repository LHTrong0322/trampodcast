# Tiêu chí chấm hình (QC khung hình)

Bot chấm khung (`story_review.py`) đọc mục "Ví dụ từ Trọng" bên dưới và đưa vào lời chấm.
Luật chính đã nằm sẵn trong lời chấm của bot. File này là chỗ Trọng (hoặc Claude) thêm ví dụ mỗi lần Trọng chê
một khung mà bot đã cho đạt, để lần sau bot không cho đạt kiểu đó nữa.

## Luật chính (tóm tắt để đọc, bot đã có)

1. Hình minh hoạ ĐÚNG nghĩa câu đang đọc: có đúng người, vật, logo được nhắc.
2. Câu có con số thì khung phải hiện con số đó, kèm một hình minh hoạ đúng nghĩa. Số trống trơn là tệ.
3. Không khung nhạt: hơn nửa khung là nền trắng, chỉ một dòng chữ lơ lửng.
4. Biểu cảm nhân vật khớp nghĩa câu (tin xấu không cười, tin tốt không khóc).
5. Hình không kể lại ý câu trước.
6. Câu "Tóm lại" phải có bảng liệt kê đủ các ý.
7. Không lặp vài phông quen ở hai video công khai liền nhau. Mỗi video vẽ thêm vài phông, món mới hợp nội dung.
8. Chỉ vẽ món hợp chủ đề kênh (crypto, tiền, vĩ mô, bài học đầu tư).

## Ví dụ từ Trọng

Mỗi dòng: câu đang đọc, hình bot đã làm, vì sao sai, nên làm gì.

- Câu nói về vợ cụ Buffett, hình là một trái tim. Sai: thiếu đúng người được nhắc. Phải có nhân vật bà vợ (vẽ thêm nếu thiếu). (04/12)
- Câu nhắc S&P 500 nhưng khung không có logo S&P 500. Sai: thiếu logo thật. Phải có logo. (04/12)
- Khung bảng trắng chỉ một con số, không nhân vật, không đạo cụ. Sai: khung nhạt. Thay bằng cảnh có nhân vật cùng logo thật. (05/12, Buffett lần 6)
- Hình và chữ không liên quan nhau ở bản Buffett khuôn đối thoại ("quá tệ"). Tắt tiếng mà không hiểu câu đang nói gì thì không đạt. (03/12)
- Cảnh dựng phải khớp đúng kịch bản, bối cảnh và nhân vật (không lấy phông phố ngân hàng hay sảnh sang cho cảnh xóm quê, nhà trọ; không lấy tạo hình FOMO làm CEO Minh). Phải gắn nhãn tên rõ ràng để người xem nhận biết nhân vật nào tên gì. (08/12)
- Đoạn phân tích tài chính, tiền lương, đầu tư phải dựng chart hoặc kẻ bảng rõ ràng (kiểu giáo viên đứng bảng giảng bài), hiện text cần thiết để người xem đọng lại kiến thức. (08/12)
- Chống lặp ảnh: 1 ảnh (phông, đạo cụ hay tư thế nhân vật) lặp lại tối đa 3 lần trong cả video; hình phải liên quan sát kịch bản và liên tục. (08/12)
- Nhân vật ngoài luồng: Cấm cho nhân vật không liên quan kịch bản (như fomo/*) xuất hiện (trừ mascot thương hiệu penguin/* và cụ Buffett buffett/* khi nói về tư duy đầu tư). Chỉ hiện nhãn tên gọn sạch ở gần sát đầu nhân vật khi có từ 2 người đứng cạnh nhau để dễ phân biệt. (08/12)
- Chữ thẳng: Tuyệt đối không dựng chữ nghiêng cho nhãn chữ hay bảng tên, luôn để thẳng 0 độ cho sạch và dễ đọc. (09/12)
- Khớp phông đời thực: Cảnh đời thực (phòng trọ, nhà cửa, đường phố, bàn ăn) tuyệt đối không dùng phông biểu đồ xanh trừu tượng; chỉ dùng phông biểu đồ/bảng cho cảnh phân tích số liệu. (09/12)
- Cấm cảnh trống trơn: Không bao giờ để khung hình chỉ có nền xanh studio và một dòng nhãn lơ lửng (như "Phi vụ đầu đời") mà không có nhân vật hay đạo cụ minh hoạ. (09/12)
- NVIDIA nháp 10/12 ("cảnh dựng nhiều đoạn chưa liên quan tới nội dung", "mở đầu thiếu hấp dẫn"): mở bằng bảng trắng, logo NVDA đứng một mình, mascot vẫy tay; quán Denny's không có 3 kỹ sư; 1 nhãn "Jensen Huang" cho 3 nhân vật; 30 ảnh lặp quá 3 lần. Khung mở đầu phải có nhân vật đang hành động + đạo cụ đúng + số to; mỗi câu có ít nhất 2 trong 3 thứ AI / CÁI GÌ / Ở ĐÂU của câu. (10/12)
- Mở đầu phải tươi mới: Đoạn mở đầu không dùng lại phông cũ hay cảnh quen thuộc của các video trước (như phòng trade tối), phải dựng cảnh mới sát kịch bản để giữ chân người xem. (09/12)
