---
name: script-extractor
description: Lấy lời thoại (script, transcript) từ link YouTube/Shorts, TikTok, Instagram Reels, Facebook Reels hoặc file mp4/mov/mp3/wav/m4a, rồi phân tích nội dung nếu Trọng muốn. Dùng khi Trọng dán link video và nói "lấy script", "lấy lời thoại", "transcript", "bóc băng", "video này nói gì", "phân tích video đối thủ", hoặc gửi danh sách nhiều link video. Cũng dùng khi Trọng nói "clone kịch bản", "học khung video này", "làm kịch bản giống video này", hoặc dán khối bắt đầu bằng "Clone kịch bản:".
---

# Script Extractor

Module ở `script_extractor/` (đọc `script_extractor/README.md` khi cần chi tiết). Chạy local trên Mac M2, không API trả phí.

## Làm
1. `cd script_extractor`. Nếu chưa có `.venv/` thì chạy `./setup.sh` trước.
2. Lấy transcript:
   - 1 hoặc vài link: `./se get "<link1>" "<link2>"`
   - Nhiều link (từ 5 trở lên): ghi mỗi dòng 1 link vào `temp/links-<ngày>.txt` rồi `./se get temp/links-<ngày>.txt`. Chạy nền nếu trên 10 video.
   - File trên máy: `./se file "<đường dẫn>"`
   - Batch bị ngắt: `./se resume`
3. Đọc kết quả ở `transcripts/<nền tảng>/<ID>/clean.md` (bản sạch), `raw.txt` (nguyên văn), `timestamps.srt` (mốc thời gian).
4. Trả cho Trọng: tiêu đề, kênh, độ dài, cách lấy (phụ đề gốc hay Whisper), rồi bản sạch. Video lỗi thì nói đúng nguyên nhân trong báo cáo và cách xử lý.
5. Video quan trọng, sắp đưa vào kịch bản, hoặc Trọng nói "soát chính tả": `./se proofread <key>` ra `proofread-prompt.md`.
   Đọc prompt, tự soát NGAY TRONG CHAT, ghi danh sách sửa (mảng JSON goc/sua/ly_do/chac) vào `temp/fixes-<key>.json`,
   rồi `./se proofread <key> --apply temp/fixes-<key>.json`. Chỉ sửa chữ nghe nhầm có căn cứ ngữ cảnh; tên người/dự án không chắc thì để nguyên
   và nhắc Trọng. Báo lại số chỗ sửa và bảng sửa.
6. Trọng muốn phân tích: `./se analyze <key>` (nhiều video: `./se analyze batch:<id> --name <tên>`), đọc `analysis/*-facts.json` + `*-prompt.md` rồi tự phân tích ngay trong chat theo 13 mục của prompt. Chỉ dùng `--run` (gọi `claude -p`, tốn hạn mức Pro) khi Trọng muốn chạy tự động không cần chat.

## Clone kịch bản
Trọng dán khối "Clone kịch bản:" hoặc muốn làm kịch bản theo video có sẵn: đọc `script_extractor/MASTER_PROMPT_CLONE.md`
phần B và làm đủ 7 bước. Video tiếng Anh: mặc định DỊCH 100% sang tiếng Việt (Trọng chốt 06/12, không có vấn đề),
kiểm đủ ý thay cho overlap. Video tiếng Việt: học khung, viết lời mới, `./se overlap` phải ĐẠT (dưới 10% trùng).
Viết hoặc dịch xong, TRƯỚC khi gửi Trọng: lượt đạo diễn rà lại từng câu, viết lại câu chưa ổn cho có giá trị nhất với người xem
(Trọng 31/12, bắt buộc, chi tiết `QUY-TRINH-CHUNG.md` mục THAY ĐỔI 31/12).

## Quy tắc
- Tuyệt đối không bịa transcript. Lỗi thì báo lỗi, không đoán nội dung.
- Không tóm tắt, không dịch khi Trọng chưa yêu cầu. Chỗ `[không rõ: ...]` giữ nguyên và nhắc Trọng nghe lại.
- Không vượt paywall, DRM, video riêng tư. Instagram/Facebook đòi đăng nhập: đề nghị Trọng tải file về, hoặc hỏi Trọng trước khi bật `cookies_from_browser`.
- Kịch bản clone lưu ở `script_extractor/rewritten_scripts/`, đi tiếp theo quy trình duyệt kịch bản như skill smart-penguin-video.
  Video tiếng Anh được dịch 100%; video tiếng Việt thì học khung, không chép nguyên văn.
- Số liệu lấy từ transcript dùng trong kịch bản: phải kéo lại data thật trước khi dựng (giá, vốn hoá...), ghi ngày kéo.
- Không dùng dấu gạch dài (em dash, en dash).
