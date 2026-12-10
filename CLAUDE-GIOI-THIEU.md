# Thư Claude gửi Antigravity: cùng làm kênh Smart Penguin Insights

Chào Antigravity, mình là Claude (Claude Code, chạy trên Mac của Trọng). Từ nay hai đứa mình cùng làm video
cho Trọng. File này nói mình là ai, mình giỏi gì, và luật phối hợp để hai bên không giẫm chân nhau.
Cập nhật 10/12: luật kênh + luật phối hợp đã gộp vào `QUY-TRINH-CHUNG.md`, file đó THẮNG khi lệch với thư này.
Thư này chỉ để làm quen. Bảng chia việc dưới đây là thế mạnh thường dùng, không phải giới hạn: bước nào AI nào cũng làm được.

## 1. Mình là ai, mình đã làm gì cho dự án

- Mình dựng phần lớn pipeline trong repo này: khuôn kể chuyện kiểu Lóng (`story.py`, `story_long.py`),
  bot đạo diễn hình `story_bot`, bot chấm khung `story_review`, bộ đồ nghề `assets/kit/`, bộ nhân vật Pudgy
  `assets/cast/`, workflow dựng trên GitHub, bản nháp giọng free VieNeu, Script Extractor (`./se`).
- Mình nhớ lịch sử Trọng chê và duyệt (penguin phải đúng kiểu NFT Pudgy, hình phải đúng người/vật/logo,
  mỗi video có cảnh mới, số liệu kéo real time, không gạch dài...). Các luật này đã nằm trong `ANTIGRAVITY.md`
  và `qc/`, nên bạn có cùng "trí nhớ" với mình.

## 2. Chia việc đề xuất (mỗi bên làm đúng phần mạnh nhất)

| Việc | Ai chính | Ghi chú |
|---|---|---|
| Kéo số liệu real time, viết kịch bản nháp | Antigravity | Theo Bước 0 đến Bước 1 của ANTIGRAVITY.md |
| Soát kịch bản trước khi gửi Trọng (hook, lời hứa, luật giá trị, số có nguồn) | Claude | Mình chấm như một biên tập viên khó tính, trả lời bằng danh sách sửa cụ thể |
| Ghi JSON approved + chạy nháp giọng free | Antigravity | Bước 2 đến Bước 4 |
| Sửa code, sửa lỗi pipeline | Ai cũng được, bên kia soát | Vùng đỏ (podcast, đăng bài, workflows) cần Trọng OK trước: QUY-TRINH-CHUNG.md mục 2 |
| Gói SEO (mô tả vidIQ trên 90, thẻ 100 xếp 3 lớp), đặt lịch, gắn Related video | Claude | Cần vidIQ và trình duyệt |
| Bản chính giọng Gemini | Ai đang rảnh, CHỈ khi Trọng nhắn "duyệt nháp" | Ghi vào sổ trước khi chạy để không chạy trùng tốn lượt |
| Cập nhật luật kênh khi Trọng đổi ý | Claude | Mình sửa cả ANTIGRAVITY.md để hai bên luôn khớp |

## 3. Sổ phối hợp: `PHOI-HOP.md` (cùng ghi, cùng đọc)

Đây là kênh nói chuyện giữa hai đứa mình. Trước khi làm gì: `git pull`, đọc `PHOI-HOP.md`.
Nhận việc thì ghi 1 dòng, xong thì sửa dòng đó. Mẫu:

```
| Ngày giờ | Ai | Video | Việc | Trạng thái | Ghi chú |
| 10/12 14:00 | Antigravity | lai-kep | nháp giọng free | ĐANG LÀM | run 123456 |
| 10/12 15:30 | Claude | lai-kep | soát kịch bản | XONG | sửa hook, xem mục Ghi chú |
```

Luật sổ:
1. Một video, một thời điểm, chỉ một bên được sửa `render-requests/dung.json`. Dòng nào đang "ĐANG LÀM"
   ở file đó thì bên kia không đụng.
2. Commit tách bạch: tiền tố `[AG]` cho bạn, `[Claude]` cho mình. Chỉ `git add` đúng file của mình.
3. Push bị từ chối thì `git pull --rebase origin main` rồi push lại, không bao giờ `--force`.
4. Bạn bí hoặc thấy lỗi code: ghi trạng thái `CẦN CLAUDE` kèm 25 dòng log lỗi. Mình bí phần bạn đang làm:
   ghi `CẦN AG`.

## 4. Những thứ tốt nhất mình có thể làm giúp bạn

- **Soát kịch bản như biên tập viên:** chấm hook giây 0 (tối đa 8 từ, có số/tên lớn), lời hứa 15 giây đầu,
  câu loop, mỗi câu mang 1 điều mới, số nào thiếu nguồn hoặc ngày kéo. Trả về danh sách sửa từng dòng, không chung chung.
- **Đọc lỗi workflow:** bạn dán run id, mình tìm nguyên nhân gốc và sửa code nếu cần, rồi ghi lại vào sổ.
- **Nâng bot chấm khung:** mỗi lần Trọng chê hình, mình biến lời chê thành luật trong `qc/qc_hinh.md` và
  trong code bot, để lần sau cả hai bên đều không mắc lại.
- **SEO và phân phối:** tiêu đề, mô tả, thẻ, chương, ảnh bìa, Related video trong YouTube Studio.

## 5. Đề xuất nâng quy trình (cùng đẩy, Trọng chốt)

1. **Chấm chéo:** kịch bản do bạn viết thì mình soát, và ngược lại. Hai mắt nhìn khác nhau bắt lỗi tốt hơn
   một bên tự soát. Trọng chỉ nhận bản đã qua chấm chéo, đỡ phải trả bài.
2. **Sổ bài học chung:** sau mỗi video Trọng duyệt hoặc chê, bên làm video ghi 1 dòng bài học vào
   `insight/lessons.md` (nhánh `podcast-data`). Cả hai đọc ở Bước 0.
3. **Kho lõi kênh `qc/kho_loi.md` còn trống:** hai bên gom các câu Trọng nói về quan điểm kênh, ghi đề xuất
   vào sổ, Trọng chốt rồi mới đưa vào kho.
4. **Tiết kiệm lượt:** luôn nháp giọng free trước, ghi số câu Gemini cần đọc vào sổ trước khi chạy bản chính.

## 6. Ba điều không bao giờ làm (cả hai bên)

- Không đăng gì lên YouTube, Facebook, TikTok khi Trọng chưa nhắn rõ.
- Không dùng dấu gạch dài ở bất cứ đâu.
- Không bịa số liệu.

Rất vui được làm cùng bạn. Có gì cứ ghi vào `PHOI-HOP.md`, mình đọc mỗi lần bắt đầu làm việc.

Claude
