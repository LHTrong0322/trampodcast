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

Đợt 25/12/2026 (Claude, từ vidIQ: tiêu đề, độ dài, lượt xem, mức vượt trội so với kênh; chưa xem từng cảnh):
- **Câu hỏi có đáp án ở cuối:** "Độ giàu của MrBeast cỡ nào? cỡ này đây" (Yêu Truyện Game, 1 phút 29, 176 nghìn view
  trong 1 ngày); "How Long Does It Take to Double Your Money?" (Ritika Sharma, 21 giây, 860 nghìn, gấp 378 lần kênh).
- **Đối đầu, trước và sau:** "Rich Kid vs Poor Kid. Nobody Expected The End" (The Small Switch, 37 giây, 4,9 triệu);
  "Job vs Business: Who Actually Builds Real Wealth?" (Social Veil, kênh 1 nghìn sub, 40 giây, 645 nghìn).
- **Gọi thẳng người xem:** "How You Started a Pool Business With One Green Pool" (Money Theory, 1 phút 15, 1,1 triệu);
  "Save $1 a Day, Get $30,000 in a Year?" (polymathematic, 2 phút 58, 2 triệu).
- **Độ dài 2 nhóm:** 1 ý, 1 con số: 20 đến 45 giây. Trọn câu chuyện có lời hứa ngay câu đầu: 75 giây đến 3 phút.
- **Mốc chuẩn:** ở lại sau giây đầu 70 đến 79% là ổn, từ 80% là tốt; Short dưới 35 giây xem trung bình 80 đến 90%,
  trên 100% là có người xem lại; Short từ 60 giây xem 60 đến 75% là ổn; đổi hình hoặc nhịp mỗi 2 đến 4 giây.

## 5. Kết quả Short của kênh (bot measure cập nhật)

Đợt 25/12/2026 (YouTube Studio 20/11 đến 24/12, Short Buffett):
- Thắng: "Bữa sáng 3,17 đô" (52 giây, mở bằng nghịch lý có con số, xem trung bình 108%, có người xem lại);
  "Không hề chỉ ngồi yên" (39 giây, mở bằng câu phản bác niềm tin phổ biến, xem 87%).
- Yếu: "Mua đắt gấp 3" mở bằng "Đúng lúc đó, một luật sư..."; "Cỗ máy float" mở bằng "Nhưng..." trên slide chữ trắng;
  "Mối hận 12,5 xu" (53 giây) và "Coca và Dexter" (45 giây) mất nửa người xem ở phần giữa.
- Cả kênh: chỉ 34 đến 45% người xem ở lại sau giây đầu. Đây là chỗ cần sửa nhất.
