# Khuôn video Smart Penguin kiểu "kể chuyện có tiểu phẩm" (03/12/2026)

Tham chiếu: "Thu nhập thụ động" của Học viện Bò và Gấu (6:17, 313K view).
Chỉ học cách dựng và nhịp kể, KHÔNG sao chép nhân vật, câu thoại hay hình ảnh của họ.

## Vì sao video cũ chán, video tham chiếu cuốn
| Video cũ | Video tham chiếu |
|---|---|
| Nền trắng, chữ bên trái, thẻ bên phải: giống slide | Mỗi cảnh là một khung hoạt hình có bối cảnh |
| Người dẫn đọc một mạch | Cứ 10 đến 20 giây có người chen vào phản bác hoặc đùa |
| Số liệu hiện thành thẻ | Số liệu gắn vào một tình huống ("có 10 tỷ gửi ngân hàng…") |
| Mở bằng tên kênh hoặc ý chính | Mở bằng một tiểu phẩm 15 giây, chốt bằng câu hỏi |

## Dàn nhân vật (assets/cast/cast.json)
Mọi nhân vật là penguin kiểu Pudgy (Trọng có giấy phép). Người thật như cụ Buffett cũng vẽ thành penguin, không dùng ảnh thật trong video.

| Mã | Nhân vật | Vai | Giọng |
|---|---|---|---|
| penguin | Smart Penguin (MC kênh) | Giải thích, đọc số, câu chốt | gemini:Ludo@kol |
| fomo | Penguin FOMO (mũ len, băng đô đỏ, hoodie) | Hỏi ngây ngô, hoảng, chịu phần bị đùa | gemini:Puck |
| buffett | Cụ Buffett bản penguin | Nhân vật khách của tập tưởng niệm | gemini:Charon |

Nhân vật khách mới: thêm vào cast.json (mô tả + danh sách tư thế), rồi chạy `python draw_cast.py --only <mã>`.
Chỉ đùa vào penguin FOMO, không đùa vào người thật hay nạn nhân thật.

## Tối đa 5 kiểu cảnh (bỏ hẳn nền trắng, chữ trái, thẻ phải)
1. **Tiểu phẩm**: nền minh hoạ (bàn trade lúc 3 giờ sáng, quán trà đá, phòng khách), 1 hoặc 2 nhân vật, phụ đề thoại to ở 1/3 dưới.
2. **Thầy giảng**: Smart Penguin ở 1 góc, 1 hình minh hoạ lớn chiếm 60% khung, tối đa 6 chữ trên màn hình.
3. **Con số lớn**: 1 con số chiếm cả khung, penguin phản ứng ở góc (sốc, xỉu, cười).
4. **Hai phía**: chia đôi màn hình, mỗi bên 1 vai đại diện cho 1 lựa chọn.
5. **Chốt**: Smart Penguin nhìn thẳng ống kính, câu chốt, logo kênh.

## Nhịp thoại
- 3 đến 5 giây đầu là thoại của một vai, không phải tên kênh.
- Mỗi lượt thoại tối đa 2 câu, khoảng 8 giây. Đổi vai hoặc đổi cảnh ít nhất 10 giây một lần.
- Cứ 20 đến 30 giây có 1 nhịp đùa.
- Con số do Smart Penguin đọc, Penguin FOMO phản ứng ngay sau.
- Giọng: mỗi nhân vật 1 giọng riêng (ghi trong cast.json).
- Short 30 giây: 6 khung, mỗi khung 4 đến 6 giây. Video dài: tiểu phẩm mở đầu, 3 đến 5 ý, mỗi ý 1 tiểu phẩm nhỏ, rồi kết.
- Lời kêu gọi like và sub phải lồng vào câu đùa, không đứng riêng.

## Quy trình (thay cho vòng bot chấm rồi dựng lại)
1. Vẽ thư viện 1 lần trên Mac: `python draw_cast.py`. Codex (quota gói Plus) lưu thẳng ảnh vào assets/cast, mở `assets/cast/review.html` để duyệt, ảnh chưa đạt thì `--redo fomo/cry`.
2. Viết kịch bản JSON theo mẫu `scripts/buffett-tribute-dialogue.json`.
3. `python dialogue.py check <kịch bản>`: máy kiểm luật khuôn, không dùng AI.
4. `python dialogue.py stills <kịch bản> <thư mục>`: 6 khung ảnh tĩnh, Trọng duyệt (chưa tốn lượt giọng).
5. `python dialogue.py render <kịch bản> <file.mp4>`: đọc giọng từng câu bằng giọng riêng của nhân vật, dựng 1 lần.

Trên GitHub không vẽ AI (`ai_images: false`), không bot chấm rồi dựng lại (`fix_rounds: 0`).

## Hoạt hình giới hạn và cảnh chèn (03/12/2026)

- Miệng: mỗi tư thế có ảnh miệng mở ở `assets/mascot/talk/<tư thế>_mouth.png` (Codex vẽ bằng `draw_talk_proto.py`,
  ghép bằng `talk_faces.py`: chỉ dán vùng quanh mỏ). Miệng chỉ há ngắn ở đỉnh âm tiết nhấn (`dialogue.mouth_beats`),
  khoảng 2 đến 3 lần mỗi giây, còn lại khép. Trọng 03/12: há liên tục trông ảo.
- `beats` trong 1 câu: đổi tư thế, đổi cú máy tại từ khoá: `[{"at": "99%", "pose": "point", "cam": "punch"}]`.
- `inserts` trong 1 câu: cảnh chèn bật ra tại từ khoá, phụ đề vẫn chạy:
  - tranh minh hoạ: `{"at": "100 tỷ đô", "img": "money_mountain", "title": "HƠN 100 TỶ ĐÔ", "dur": 1.6}`,
    tranh ở `assets/cast/insert/<tên>.jpg` (kho: `library.json`, vẽ thêm: `python draw_inserts.py --library`), vẽ bằng `python draw_inserts.py <tên>="<mô tả tiếng Anh>"` (Codex trên Mac).
  - thẻ số liệu (vẽ bằng code, số đúng như kịch bản): `"chart": "timeline" | "bars" | "stats"` kèm `"items"`:
    timeline `{"label": "1965", "text": "Tiếp quản Berkshire"}`, bars `{"label": "Di sản", "value": 100, "display": "×100"}`,
    stats `{"display": "99%", "label": "tài sản cho đi"}` (tối đa 3).
  - Thiếu tranh hoặc không thấy từ khoá thì cảnh chèn đó bị bỏ, video vẫn dựng.
- Dựng thử có giọng: sửa `render-requests/dung.json` rồi đẩy lên main, GitHub tự dựng và gửi Telegram.

## Bot tin nóng chạy khuôn này (từ 03/12/2026)
- Công tắc: `news_flash.format: dialogue` trong sources.yaml. Đổi `insight` là quay lại khuôn cũ ngay, không cần sửa code.
- Claude viết kịch bản JSON (Gemini dự phòng), máy kiểm luật khuôn, sai thì đưa lỗi cho AI viết lại 1 lần (chưa tốn lượt giọng).
- Telegram nhận kịch bản dạng từng câu thoại, vẫn duyệt, sửa, bỏ như cũ. Nút "nháp Hải Đăng" đọc tất cả nhân vật bằng giọng Hải Đăng.
- Sau khi duyệt: mỗi nhân vật đọc giọng riêng, dựng 1 lần, gửi video và caption lên Telegram, lưu file ở GitHub Release `tin-<mã>`. Không bot chấm, không tự đăng.
- Nhân vật dùng trong tin nóng: `news_flash.cast` (mặc định penguin và fomo).
