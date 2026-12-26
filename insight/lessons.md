# Bài học cho video tiếp theo (cập nhật 00:29 21/12/2026)

## Bot review (5 video gần nhất từ bản chuẩn)
Điểm trung bình: Hình ảnh rõ ràng 5.4, Video ngắn 6.0, Dữ liệu đúng ý 6.7, dang_xem 6.8, Ảnh bìa 6.9, Nhịp độ 7.1, Hook 3 giây đầu 7.5, Phụ đề 7.8, Màu sắc thương hiệu 8.7
Yếu nhất (ưu tiên sửa): Hình ảnh rõ ràng, Video ngắn, Dữ liệu đúng ý

### Mẹo viết lời đọc
- Hook nên đi thẳng vào nỗi đau: 'Tại sao bạn luôn mua đúng đỉnh?' thay vì kể chuyện năm 1929 trước. Đưa kết quả Bitcoin lên đầu.
- Đoạn giữa (giây 80-100) quá giống sách giáo khoa. Hãy dùng câu hỏi: 'Ông già từ thế kỷ 19 thì giúp gì được cho túi tiền crypto của bạn?' để kéo người xem lại.
- Kết thúc cần một Call-to-action mạnh hơn: 'Mở chart BTC ra, đếm ngay đỉnh đáy và comment xem chúng ta đang ở giai đoạn nào'.
- Hook rất tốt nhưng đoạn giữa (giây 82-100) hơi bị trùng xuống do kể lể lịch sử. Nên lồng thêm câu: 'Tại sao một lý thuyết từ thời xe ngựa lại đúng với Bitcoin?' để giữ chân.
- Sử dụng nhiều hơn các từ chỉ hành động mạnh: 'thủng đáy', 'quét sạch', 'lặng lẽ rút lui' thay vì chỉ 'giá giảm', 'người bán'.
- Hook: Thay vì hỏi 'Rat race là gì', hãy bắt đầu bằng một con số gây sốc hơn như 'Bạn đang làm không công 15 ngày mỗi tháng cho ngân hàng mà không biết'.
- Độ dài: Đoạn giải thích định nghĩa (long_6 đến long_10) hơi dài dòng, có thể gộp các ý định nghĩa vào thẳng ví dụ thực tế để rút ngắn 30s, đẩy nhanh đến phần '3 lối thoát'.
- Hook: Thay vì hỏi 'Bí quyết đó là gì?', hãy dùng '3 bước để Hamilton nhìn ra cú sập mà cả thế giới ngó lơ'. Cụ thể hóa bí quyết ngay từ đầu.

### Đoạn dễ mất người xem
- [20261128-1916] Đoạn từ giây 82 đến 110 (giới thiệu Charles Dow) dễ làm người xem thoát vì cảm giác đang học lịch sử chứ không phải tìm kèo đầu tư.
- [20261128-1553] Đoạn từ giây 90 đến 105 dễ mất người xem vì giảng giải định nghĩa 3 loại xu hướng quá giống sách giáo khoa, thiếu ví dụ thực tế ngay lập tức.
- [20261128-0030] Đoạn từ giây 107 đến 143 (long_6 đến long_8) dễ mất người xem vì nặng tính lý thuyết định nghĩa và hình ảnh minh họa bắt đầu bị lặp lại, thiếu các con số nhảy liên tục như đoạn đầu.

### Việc cần sửa ở video gần nhất (phiên Claude sửa code nếu là lỗi hình ảnh)
- [20261128-1916] long_0: Chữ 'Mua đúng đỉnh...' trong thẻ quá nhỏ so với khoảng trắng. Sửa: Phóng to chữ chiếm 70% diện tích thẻ để tạo cú đập thị giác ngay giây đầu.
- [20261128-1916] long_4: KHÔNG ĐÁNG: Thẻ chỉ ghi 'Vì vậy mới có phân tích kỹ thuật' lặp lại y hệt lời đọc mà không có hình minh hoạ. Sửa: Thay bằng icon biểu đồ nến bị một đống báo chí đè lên.
- [20261128-1916] long_11: Con số '12' quá đơn điệu. Sửa: Hiệu ứng số đếm chạy từ 1 đến 12, kèm logo các công ty thời đó (GE, US Steel) để tăng tính lịch sử.
- [20261128-1916] long_18: Biểu đồ BTC quá nhỏ và mờ. Sửa: Crop sát vào đoạn giá đang chạy, dùng hiệu ứng vẽ đường line (Path property) chạy theo lời đọc.
- [20261128-1916] long_31: LỖI TRÌNH BÀY: '12%/năm' dùng dấu gạch chéo dễ bị máy ngắt dòng sai. Sửa: Viết '12% mỗi năm' hoặc để '12%' to, 'mỗi năm' nhỏ ở dưới.
- [20261128-1916] long_32: KHÔNG ĐÁNG: Thẻ trống trơn chỉ có dấu ngoặc kép. Sửa: Thêm text 'Kế hoạch > Dự báo' hoặc hình ảnh một người cắt lỗ (Stop loss) để minh hoạ ý 'biết mình sai'.
- [20261128-1916] long_35: LỖI TRÌNH BÀY: Các dòng tóm tắt xuất hiện cùng lúc làm người xem lười đọc. Sửa: Cho từng dòng hiện ra kèm tiếng 'pop' theo nhịp liệt kê.
- [20261128-1916] short0_0: Tỷ lệ 9:16 nhưng thẻ thông tin vẫn giữ nguyên layout ngang của bản 16:9. Sửa: Thiết kế lại thẻ dọc, đẩy chữ lên cao để không bị thanh công cụ TikTok che.
- [20261128-1916] NGƯỜI XEM: long_10 đến long_13: Đoạn tiểu sử Charles Dow quá dài và khô. Sửa: Cắt bớt 5s, lồng ghép hình ảnh tờ báo Wall Street Journal cũ để tăng tính kể chuyện.
- [20261128-1916] NGƯỜI XEM: long_22: 'Tích luỹ', 'Tham gia', 'Phân phối' chỉ là chữ. Sửa: Vẽ một đường giá hình sin đi qua 3 giai đoạn này, highlight vùng đang nói.
- [20261128-1916] LỖI SOÁT: long_21 thẻ bên phải ghi 'Thủy triều đổi chiều' nhưng lời đọc là 'đếm đỉnh và đáy'. Sửa: Text trên hình phải là 'Đỉnh thấp hơn + Đáy thấp hơn = Đảo chiều'.

## Số liệu thật sau khi đăng (tuần 21/12/2026)
Các Short về Warren Buffett đang kéo kênh: loạt 'Sự thật về Warren Buffett' và vài Short đơn lẻ đạt khoảng 400 đến 1.100 view, trong khi video dài chỉ 29 đến 374 view. Retention tốt nhất ở Short có câu chuyện ngắn gọn, nhưng mẫu còn ít (mỗi nhóm chỉ vài video, nhiều video mới đăng 1 ngày nên số view chưa ổn định) nên các kết luận dưới đây mang tính định hướng. Facebook Reel gần như chưa có tương tác (1 đến 8 lượt phát), chưa đủ dữ liệu để rút bài học về chủ đề.

### Bài học từ người xem thật
- Short về Buffett có hook là một nghịch lý hoặc con số cụ thể (100 đô, 12,5 xu, bằng 100 đô, float bảo hiểm) thường đạt 800 đến 1.100 view; tiêu đề chung chung kiểu 'Sự thật về Warren Buffett (P4)' không ổn định (P1 1.088 và P2 999 view, nhưng P3 chỉ 148 view). Nên đặt tiêu đề nêu rõ điều bất ngờ thay vì chỉ đánh số phần.
- Retention cao nhưng view thấp (P3 'Sự thật' giữ 82% nhưng chỉ 148 view, 17 like) cho thấy nội dung giữ chân tốt mà khâu phân phối/tiêu đề-ảnh chưa kéo được người click. Có thể thử lại cùng nội dung với tiêu đề mạnh hơn, chưa đủ dữ liệu để kết luận chắc.
- Short dài hơn 50 giây hoặc nói chuyện tiền bạc cá nhân kiểu bài giảng (2 triệu/tháng 75 giây, giữ 29,9%; 'lương tăng mà về 0 đồng' giữ 59,8%) mất người xem nhiều hơn Short Buffett 30 đến 45 giây. Nên giữ Short ở 30 đến 45 giây và vào thẳng kết quả trong 3 giây đầu.
- Video dài đang kém: Nvidia 10 phút chỉ 29 view, 'bài học cuối cùng' về Buffett 82 view (13 view/ngày), tự do tài chính 163 view. Retention của video dài khá ổn (27 đến 41%, xem trung bình 4 đến 7 phút) nên vấn đề nằm ở việc người ta không click vào, tức tiêu đề và ảnh bìa. Nên thử tiêu đề dạng nỗi đau hoặc con số gây sốc thay vì 'Tóm tắt...' hoặc 'bài học cuối cùng'.
- Dùng Short Buffett làm cửa ngõ kéo sang video dài: gắn link hoặc nhắc rõ trong Short hiệu quả nhất (như See's Candies 1.077 view, float bảo hiểm 987 view) để chuyển lượng view sang video dài cùng chủ đề, thay vì làm video dài về chủ đề chưa có tín hiệu như Nvidia.
- Facebook Reel chỉ có 0 đến 8 lượt phát mỗi video nên chưa đủ dữ liệu để đánh giá. Nên kiểm tra lại cách đăng (caption, thời điểm, có đang đăng đúng dạng Reel hay không) trước khi kết luận chủ đề nào hợp với Facebook. Lưu ý chỉ số thời gian xem trung bình trên video có 1 đến 2 lượt phát không đáng tin.

### Video hiệu quả nhất
- Sự thật về Warren Buffett (P1): 1.088 view, 29 like, giữ chân 110% (xem lặp lại), là Short tốt nhất cả về view lẫn retention
- Vì sao Warren Buffett mua See's Candies đắt gấp 3 lần? (P3): 1.077 view chỉ sau 2,3 ngày, tiêu đề nêu rõ nghịch lý 'đắt gấp 3 lần'
- Sự thật về Warren Buffett (P2): 999 view, giữ 84%, 20 like, xác nhận format series Buffett đang hoạt động
- Float bảo hiểm: vũ khí bí mật giúp Warren Buffett giàu nhanh: 987 view trong 1 ngày, nhịp tăng nhanh nhất, từ khoá 'vũ khí bí mật' có vẻ hấp dẫn (mẫu mới, cần theo dõi thêm)
- Vì sao lương tăng mà cuối tháng vẫn về 0 đồng? (P1): 909 view, 24 like, giữ 59,8%, chủ đề tài chính cá nhân đánh trúng nỗi đau, là Short ngoài Buffett tốt nhất
