# Sổ tay bot cố vấn Short (Smart Penguin Insights)

Bot cố vấn đọc trọn file này trước mỗi lần chọn đoạn. Lệnh `short_advisor.py research` (hằng tuần) tự xem Short thành công
cùng phân khúc rồi viết lại mục 4 và 5; lệnh `measure` (hằng ngày) ghi kết quả Short của kênh vào mục 5.
Mục 1 đến 3 là nền, chỉ sửa khi có bằng chứng mới rõ ràng. Không dùng dấu gạch dài.

## 1. Thuật toán (cái máy quyết định Short có được đẩy tiếp không)

- **YouTube Shorts:** mỗi Short được thử với 1 nhóm nhỏ trong feed trước. Tín hiệu đầu tiên là tỷ lệ chọn xem so với vuốt đi
  (quyết định trong khoảng 2 giây đầu), rồi % xem trung bình, lượt xem lại (vòng lặp), thích, chia sẻ, bình luận, đăng ký.
  Nhóm thử phản hồi tốt thì Short được đẩy sang nhóm lớn hơn; phản hồi kém thì dừng. Vì vậy kênh nhỏ vẫn bùng nổ được:
  số sub không quyết định, 2 giây đầu quyết định. Lượt xem công khai tính cả lượt mở 1 khung hình; "lượt xem thật"
  (engaged views) mới là số dùng để so. Tiêu đề, mô tả, thẻ giúp YouTube hiểu chủ đề và giúp Short lên tìm kiếm,
  ít tác động trong feed. Related video kéo người xem từ Short sang video dài. Kênh đăng đều nhiều Short thường tăng dần.
- **TikTok:** cũng thử từng đợt. Tín hiệu mạnh: xem hết, xem lại, chia sẻ, lưu, bình luận, theo dõi. Caption và chữ trên
  hình được TikTok đọc cho tìm kiếm trong app, nên chữ trên khung nên có từ khoá chủ đề. Link trong caption bị hạn chế.
- **Facebook Reels:** ưu tiên thời gian xem, xem hết, chia sẻ qua tin nhắn; hạ điểm video đăng lại có logo nền tảng khác.
- **Chung:** hơn 95% Short được xem trên điện thoại, nhiều người tắt tiếng, nên phụ đề to và chữ trên khung phải tự kể được.

## 2. Hành vi người xem (vì sao họ dừng lại hay vuốt đi)

- Quyết định trong 1 đến 2 giây, dựa vào câu đầu + hình đầu. Câu cần ngữ cảnh ("Nhưng...", "Đúng lúc đó...") làm họ
  vuốt đi vì không biết đang nói chuyện gì.
- Họ dừng lại khi có khoảng trống tò mò: một câu hỏi họ muốn biết đáp án, một con số ngược đời, một cuộc đối đầu họ tự
  chọn phe, hoặc câu nói thẳng tới họ ("bạn").
- Họ ở lại khi cứ vài giây có nhịp mới (cảnh mới, con số mới, chi tiết bất ngờ) và đáp án nằm ở cuối.
- Họ xem lại khi câu cuối nối được về câu đầu, hoặc khi cú chốt đủ bất ngờ để muốn nghe lại.
- Gen Z Việt: số tiền quy về đời sống của họ (lương 10 đến 20 triệu, 1 ly cà phê, tiền nhà) chạm hơn số đô xa xôi.

## 3. Luật Trọng đã duyệt (25/12) và luật kênh

1. Hình lấp đầy khung dọc (bố cục fill). 2. Câu chốt gây sốc có thể lên 2 giây đầu (cold_open). 3. Phụ đề to, cao, tô
màu con số. 4. Mỗi đoạn qua đủ 5 câu hỏi (câu đầu tự đứng; có con số, nghịch lý hoặc câu hỏi; đủ mở, giữa, chốt; hình 2
giây đầu có nhân vật; người mới hiểu). 5. Kịch bản video dài cài sẵn câu mở cho từng phần. 6. Đo lại sau 48 giờ.
Luật kênh: chất lượng hơn số lượng (thường 4 đến 6 Short mỗi video dài); Short cắt từ chính video dài, giữ giọng gốc;
không dừng giữa ý; chỉ dừng ở chỗ gay cấn khi Short sau là phần tiếp; tiêu đề ngắn, ghép với bìa để gây tò mò; không trích nguồn.
Hiển thị thật trên điện thoại (Trọng 26/12): giao diện app che đỉnh khung (đến khoảng 170/1920), đáy (từ khoảng 1490: tên kênh,
chú thích, nhạc, thanh điều hướng) và cột nút bên phải (x từ 930). Phụ đề, logo, nhãn phần, dòng xem phần sau nằm ngoài các
vùng đó. Ảnh bìa chỉ hiện ở lưới kênh, kệ Shorts, tìm kiếm: TikTok cắt 3:4, Facebook 4:5, tìm kiếm cắt vuông, nên chữ bìa ngắn
(dòng trắng dưới 22 ký tự, dòng vàng dưới 20, nhãn đỏ dưới 16) và nằm trọn ô vuông giữa. Mỗi Short, mỗi bìa được xem thử trên
khung điện thoại (phone_preview.py) trước khi gửi Trọng.

## 4. Mẫu rút từ Short thành công cùng phân khúc (bot research cập nhật)

Cập nhật 20/01/2027 từ phân tích 6 Short tài chính/kể chuyện (6 triệu đến 19 triệu view):

*   Nguyên tắc 1: Hook thị giác bằng kết quả nghịch lý hoặc con số sốc. Đưa ngay cảnh kết quả lên đầu để kích thích tò mò. Ví dụ: Cảnh cầm bạc lấy từ rác (Open Pot 2D, 7.3M view) hoặc xe hàng bán lúc nửa đêm (Rupaiya Tales, 6.6M view). Áp dụng: Đưa cảnh chim cánh cụt nhận túi tiền lớn hoặc bảng lương gây sốc lên 2 giây đầu.
*   Nguyên tắc 2: Cấu trúc so sánh nhị phân hoặc chọn phe. Chia đôi thế giới thành hai lựa chọn đối lập để người xem tự thấy mình trong đó. Ví dụ: "Job vs Business" (ThoughtShine, 19.5M view). Áp dụng: Cắt đoạn đối thoại giữa một con chim cánh cụt tiết kiệm cực đoan và một con đầu tư mạo hiểm.
*   Nguyên tắc 3: Nhịp dựng dồn dập (1 đến 2 giây/cảnh). Không để một khung hình tĩnh quá lâu, phải dùng đồ họa, biểu đồ hoặc zoom in/out liên tục. Ví dụ: CA Sakchi Jain (13.6M view) đổi cảnh và hiện icon app liên tục. Áp dụng: Khi chim cánh cụt giải thích khái niệm tài chính, phải hiện icon tiền, mũi tên, bảng biểu chạy theo lời nói.
*   Nguyên tắc 4: Xác thực bằng clip thực tế hoặc bảng tính chi tiết ở cuối. Để tăng uy tín cho hoạt hình, hãy chèn bằng chứng thực tế. Ví dụ: Chèn clip thật người lái tàu (Animated Aryu, 10.3M view) hoặc bảng tính lợi nhuận chi tiết (Open Pot 2D). Áp dụng: Cuối Short về cổ phiếu, hãy chèn một bảng thống kê thật của thị trường Việt Nam.
*   Nguyên tắc 5: Đánh vào tâm lý FOMO và giá trị tình bạn/gia đình. Lời dẫn thường bắt đầu bằng "Tưởng tượng nếu bạn..." hoặc "Gửi cái này cho bạn thân". Ví dụ: Fintech Neeraj (8.8M view). Áp dụng: Sử dụng lời thoại "Nếu bạn và bạn thân cùng đầu tư 10 triệu..." để tăng lượt chia sẻ.

## 5. Kết quả Short của kênh (bot measure cập nhật)

Dữ liệu đo lường đến ngày 20/01/2027:

*   Trạng thái: 7 Short đầu tiên do bot cắt (advisor_cut: true) từ bộ Anthropic và bà Ba hiện đang trong giai đoạn đo lường 48 giờ. Chưa có số liệu cụ thể về tỷ lệ giữ chân (stay) và xem trung bình (avg_pct).
*   Đối soát dữ liệu cũ: Các Short trước khi có bot chỉ đạt 34% đến 45% người xem ở lại sau giây đầu. Đây là mức báo động đỏ (dưới chuẩn 70% của các kênh triệu view).
*   Bài học rút ra từ giai đoạn chuyển giao:
    1. Lỗi nặng nhất là Hook quá chậm, lời dẫn mang tính dẫn nhập ("Chào các bạn", "Hôm nay chúng ta nói về...") khiến người xem vuốt đi ngay lập tức. Cần sửa ngay theo nguyên tắc 1 của mục 4.
    2. Hình ảnh hoạt hình nếu để khung hình tĩnh quá 3 giây sẽ bị thuật toán đánh giá là nội dung chất lượng thấp. Phải ép nhịp dựng xuống dưới 2 giây/cảnh.
    3. Thiếu tiêu đề cố định trên khung hình làm giảm tỷ lệ click từ kệ Shorts. Cần áp dụng tiêu đề nền vàng chữ đen cố định ở đỉnh khung hình như mẫu thành công của Animated Aryu.
