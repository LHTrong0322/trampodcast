# Sổ tay bot cố vấn video dài (Smart Penguin Insights)

Bot cố vấn và mọi AI viết kịch bản, bảng phân cảnh video dài (Claude, Antigravity) đọc trọn file này trước khi viết.
Lệnh `long_advisor.py research` (hằng tuần) tự xem video dài thành công cùng phân khúc rồi viết lại mục 4; lệnh `measure`
(hằng ngày) đo video dài của kênh sau 48 giờ và 7 ngày rồi ghi vào `research.json`, lần research sau viết lại mục 5.
Mục 1 đến 3 là nền: mục 1, 2 chỉ sửa khi có bằng chứng mới rõ ràng; mục 3 chỉ sửa khi Trọng chốt luật mới. Không dùng dấu gạch dài.
Bản đầy đủ có nguồn: Claude Doc "Cố vấn video dài cho Smart Penguin Insights" (25/12/2026).

## 1. Thuật toán (cái máy quyết định video dài có được đẩy tiếp không)

- YouTube thử mỗi video mới với 1 nhóm người xem có khả năng thích nó, rồi mở rộng nếu họ bấm vào, xem lâu và hài lòng.
  Không có điểm chung cho cả kênh: từng video tự đứng trên phản ứng của người xem nó. Kênh nhỏ vẫn bùng nổ được nếu 1 video
  được nhóm thử đón nhận.
- Tín hiệu chính: tỷ lệ bấm (CTR: bao nhiêu người thấy ảnh bìa thì bấm), thời gian xem và giữ chân (nhất là 30 giây đầu),
  độ hài lòng (thích, chia sẻ, khảo sát sau khi xem, bấm "Không quan tâm" bị trừ nặng), người xem quay lại kênh.
- 3 cửa phân phối: Trang chủ (Browse: theo lịch sử xem, độ hài lòng gần đây, lịch đăng đều; thường là nguồn view lớn nhất),
  Đề xuất (Suggested: theo độ giống chủ đề với video đang xem, người xem quay lại: chủ đề rời rạc làm hỏng cửa này),
  Tìm kiếm (khớp tiêu đề, mô tả với từ khoá + thời gian xem của người tìm từ đó; mô tả viết cho AI của YouTube giúp cửa này).
- Thay đổi 2026: từ 24/8 view công khai tính từ khung hình đầu, nhưng giữ chân và thời gian xem trung bình vẫn tính theo
  "engaged views" (so số trước và sau ngày này thì dùng engaged views). YouTube cho thử A/B tới 3 tiêu đề và ảnh bìa, chọn bản
  có thời gian xem cao nhất. Từ 13/7: không kiếm tiền với nội dung lặp khuôn, nội dung gây khó chịu, và nhân vật AI tự nhận là
  chuyên gia người thật đưa lời khuyên tài chính. Kênh kể chuyện bằng mascot hoạt hình, KHÔNG giả làm chuyên gia người thật,
  không khuyên "bạn nên mua mã này". Từ 1/2/2027: kiếm tiền cần 8.000 giờ xem trong 365 ngày; giờ xem chủ yếu đến từ video dài.

## 2. Hành vi người xem (vì sao họ bấm, ở lại hay thoát)

- Họ bấm khi tiêu đề + ảnh bìa đặt ra 1 câu hỏi họ muốn biết đáp án: tên lớn + kết quả gây sốc + con số. "Tóm tắt X" hay
  "(bài học cuối cùng)" không cho họ lý do bấm.
- 30 giây đầu quyết định: họ kiểm tra video có đúng lời hứa của ảnh bìa không. Mở bằng bối cảnh năm tháng, giới thiệu kênh,
  hay kể dài trước khi hứa thì họ thoát. Mốc tốt: còn từ 60% người xem sau 30 giây, hook mạnh trên 65%.
- Họ ở lại khi có 1 câu hỏi lớn kéo tới cuối, các đoạn nối nhau theo nhân quả, và cứ khoảng 60 đến 90 giây lại có 1 câu nối
  (nút thắt, "nhưng...", hé chuyện sắp tới). Họ rơi dần khi video rải 3 đến 4 quyết định mỏng ngang nhau, hoặc tóm tắt thay vì kể.
- Họ xem tiếp video thứ 2 khi kênh có video cùng loại (cụm chủ đề, playlist, màn hình kết thúc trỏ đúng video cùng cụm).
- Người Việt bấm mạnh vào chủ đề chạm túi tiền của họ ngay lúc đó (giá vàng, luật đất đai, lương, kinh doanh nhỏ); số tiền
  quy về đời sống Việt (lương 12 đến 25 triệu, xe cơm, tiền nhà) chạm hơn số đô xa xôi.

## 3. Luật Trọng đã duyệt (25/12, "Áp dụng cả 9") và luật kênh

1. Hook 30 giây: mở bằng kết quả hoặc nghịch lý có con số, lời hứa ("Hết video này, bạn sẽ biết...") xong trong khoảng
   30 giây, tối đa khoảng 90 chữ trước lời hứa; không mở bằng bối cảnh năm tháng. Lời chào kênh đúng 1 câu, SAU lời hứa.
2. Một câu hỏi lớn xuyên video: 1 quyết định hoặc bí ẩn trung tâm, các đoạn nối theo nhân quả. Video danh sách (7 bí quyết,
   10 mô hình) vẫn làm được nhưng phải có câu chuyện khung chạy suốt ("hai người cùng lương 12 triệu, 15 năm sau").
3. Độ dài mục tiêu 8 đến 12 phút (khoảng 1.500 đến 2.250 chữ, giọng đọc khoảng 3,1 chữ mỗi giây). Dài hơn chỉ khi đoạn nào
   cũng có lý do giữ người xem. Video clone theo luật từng video Trọng chốt.
4. Tiêu đề: ưu tiên "tên lớn + động từ mạnh + con số", "biến X thành Y", "điều không ai kể"; hạn chế kết bằng dấu hỏi; không
   "Tóm tắt...", không "(bài học cuối cùng)". Vẫn giữ: tiêu đề ngắn ghép với chữ trên bìa thành câu đố gây tò mò (không lặp
   chữ trên bìa), đưa 2 đến 3 phương án; tiêu đề clone giữ đúng bản dịch tiêu đề gốc.
5. Cụm chủ đề: video dài xoay quanh 2 cụm đang có tín hiệu: (a) huyền thoại đầu tư và tỷ phú (Buffett, Trump...),
   (b) tiền lương và làm giàu của người trẻ Việt (bà Ba, 10 mô hình, Phúc và Minh). Mỗi video dài có Short cùng chủ đề trỏ
   sang, có playlist và màn hình kết thúc trỏ video cùng cụm. Bot gợi ý chủ đề kế tiếp, Trọng chọn.
6. Bot chấm kịch bản nháp và bảng phân cảnh trước khi gửi Trọng (cửa `long_advisor.py check`, vòng 1 `script_review.py`,
   bot `advise`). Dưới ngưỡng thì sửa rồi mới gửi. Trọng vẫn duyệt kịch bản và bảng phân cảnh như cũ.
7. Đo mỗi video dài sau 48 giờ và 7 ngày (giữ chân, % còn xem sau 30 giây, nguồn view, view mỗi ngày), tự cập nhật sổ tay,
   gửi Trọng 3 lời khuyên mỗi tuần qua Telegram.
8. Workflow `long-advisor.yml` chỉ đọc số liệu YouTube, ghi sổ tay, gửi Telegram. Không đăng, không đổi lịch, không đổi tiêu đề
   hay bìa trên kênh.
9. Mỗi video dài: bot soạn 2 đến 3 cặp tiêu đề + chữ bìa để Trọng tự bật "Thử nghiệm và so sánh" trong YouTube Studio.
Luật kênh đã có (không viết lại ở đây, đọc QUY-TRINH-CHUNG mục 3): nói thẳng con số, không giọng phòng thủ; không tóm tắt
chương, không câu "bài học cho người mới", có câu nối chuyển tiếp (21/12); bỏ mọi nguồn trong lời đọc và chữ trên hình;
mỗi phần mở bằng 1 câu tự đứng được để cắt Short (25/12); outro like + đăng ký; mô tả YouTube viết cho AI của YouTube.

## 4. Mẫu rút từ video dài thành công cùng phân khúc (bot research cập nhật)

Đợt 25/12/2026 (Claude, từ web: OutlierKit, vidIQ Research; chưa xem từng video):
- **Tên lớn + động từ mạnh + con số khủng thắng.** 10 video nhiều view nhất của Business Casual đều kiểu này: "How Rockefeller
  Built His Trillion Dollar Oil Empire" (5,6 triệu view), "How Soros Made A Billion Dollars And Almost Broke Britain" (2,9 triệu).
- **Khung tiêu đề (vidIQ, hơn 4 triệu video 2026):** "biến X thành Y" hơn 3 lần mức trung bình; "không ai biết" hơn 2,5 lần;
  "bên trong X" 2,5 lần; "đừng, đừng bao giờ" gần 2 lần; "X đã làm điều bất ngờ như thế nào" gần 2 lần; kết bằng dấu hỏi chỉ 0,82
  lần; "cách làm" không có điểm bất ngờ 1,07 lần. Tiêu đề mạnh nhất gộp 3 đến 4 khung trong 1 ý.
- **Khung 9 đến 12 phút (OutlierKit):** 0:00 đến 0:45 mở bằng kết quả, không logo; 0:45 đến 2:30 bối cảnh; 2:30 đến 5:00
  1 quyết định trung tâm (chỗ đường giữ chân giữ hoặc sập); 5:00 đến 8:00 hệ quả nối tiếp nhau; 8:00 đến 10:00 con số hậu quả;
  phút cuối 1 nguyên tắc mang về để kéo bình luận.
- **Video yếu** rải 3 đến 4 quyết định mỏng, tóm tắt thay vì kể theo chuỗi nhân quả, đặt thương hiệu trước câu chuyện, chọn
  nhân vật khán giả không biết.
- **Kênh nhỏ đi bằng đề xuất:** Business Casual và Modern MBA có view mỗi video gần bằng số người đăng ký (1,1 triệu và khoảng
  800 nghìn): người xem đến từ Trang chủ và Đề xuất, không từ người đã đăng ký.
- **Thị trường Việt:** kênh Tài chính & Kinh doanh (538 nghìn sub) có video nhiều view nhất là giải thích tin lớn đang nóng chạm
  túi tiền: luật đất đai 2024 (602 nghìn view), vì sao giá vàng tăng (559 nghìn), sụp đổ SVB (445 nghìn).

## 5. Kết quả video dài của kênh (bot measure cập nhật)

Đợt 25/12/2026 (báo cáo tuần 21/12, nhánh podcast-data insight/performance.json):
- Giữ chân ổn, ít người bấm: 10 mô hình (16,2 phút) 374 view sau 4,5 ngày, xem trung bình 27,7%; Phúc và Minh (10,4 phút)
  163 view sau 10 ngày, 40,5%; Buffett (16,6 phút) 82 view sau 6 ngày, 41,1%; Nvidia "Tóm tắt..." (11,5 phút) 29 view sau 1,5 ngày.
- Thắng: chủ đề chạm túi tiền ("kiếm tiền lúc ngủ") kéo nhiều view nhất; hook đối lập có số (bà Ba lãi 31 triệu so với kỹ sư
  20 triệu; tòa nhà mang tên Trump bán sạch 1 ngày mà không phải của Trump).
- Thua: tiêu đề không xung đột ("Tóm tắt...", "(bài học cuối cùng)"), 3 tiêu đề kết bằng dấu hỏi; hook dài (Buffett khoảng
  72 giây trước lời hứa, Gen Z khoảng 48 giây, Anthropic mở bằng "Năm 2022"); nhiều đoạn ngang nhau (Trump 13 đoạn, 7 bí quyết
  9 đoạn); dài 16 đến 22 phút với kênh 41 sub; chủ đề không nối tiếp (Short Buffett kéo 400 đến 1.100 view mỗi Short nhưng không
  có video dài Buffett kế tiếp).
- Chưa có số: CTR, % còn xem sau 30 giây, nguồn view từng video. Kết luận "lỗi ở đóng gói" đang là suy ra, bot measure xác nhận.
