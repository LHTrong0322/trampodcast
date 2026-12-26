# Sổ tay bot cố vấn video dài (Smart Penguin Insights)

Bot cố vấn và mọi AI viết kịch bản, bảng phân cảnh video dài (Claude, Antigravity) đọc trọn file này trước khi viết.
Lệnh `long_advisor.py research` (hằng tuần) tự xem video dài thành công cùng phân khúc rồi viết lại mục 4; lệnh `measure`
(hằng ngày) chỉ đo video dài LÀM THEO BÀI HỌC (danh sách `theo-doi.json`) sau 48 giờ và 7 ngày rồi ghi vào `research.json`,
lần research sau viết lại mục 5. Trọng 26/12: không chấm, không rút bài học từ video dài cũ của kênh (chưa có data thật kiểm chứng).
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
   gửi Trọng 3 lời khuyên mỗi tuần qua Telegram. Trọng 26/12: chỉ đo video dài LÀM THEO BÀI HỌC (danh sách theo dõi), không
   chấm video cũ; chờ video đầu tiên có số liệu rồi mới cải tiến theo số liệu đó.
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

Đợt 26/12/2026 (máy xem TRỌN 10 video dài thành công, ghi chép từng video ở `scripts/long-advisor/study/`): Atlas Napkin
"Warren Buffett: The Full Life Story" (kênh 5 nghìn sub, 683 nghìn view, 12,5 phút), Học viện Bò và Gấu "Vingroup" (483 nghìn,
12,4 phút), Chú Béo Tài Chính "Kinh doanh nhỏ vs đi làm" (157 nghìn, 13,3 phút), StreamFlix "How Rich Is MrBeast" (3,15 triệu),
Big Company "Chick-fil-A" (614 nghìn), Quiet Ledger "POV: Richer Than All Your Friends" (366 nghìn), cùng Steve Jobs, Trump,
Gen Z Trung Quốc, lịch sử Buffett 13 phút.

**Kể chuyện**
- **Mở bằng nghịch lý có số ngay giây đầu, lời hứa xong trước giây 45.** Bò và Gấu hứa ở giây 16, MrBeast giây 11, Chick-fil-A
  giây 36, Atlas Napkin giây 44. Lời hứa có thể là 1 câu hỏi lớn ("Vậy làm thế nào một cậu bé giao báo nhút nhát biến 100 đô
  thành 150 tỷ đô?"). Lời chào kênh đặt sau lời hứa, 1 câu, hoặc bỏ hẳn (Atlas Napkin, Chick-fil-A không chào).
- **1 câu hỏi lớn kéo suốt video**, kể theo dòng thời gian, không chen đoạn danh sách lạc chuyện ("3 sự thật", "tóm lại").
- **Mạch 6 đến 8 nhịp:** nghịch lý, xuất thân, quyết định đầu, CÚ NGÃ (Vinsmart bị khai tử, nhà hàng cháy, Buffett mua
  Berkshire vì tự ái), thay đổi tư duy, cao trào con số, kết. Video nào cũng có cú ngã thật trước khi thắng.
- **Câu nối đầu mỗi nhịp:** "Nhưng trong thách thức lại xuất hiện cơ hội", "However, good times do not last forever",
  "Nhưng đây mới là phần kỳ lạ", "Everything was about to change with just one single video".
- **Kết vòng về hook:** chốt bằng con số so sánh (1.000 đô vào Berkshire thành khoảng 55 triệu đô; biểu đồ lãi kép theo tuổi),
  quay lại hình ảnh mở đầu (bữa sáng McDonald's, ông bán bánh mì đầu hẻm), rồi 1 câu hỏi bình luận cụ thể hỏi trải nghiệm thật
  ("Các bác đã dùng bao nhiêu sản phẩm của Vin rồi?").
- **Thoại chen (7/10 video có):** nhân vật phụ hỏi ngây ngô hoặc phản biện cứ 45 đến 120 giây, nhân vật chính đáp 1 câu gọn.
  Dùng để giải thích thuật ngữ và đổi nhịp: "Anh trừ thuế cả chiếc xe đạp sao?" "Đó là chi phí kinh doanh."; "Mọi người đang
  bán tháo kìa!" "Vậy thì tôi mua."; Bò: "Bán mì bên bển lãi to vậy sao?". Kênh mình: chim cánh cụt ngây thơ hỏi, chim cánh cụt
  chuyên gia đáp, ghi vào `voice_lines` giọng riêng.

**Dựng hình**
- **Đổi cảnh mỗi 2 đến 4 giây** (Bò và Gấu, MrBeast, Trump 2 giây; Atlas Napkin, Chick-fil-A 3 giây; chậm nhất Chú Béo 10
  giây). Đổi = cảnh mới, zoom vào biểu cảm, pan ngang theo dòng thời gian, hoặc nhãn bật lên.
- **Con số hiện thành nhãn đúng lúc đọc, kèm tiếng "ting"** (Atlas Napkin, Chú Béo, Chick-fil-A): năm, số tiền, tên công ty
  thành nhãn chữ to cạnh nhân vật, người xem không phải nhớ số bằng tai.
- **Tiền thành hình:** chồng xu cao dần, tiền bay, cột biểu đồ mọc lên, đua tài sản; đổi ra thứ đời thường (bao nhiêu bát phở,
  bao nhiêu chiếc Porsche). Xanh cho lời, đỏ cho lỗ.
- **Vật biểu tượng lặp lại:** tờ giấy ăn ghi kế hoạch, ly nước lọc, chiếc xe cũ của Buffett; nhân vật đổi phụ kiện theo thời
  gian (lúc nghèo túi vải, lúc giàu kính râm).
- **Nhạc đổi theo cảm xúc:** trầm ở cú ngã, nhanh ở đoạn thắng; tiếng lửa, lật giấy, máy tính tiền ở đúng câu.

**Viết kịch bản**
- **Câu ngắn, động từ mạnh, 145 đến 185 chữ mỗi phút.** Mỗi đoạn lý thuyết gắn 1 ví dụ đời thường (licensing giải thích qua
  McDonald's, "tích hợp dọc" qua hệ sinh thái Vin, tài sản qua tiệm sửa xe).
- **Số liệu luôn kèm phép so sánh** (1 cửa hàng Chick-fil-A bằng 3 hãng khác cộng lại; MrBeast kiếm ít hơn bạn lúc đầu).
- **Dài 12 đến 14 phút** là nhóm đông nhất (6/10). Video 18 đến 22 phút vẫn thắng khi là câu chuyện đời người liền mạch có
  nhân vật đối thoại (POV Quiet Ledger, Chick-fil-A).
- **Tiêu đề:** đối lập cực đoan ("tỷ phú tiết kiệm nhất thế giới"), "Tại sao A không làm B giàu", "Sự thật về tài sản của X",
  "Làm đúng mọi thứ nhưng vẫn thất bại", "POV: trạng thái mong ước + tương phản".

**Hậu kỳ (26/12, máy đọc tiêu đề, bìa, mô tả, thẻ, bình luận, giờ đăng và 30 giây cuối của 10 video trên,
ghi chép ở `scripts/long-advisor/postprod/`)**
- **Tiêu đề ngắn:** 8/10 dưới 60 ký tự, ngắn nhất 29 ("How Rich Is MrBeast Actually?", 3,15 triệu view). Khung thắng: "Tại sao
  A không làm B giàu", "Người xây X: đế chế 26 tỷ đô", "Toàn bộ lịch sử X trong 13 phút", "X: trọn đời tỷ phú tiết kiệm nhất".
- **Bìa ít chữ:** 0 đến 6 chữ, thường 1 đến 4. Nổi nhất là 1 con số hoặc mốc năm ("$5.5 BILLION", "WARREN BUFFETT 1930, 2026",
  "$7B, $800B, $???" đặt trên đầu Trump, Musk, MrBeast). Nhân vật chính to, nhìn thẳng người xem; chữ vàng hoặc trắng viền đen;
  vật biểu tượng (lon Coca, chồng tiền, bánh kẹp); bố cục đối lập (nhóm bạn cười nhạo vs nhân vật điềm tĩnh cầm số dư 482.000 đô).
  Bìa nói kết quả hoặc con số, tiêu đề hé ý khác, gần như không lặp chữ.
- **Mô tả:** 2 dòng đầu nhắc lại nghịch lý có số của hook (không "Trong video này"). 4/10 có chương; chương đặt tên theo NHỊP
  CHUYỆN 2 đến 6 chữ ("The $1,140 bill", "The Angry Purchase", "Bẫy phụ thuộc vào tiền lương"), mở bằng 0:00. 3 đến 8 hashtag.
  Thẻ 8 đến 33: tên nhân vật + "câu chuyện", "tiểu sử", "giàu cỡ nào", "làm giàu thế nào", "net worth", tên công ty, tên người liên
  quan; kênh Việt ghi cả có dấu và không dấu.
- **Bình luận ghim:** 6/10 có bình luận của chính kênh nằm đầu. Mẫu tốt hỏi người xem CHỌN PHE trong chuyện + hẹn video sau: "Ai là
  'ông cụ' trong nhóm bạn của bạn? Bạn có cho Ryan vay 8.000 đô không? Mấy ngày lại có 1 chuyện tiền thầm lặng mới, đăng ký để không
  lỡ"; "Bạn sẽ là kiểu nào: chiến binh thi cử, nằm thẳng, con toàn thời gian hay đổi hướng?"; "Kênh nên kể ai tiếp theo?".
- **Đoạn kết và màn hình kết thúc:** chừa 6 đến 10 giây nền sạch cho màn hình kết thúc (dài nhất 21 giây). 7/10 kêu gọi bình luận,
  like, đăng ký; chỉ GenZ Shark nhắc đích danh video kế tiếp ("xem video về thảm kịch dân số Nhật Bản"): kênh mình nên nhắc tên 1 video
  dài cùng cụm ở câu cuối và đặt video đó trên màn hình kết thúc.
- **Giờ và nhịp đăng:** kênh Việt thành công đăng 19:00 giờ VN (Chú Béo đều 2 ngày 1 video, Bò và Gấu); kênh Mỹ đăng 17:45 đến
  22:21 giờ quốc tế (sáng sớm giờ VN). Kênh nhỏ bứt lên đăng rất đều: Atlas Napkin mỗi ngày 1 video, Quiet Ledger 1 đến 2 ngày 1 video.
  Lịch kênh mình do Trọng chốt (video dài thứ 3, 5, 7): bot chỉ gợi ý, không tự đổi.
- **Danh mục:** phần lớn Giáo dục (27); ghi rõ ngôn ngữ giọng đọc.

## 5. Kết quả video làm theo bài học (bot measure cập nhật)

- Chưa có video dài nào làm theo bài học được đo. Trọng 26/12: không chấm video dài cũ của kênh (chưa có data thật kiểm chứng). Video đầu tiên làm theo bài học lên kênh thì thêm vào danh sách theo dõi (`python3 long_advisor.py track --id <yt id>`), bot đo sau 48 giờ và 7 ngày rồi ghi bài học vào đây.
