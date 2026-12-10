# DIEM-CAN-REVIEW.md: điểm tệ / chưa tốt, chờ Trọng review trước khi sửa

Lập 10/12/2026 sau khi Claude đối chiếu code thật với bàn giao của Antigravity.
CHƯA AI ĐƯỢC SỬA các mục dưới đây cho tới khi Trọng ghi quyết định vào cột "Trọng chốt".
Sửa xong mục nào thì ghi commit vào cột đó và thêm dòng vào PHOI-HOP.md.

## A. Gấp: đang làm hỏng việc hoặc đốt lượt

| # | Vấn đề | Bằng chứng | Đề xuất | Trọng chốt |
|---|---|---|---|---|
| A1 | Bản chính Buffett lỗi 3 lần trong 1 ngày, mỗi lần đốt thêm key | Run 48478411446, 48483952347, 48494974228: câu đầu Gemini đọc thừa 133% đến 167% | Xem câu đầu bị đọc thừa là câu gì (thường là câu quá ngắn hoặc có số/ký hiệu). Viết lại câu đó cho Gemini đọc ổn, hoặc để câu ngắn đọc ghép với câu sau. Chạy lại sau 15:00 ngày mới, 1 lần. | |
| A2 | Khung nháp Buffett bị sửa sau khi gửi nháp, rồi chạy thẳng bản chính | Commit 197ee0b sửa `drafts/warren-buffett-approved/hinh-long.json` (332 dòng) | Chạy NHÁP lại bằng giọng free để Trọng xem khung mới, duyệt rồi mới chạy bản chính. | |
| A3 | Gộp 3 câu: khi Whisper nghe số chữ không khớp kịch bản, máy chia theo tỉ lệ ký tự, có thể cắt ngang chữ, hình lệch giọng | `dialogue.py` (commit 50efca2), nhánh `else` chia theo `lens` | Cụm nào không khớp số chữ thì tự đọc lẻ từng câu của cụm đó (tốn thêm 1 đến 2 lượt, nhưng không lệch). Thêm 1 test nhỏ. | |
| A4 | Sửa 1 câu trong cụm 3 câu thì cả cụm đọc lại (cache theo cả cụm) | `_plan_batches` cache theo `joined` | Chấp nhận được. Chỉ ghi chú cho cả 2 AI biết khi ước lượt. | |

## B. Chất lượng kênh

| # | Vấn đề | Đề xuất | Trọng chốt |
|---|---|---|---|
| B1 | Thẻ: bộ 13 tag xanh CỐ ĐỊNH cho mọi video, cấm cả tag đúng chủ đề (vd video lãi kép bị cấm "lãi suất kép"). Lệch luật cũ "thẻ xếp 3 lớp: chi tiết, chung, thông dụng". | Ghép: 3 đến 5 thẻ riêng đúng chủ đề video đứng đầu, rồi lấy thêm từ 13 tag xanh cho lớp chung/thông dụng. Bỏ danh sách cấm cứng, chỉ né tag điểm thấp KHÔNG đúng chủ đề. | |
| B2 | Kiểu nhãn chữ hiện đang cứng 1 kiểu "OG" nền tối cho MỌI video (commit 197ee0b sửa `remotion/src/Story.tsx`), trái với quyết định "linh hoạt theo nội dung" | Thêm 1 trường kiểu nhãn (vd `label_style: "long"` hoặc `"og"`) cho bot đạo diễn chọn theo nội dung, mặc định theo tông video. | |
| B3 | Lab hybrid dùng 1 nhân vật cố định + phông/bảng lặp, ít "mỗi câu 1 hình riêng, đúng logo" | Giữ làm lab. Chỉ đưa vào repo chính phần hay (phụ đề mềm .srt, âm lượng -16 LUFS) sau khi Trọng xem video. | |
| B4 | Lab hybrid có `ai_video.py` gọi fal.ai / Veo (tốn tiền thật) | Cấm chạy khi Trọng chưa OK ngân sách. | |
| B5 | Câu "không phải lời khuyên đầu tư" trong MÔ TẢ YouTube: `compliance.py` đang nhắc phải có (luật 26/11), còn Trọng chốt 10/12 "chỉ xuất hiện ở màn like + sub" | Đề xuất GIỮ 1 dòng ngắn cuối mô tả (người xem không nghe thấy, chỉ giúp an toàn với bộ lọc YouTube niche crypto). Trọng chốt giữ hay bỏ. | |

## C. Phối hợp, quy trình

| # | Vấn đề | Đề xuất | Trọng chốt |
|---|---|---|---|
| C1 | Hai bản repo trên Mac, không ai biết bên kia đang làm gì | Đã có QUY-TRINH-CHUNG.md + PHOI-HOP.md. Cả 2 luôn `git pull` trước khi làm. | Đã làm 10/12 |
| C2 | Commit đều ký "Trong", không biết AI nào sửa gì | Tiền tố `[Claude]` / `[AG]` (đã ghi vào luật) | Đã làm 10/12 |
| C3 | Sửa `podcast.py` (vùng đỏ 5:00 sáng) không báo rủi ro trước | Luật vùng đỏ mục 2.6 QUY-TRINH-CHUNG.md. Thay đổi 54a386d nhỏ và hợp lý, đề xuất GIỮ. | |
| C4 | Bàn giao của AG không cập nhật kết quả thật (Buffett đã lỗi, vẫn ghi "cần theo dõi") | Kết quả ghi vào PHOI-HOP.md, không ghi vào file riêng của 1 AI | Đã làm 10/12 |
| C5 | Lab hybrid không có git, mất máy là mất code | `git init` trong thư mục lab, hoặc đưa vào repo chính dưới `lab/` (không đụng pipeline) | |
| C7 | `highlight_bot.py` (chọn đoạn cắt Short) viết xong nhưng chưa nối vào workflow nào, nên chưa chạy thật. Ngoài ra nó gắn key Gemini vào đường link (`?key=`), dễ lộ key trong log; code khác dùng header. Model `gemini-2.5-flash` viết cứng. | Nối vào bước `visual: "shorts"` sau khi Trọng duyệt; đổi sang gửi key qua header và dùng chung bộ xoay key. | |
| C8 | Bàn giao bổ sung của AG vẫn ghi Buffett "cần theo dõi" dù đã lỗi 3 lần | Từ nay trạng thái chỉ ghi ở PHOI-HOP.md | Đã làm 10/12 |
| C6 | Short dài tới 150 giây (Trọng đã chốt theo AG) nhưng `video_lint.py` / luật cũ trong HANDOFF.md có thể còn ép 20 đến 50 giây | Soát lint và các bot chấm cho khớp con số mới | |

## D. Claude tự nhận

| # | Vấn đề | Đề xuất | Trọng chốt |
|---|---|---|---|
| D1 | Luật để trong file chưa commit và bộ nhớ riêng của Claude, AG không đọc được | Đã chuyển hết vào QUY-TRINH-CHUNG.md | Đã làm 10/12 |
| D2 | `tts_qa` chặn câu đọc thừa nhưng không có lối thoát, nên kẹt cả video (gốc của A1) | Sau 2 lần lỗi cùng 1 câu: báo Telegram ĐÚNG câu đó để Trọng sửa chữ, thay vì thử tiếp tốn key | |
| D3 | Claude hay hết lượt giữa chừng | Mục 9 QUY-TRINH-CHUNG.md: AI kia tiếp quản qua PHOI-HOP.md | Đã làm 10/12 |
