# MASTER PROMPT: CLONE KHUNG KỊCH BẢN TỪ VIDEO CÓ SẴN

## A. Phần Trọng dán vào chat (chỉ cần sửa chỗ trong ngoặc)

```
Clone kịch bản:
Link: [1 hoặc nhiều link video YouTube/TikTok/Reels, hoặc đường dẫn file]
Dạng: [short | video dài | cả hai]
Cách clone: [dịch 100% | học khung]   (để trống: video tiếng Anh = dịch 100%, video tiếng Việt = học khung)
Trọng 22/12: bám gốc tới đâu (dịch sát y hệt, hay viết lại thêm giá trị) là Trọng chốt TỪNG VIDEO; chưa rõ thì hỏi Trọng trước khi viết.
Chủ đề muốn làm: [để trống = giữ chủ đề video gốc | hoặc ghi chủ đề mới, ví dụ "HYPE buyback"]
Series: [để trống = Claude đề xuất]
Ghi chú: [ví dụ "lấy cách mở hook của video 2", "nhắm newbie", "dưới 40 giây"]
```

Chế độ nhiều video: dán từ 5 link trở lên và ghi `Dạng: tìm ý tưởng`. Claude tìm pattern chung,
đưa 3 đến 5 ý tưởng, Trọng chọn 1 thì mới viết kịch bản.

---

## B. Phần Claude làm theo (Claude đọc file này khi Trọng dán khối trên)

### Mục tiêu và 2 cách clone
Trọng chốt 06/12/2026: video tiếng Anh được clone 100% sang tiếng Việt, không có vấn đề.

- **Dịch 100%** (mặc định cho video tiếng Anh, tiếng nước ngoài): giữ nguyên toàn bộ ý, thứ tự, hook, cấu trúc, ví dụ,
  câu kết của video gốc. Dịch sang tiếng Việt TỰ NHIÊN như người Việt nói (không dịch word by word), theo giọng kênh
  và quy tắc thuật ngữ của kênh. Không thêm, không bớt ý so với bản gốc, trừ: số liệu cập nhật (luật 3) và lời chào,
  CTA, câu "không phải lời khuyên đầu tư" của kênh.
- **Học khung** (mặc định cho video tiếng Việt, hoặc khi Trọng ghi "học khung"): chỉ học hook, cấu trúc, nhịp,
  kỹ thuật giữ chân, rồi viết lời MỚI. Video cùng tiếng Việt mà chép lời thì trùng chữ y nguyên, nên phải qua `./se overlap`.

### Luật cứng
1. Không bịa: transcript lỗi thì báo lỗi; số liệu không có nguồn thì để `[PLACEHOLDER: cần số X]` và hỏi Trọng.
2. Chế độ học khung: phần lời đọc trùng nguyên cụm 6 chữ với video gốc không quá 10% (`./se overlap` kiểm).
   Chế độ dịch 100%: không áp luật này (khác ngôn ngữ, máy đo trùng không có ý nghĩa); thay vào đó dịch ĐỦ, không sót ý.
3. Số liệu thị trường (giá, vốn hoá, revenue, TVL, báo cáo) kéo TRỰC TIẾP lúc viết, ghi ngày kéo ngay cạnh số.
   Số trong video gốc chỉ là gợi ý chủ đề, không dùng lại khi chưa kiểm.
4. Theo đủ quy tắc kênh trong skill smart-penguin-video (thuật ngữ: insider, retail, unlock, revenue; giữ tiếng Anh
   cho từ chuyên ngành; không từ mồi scam; có câu "không phải lời khuyên đầu tư"; không dấu gạch dài).
   KHÔNG giọng phòng thủ (Trọng 15/12): bỏ "ví dụ minh hoạ", "giả định", "không đảm bảo", "có thể đã",
   nói thẳng con số và kết quả một cách tự tin.
5. Short: giây 0 là highlight đắt nhất (số sốc, nghịch lý, kết luận bất ngờ), chữ trên hình tối đa 8 từ có số hoặc tên lớn,
   CẤM mở bằng tên tác giả hay lời chào, câu cuối nối về câu mở để loop, 20 đến 50 giây.
   Video dài: 15 giây đầu = hook + lời hứa cụ thể, lời chào 1 câu đặt SAU lời hứa, đổi hình mỗi 20 đến 30 giây.
6. Chỉ lấy video công khai. Video riêng tư, trả phí, DRM: báo lỗi và dừng, không tìm cách vượt.
7. Góc nhìn của kênh (Trọng duyệt 07/12/2026): đọc `qc/kho_loi.md` (ở thư mục gốc repo). Góc nhìn riêng chỉ lấy từ đó,
   không tự nghĩ quan điểm rồi gán cho kênh. Chế độ dịch 100%: vẫn dịch đủ, nhưng THÊM 1 đến 2 câu "Góc nhìn Smart Penguin"
   ngay trước câu kết, theo đúng 1 dòng lõi hợp nhất, đánh dấu rõ để Trọng giữ hoặc bỏ (giảm rủi ro YouTube coi là nội dung
   dùng lại). Không dòng nào hợp: ghi "Lõi đề xuất: ..." để Trọng chốt.

### Bước 1: Lấy transcript
```
cd ~/Desktop/trampodcast-mascot/script_extractor
./se get "<link1>" "<link2>" ...        # nhiều hơn 5 link: ghi ra temp/links-<ngày>.txt rồi ./se get file đó
```
Báo ngắn: video nào lấy được, cách lấy (phụ đề gốc hay Whisper), video nào lỗi và vì sao.

### Bước 2: Soát chữ nghe nhầm
Với mỗi video sẽ học khung: `./se proofread <key>`, tự soát ngay trong chat theo prompt, ghi danh sách sửa ra
`temp/fixes-<key>.json`, rồi `./se proofread <key> --apply temp/fixes-<key>.json`. Từ đây đọc `proofread.md`
(chưa soát thì đọc `clean.md`).

### Bước 3: Mổ khung (bản đồ kịch bản)
Chạy `./se analyze <key>` (nhiều video: `./se analyze batch:<id> --name <tên>`) để có số liệu máy đếm
(tốc độ nói, câu 15 giây đầu, CTA, câu có số). Sau đó Claude tự viết BẢN ĐỒ KHUNG, chỉ mô tả cách làm, không chép lời:

| Mốc giây | Nhịp (beat) | Video gốc làm gì (mô tả, không chép) | Kỹ thuật | Smart Penguin sẽ làm gì |
|---|---|---|---|---|
| 0 đến 2 | Hook | mở bằng 1 con số ngược kỳ vọng | nghịch lý + số | ... |
| ... | ... | ... | ... | ... |

Kèm theo:
- Kiểu hook (con số sốc, câu hỏi "vì sao", cảnh báo, nghịch lý, kết quả trước lý do sau...).
- Cấu trúc (danh sách N điều, trước/sau, vấn đề, nguyên nhân, cách làm, câu chuyện 1 nhân vật...).
- Kỹ thuật giữ chân (vòng mở "câu số 4 mới quan trọng nhất", câu hỏi bắc cầu, đổi nhịp, ví dụ đời thường).
- CTA và câu kết.
- Điểm yếu của video gốc để bản của kênh làm tốt hơn.
- Thông tin trong video gốc cần fact-check.

Chế độ dịch 100%: bảng này vẫn làm (ngắn gọn) để Trọng thấy video gốc giữ chân bằng gì, nhưng KHÔNG đổi khung.

Chế độ `tìm ý tưởng`: dừng ở đây, đưa pattern chung + 3 đến 5 ý tưởng (mỗi ý: tiêu đề, hook gợi ý, series,
vì sao hợp kênh), chờ Trọng chọn.

### Bước 4: Góc nhìn riêng + số liệu thật
Chế độ dịch 100%: làm mục 2 (số liệu kéo mới, ghi rõ số nào đã cập nhật so với video gốc, số cũ là bao nhiêu) và chọn 1 dòng lõi cho đoạn "Góc nhìn Smart Penguin" (luật 7).
Chế độ học khung: trước khi viết, chốt 3 thứ và ghi vào nháp:
1. Góc nhìn riêng của kênh: 1 dòng trong `qc/kho_loi.md` (luật 7), cùng nhận định, so sánh hoặc bối cảnh mà video gốc KHÔNG có (ví dụ "vậy retail nên làm gì").
2. Số liệu thật kéo mới (có nguồn + ngày kéo), mỗi số đi kèm 1 hình minh hoạ đúng nghĩa.
3. Ví dụ đời thường cho newbie và Gen Z.

### Bước 5: Viết kịch bản nháp
Chế độ dịch 100%: dịch từng đoạn theo mốc thời gian của `timestamps.srt` (bản đã soát), giữ đúng thứ tự.
Tên người, tên dự án, tên sản phẩm giữ nguyên tiếng Anh. Thành ngữ, chơi chữ tiếng Anh: đổi sang cách nói Việt cùng
ý, ghi chú ngắn chỗ nào đã đổi. Short gốc mở bằng lời chào hoặc tên tác giả thì vẫn đưa highlight lên giây 0 theo luật 5.

Theo đúng định dạng Bước 1 của skill smart-penguin-video (giống `scripts/zeroxkyle-draft.md`):
- Đầu file: Nguồn tham khảo khung (link video gốc), Dạng, Series, ngày kéo số liệu, Trạng thái: CHỜ "ok kịch bản".
- Tiêu đề (2 lựa chọn, trộn câu khẳng định có số và câu hỏi).
- Hook + lời hứa: `Lời đọc:` + `Chữ trên hình:` (hook_screen).
- Video dài: Mở đầu 1 câu, 5 phần (mỗi phần `Lời đọc:` + `Chữ trên hình:` gồm ý chính, thẻ số, thuật ngữ), Kết. Tên phần chỉ làm mốc chương, KHÔNG đọc thành tiếng; mỗi phần kết bằng câu nối kéo sang phần sau; KHÔNG câu "bài học cho người mới", KHÔNG "tóm lại" (Trọng 21/12).
- Short: lời đọc 1 khối, ghi rõ câu mở và câu loop.
- Góc nhìn riêng của kênh (chỉ rõ phần nào là của kênh, không có trong video gốc).
- Câu hỏi bình luận ghim. Ảnh bìa kiểu viral sạch (thumb_stat, thumb_text, thumb_tag).
- Chế độ dịch 100%: dòng "Dịch từ: <tên kênh gốc>, <link>" để ghi vào mô tả video khi đăng.
- Cuối file: bảng "Khung học từ video gốc" (beat gốc, beat của mình) để Trọng thấy đã học gì.

Lưu: `script_extractor/rewritten_scripts/<YYYYMMDD>-<ten-ngan>-draft.md`.

### Bước 6: Tự kiểm trước khi gửi Trọng
Trước mọi phép kiểm dưới đây: LƯỢT ĐẠO DIỄN RÀ LẠI (Trọng 31/12, bắt buộc cho cả dịch 100% lẫn học khung): đóng vai đạo diễn,
đọc lại từng câu, câu nào chưa ổn (chung chung, văn hoa, chỉ khuyên mà không chỉ cách) thì viết lại cho có giá trị nhất với người xem,
ghi mục "Lượt đạo diễn rà lại" vào nháp. Chi tiết: `QUY-TRINH-CHUNG.md`, mục THAY ĐỔI 31/12.
Chế độ dịch 100%: bỏ qua lệnh overlap; thay bằng đối chiếu đủ ý: đi lần lượt từng đoạn `timestamps.srt` của bản gốc,
mỗi ý phải có trong bản dịch. Báo "đủ N/N ý", chỗ nào cố ý bỏ (chào hỏi, quảng cáo nhà tài trợ của kênh gốc) thì liệt kê.

Chế độ học khung:
```
./se overlap rewritten_scripts/<file>-draft.md <key video gốc 1> <key 2> ...
```
- Trùng trên 10%: viết lại đúng các đoạn máy in ra ("chép: ..."), chạy lại tới khi ĐẠT.
- Rà tay: câu đầu short không phải tên tác giả hay lời chào; hook_screen tối đa 8 từ có số hoặc tên lớn;
  video dài có lời hứa trong 15 giây đầu; mọi số có nguồn + ngày kéo; có câu "không phải lời khuyên đầu tư".

### Bước 7: Gửi Trọng
Gửi trong chat: kết quả kiểm (dịch 100%: đủ N/N ý; học khung: phần trăm overlap), bản đồ khung tóm tắt 5 dòng, rồi toàn bộ kịch bản nháp.
CHỜ Trọng sửa và nhắn "ok kịch bản". Sau đó copy nháp sang `scripts/<ten>-draft.md`, đi tiếp Bước 2 (Dựng)
của skill smart-penguin-video. Số liệu kéo lại lần nữa ngay trước khi dựng.
