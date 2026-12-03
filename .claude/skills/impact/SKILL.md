---
name: impact
description: Báo cáo ảnh hưởng của thay đổi (nhánh, commit, việc đã làm) theo mẫu của Trọng - phạm vi, bảng "Phần / Bị ảnh hưởng? / Ghi chú", thay đổi ngoài code, rủi ro, cách quay lại. Dùng khi Trọng gõ /impact, hỏi "ảnh hưởng gì", "đụng tới cái gì", "có làm hỏng gì không" trước khi gộp, đẩy hoặc chạy thật.
---

# /impact: báo cáo ảnh hưởng của thay đổi

Mục tiêu: Trọng (không có nền code) đọc 1 lần là biết thay đổi này đụng tới đâu, có gì đã xảy ra thật, rủi ro gì, quay lại thế nào. Chỉ ĐỌC và báo cáo, không sửa code, không đẩy, không chạy workflow.

## Quy tắc viết
- Tiếng Việt dễ hiểu, thuật ngữ giải thích ngay bên cạnh.
- KHÔNG dùng dấu gạch ngang dài (em dash, en dash) ở bất kỳ đâu. Dùng dấu phẩy hoặc dấu hai chấm.
- Mọi khẳng định phải kiểm chứng bằng lệnh (git diff, git ls-remote, đọc code). Không đoán. Chưa kiểm được thì ghi rõ "chưa kiểm tra được" và lý do.

## Bước làm
1. Xác định đang so cái gì với cái gì: nhánh hiện tại so với nhánh chính (thường `main`), hoặc commit Trọng chỉ định. Nếu có các thay đổi trong session này chưa commit hay chưa đẩy, tính cả vào.
2. Kiểm tra trạng thái thật trên remote: `git ls-remote origin <nhánh>` để biết đã đẩy hay chưa, `main` đã bị đụng chưa.
3. Đếm phạm vi: `git diff --shortstat <gốc>...<đích>` và `git diff --stat`. Tách số file ảnh/tài sản với file code.
4. Đi qua từng PHẦN của hệ thống và đọc diff thật của phần đó. Với repo trampodcast (Smart Penguin Insights) luôn có đủ các dòng:
   - Podcast 5h sáng (`podcast.py`, `.github/workflows/podcast.yml`)
   - Tin nóng chạy theo lịch (`news_flash.py`, `news-flash.yml`): code mới có chạy ngay lượt lịch kế tiếp không
   - Video Insight dài, short, ảnh bìa (`insight*.py`, `remotion/src`)
   - Ảnh trong video (ảnh Google, ảnh AI)
   - Kịch bản AI viết (PROMPT trong `insight_lab.py`, `script_review.py`)
   - Workflow `.github/workflows/*` và secret mới
   - Credit và quota (Claude, Gemini, Codex/ChatGPT Plus, Cloudflare, Vercel)
   - Đăng mạng xã hội (`social_*.py`): có gì có thể tự đăng không (biến SOCIAL_AUTOPOST)
   Repo khác: tự liệt kê các phần chạy thật (job theo lịch, thứ đang phục vụ người dùng, thứ tốn tiền) và làm tương tự.
5. Soát công tắc: mỗi tuỳ chọn bật/tắt mới (vd trong `sources.yaml`), tìm MỌI chỗ code dùng tính năng đó và xác nhận công tắc thật sự chặn được hết. Chỗ nào lọt thì ghi vào Rủi ro.
6. Liệt kê những thứ ĐÃ XẢY RA THẬT ngoài code trong session: dữ liệu bot đổi trạng thái, workflow đã chạy, Release đã tạo, tin Telegram đã gửi, file tạo trên máy, tab Terminal đang chờ, bài đã đăng. Không có thì ghi "Không đăng gì lên mạng xã hội".

## Định dạng đầu ra (giữ đúng thứ tự)

**Phạm vi:** N file trên nhánh X, thêm A dòng và sửa B dòng (trong đó M file ảnh). Nhánh main đã/chưa bị đụng tới. Đã/chưa đẩy lên GitHub.

| Phần | Bị ảnh hưởng? | Ghi chú |
|---|---|---|
| ... | Không / Nhẹ / Có / Có, sau khi gộp / Chưa | 1 câu cụ thể, có tên file hoặc con số |

**Những thứ đã thay đổi thật (không nằm trong code):** gạch đầu dòng.

**Rủi ro:** mỗi rủi ro 1 dòng, in đậm tên ngắn, nói khi nào xảy ra và hậu quả.

**Cách quay lại:**
- Trước khi gộp/đẩy: ...
- Sau khi gộp/đẩy: công tắc tắt nhanh (tên khoá + giá trị) hoặc revert commit (ghi mã commit).

Kết thúc bằng tối đa 1 câu hỏi nếu có quyết định thật sự cần Trọng chọn (vd có sửa chỗ công tắc bị lọt không). Không có thì không hỏi.
