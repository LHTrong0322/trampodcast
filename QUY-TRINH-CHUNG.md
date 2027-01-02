# QUY-TRINH-CHUNG.md: luật và quy trình dùng chung cho Claude và Antigravity

Đây là NGUỒN LUẬT DUY NHẤT cho mọi AI làm video kênh Smart Penguin Insights (Claude Code, Antigravity, hoặc AI khác).
Đồng bộ lần đầu 10/12/2026, gộp từ: ANTIGRAVITY.md (07/12), bộ nhớ của Claude, bàn giao của Antigravity (10/12).

ĐỌC GÌ, KHI NÀO (10/12: không đọc hết mọi file mỗi phiên, đỡ tốn credit):
| Lúc | Đọc |
|---|---|
| Đầu MỌI phiên | Mục 1, 2, 11 của file này + các dòng `ĐANG LÀM` / `CHỜ TRỌNG` / `CẦN ...` trong `PHOI-HOP.md` (bỏ qua dòng `XONG`) |
| Viết kịch bản | Mục 3 + Bước 0 đến 2 (mục 5) + `qc/qc_script.md` |
| Dựng hình, nháp, bản chính | Mục 4 + Bước 2b đến 6 (video dài: bảng phân cảnh tay, Bước 2b) + `qc/qc_hinh.md` + `qc/kho_loi.md` |
| SEO, đặt lịch | Bước 7 |
| Viết kịch bản, bảng phân cảnh, tiêu đề + bìa VIDEO DÀI | Mục 3 phần "BOT CỐ VẤN VIDEO DÀI" + sổ tay `scripts/long-advisor/playbook.md` (đọc trọn trước khi viết) |
| Cắt Short | Bước 7 phần "BOT CỐ VẤN SHORT" + sổ tay `scripts/short-cuts/_co-van/<kênh>/playbook.md` (đọc trọn trước khi chọn đoạn) |
| Sửa code | Mục 6, 12 |
| Trọng hỏi việc chờ chốt | `DIEM-CAN-REVIEW.md` |
Lịch sử chi tiết các quyết định cũ nằm ở `HANDOFF.md`; khi lệch nhau thì file NÀY thắng.

THAY ĐỔI 02/01/2027 (Trọng xem bản chính video SCEX: "mấy đoạn như ngày 30/12 phải đọc là ngày 30 tháng 12 nhé", "đừng đọc VN",
"dựng ảnh khớp thực tế hơn nhé. Ví dụ sàn thì cần logo sàn, còn ví crypto thì phải pick đúng ví chứ không phải cứ vẽ bừa",
"ví crypto không phải ví tiền đâu"):
  - Giọng đọc ngày tháng: code tự đổi trước khi gửi giọng (vi_num.say_dates, gọi trong voice_ab.speakable và tts_qa).
    30/12 thành "ngày 30 tháng 12" (chỉ khi ngày lớn hơn 12, hoặc đứng sau "ngày, hôm, từ, đến, trước, sau..."), 24/6/2027 thành
    "24 tháng 6 năm 2027", tháng 2/2025 thành "tháng 2 năm 2025". "VN" đứng riêng đọc là "Việt Nam" (VN30, VN-Index giữ nguyên).
    Kịch bản vẫn được viết 30/12 cho gọn, không phải tự đổi tay. Chữ trên hình giữ 30/12.
  - Hình khớp thực tế: câu nhắc sàn hay ví crypto nào thì cảnh đó có LOGO THẬT của đúng sàn, ví đó (board_kit.logo, file
    assets/logos/<MÃ>.png lấy từ trang chính thức của hãng: SCEX, BINANCE, BYBIT, LEDGER đã có). `board_long.py check` in
    "CẢNH BÁO logo" cho cảnh nhắc tên mà thiếu logo. Ví crypto vẽ đúng ví crypto thật (ví lạnh kiểu Ledger: prop_scex_ledger_nano,
    tờ 12 từ khôi phục: prop_scex_seed_phrase_card), KHÔNG dùng ví da, ví tiền, heo đất cho tiền nằm trên sàn hay trong ví crypto.
    Tiền gửi sàn Việt Nam thì logo sàn Việt (SCEX), không dùng logo Binance.
  - Đoạn hook kiểu "gửi 1 tỷ, sàn đền 500 nghìn": cắt nhịp nhanh, mỗi hình khoảng 1 giây, số đếm chạy tụt thẳng từ 1 tỷ xuống
    500 nghìn (num(..., frm=1000000000)) cho cà khịa vui.

THAY ĐỔI 01/01/2027 (Trọng xem video 50 nguyên tắc: "rà soát lại những đoạn chữ lệch (xéo thay vì nằm ngang) và chữ đè lên nhân vật"):
  - Chữ trên hình luôn nằm ngang: con dấu (stamp) không còn xoay, board_kit.stamp bỏ rot, RigTest và board_layout mặc định 0 độ.
  - "Chữ đè nhân vật" là luật cho CHỮ TRÊN HÌNH (nhãn, thẻ số, con dấu, tiêu đề), KHÔNG phải phụ đề. Trọng (cùng ngày, lượt 3):
    "sao sub né 1 bên vậy bro? ... chữ trong video chứ tôi không nói vietsub, sub đè lên người là no problem". Phụ đề video dài
    luôn giữa ngang, sát đáy, được phép đè lên người nhân vật; chỉ dời lên/xuống khi đè chữ hoặc đồ hoạ trên hình
    (short_cut.place_cue). Chữ trên hình thì không được đè thân nhân vật: board_long check báo, tự soát bằng mắt trước khi gửi.
  - board_long check báo lỗi hình nhân vật, đồ vật PNG không có nền trong suốt.

THAY ĐỔI 31/12 (Trọng: "tôi cần sau khi dịch xong kịch bản như này bạn hãy dóng vai đạo diễn thêm lần nữa, rà soát từ câu chữ
đoạn nào chưa oke thì viết sao cho nó value với user nhất nhé"): LƯỢT ĐẠO DIỄN RÀ LẠI là bước BẮT BUỘC cho MỌI kịch bản (clone, dịch,
viết mới), làm SAU khi viết hoặc dịch xong và TRƯỚC khi gửi Trọng duyệt (Bước 1). Cách làm: đọc lại từng câu như người xem lần đầu;
câu nào chung chung, khẩu hiệu, văn hoa, hoặc chỉ nói "nên làm" mà không nói "làm thế nào" thì viết lại thành việc làm được ngay,
ví dụ đời thường Việt Nam, hoặc con số dễ hình dung; lời hứa ở hook và các vòng mở ("nguyên tắc 50 sẽ làm bạn rưng rưng") phải
được trả đủ sức ở chỗ hứa; câu lặp ý thì cắt. Ghi vào nháp mục "Lượt đạo diễn rà lại" liệt kê từng chỗ đã sửa (trước, sau), số mới
tự tính lại, chi tiết nhân vật mới thêm. Chạy lại cửa `long_advisor.py check` sau khi rà. Đã rà lần đầu: video 50 nguyên tắc tiền bạc
(_299Qz-YoDI, 31/12, 18 chỗ sửa).

THAY ĐỔI 29/12 (Trọng: "giọng xịn luôn, từ giờ không dựng giọng free nữa"): BỎ bản nháp giọng free (Bước 3, 5) cho MỌI video.
Bảng phân cảnh đã duyệt (hoặc Trọng bảo cứ dựng) thì dựng thẳng bản chính giọng Gemini (Bước 6), không chờ "duyệt nháp".
`dung.json` có `"draft": true` là workflow `dialogue-render.yml` tự DỪNG ngay, không tốn lượt nào. Vẫn chừa key cho podcast
(`"reserve_keys"`). Dựng xong vẫn tự soát khung thật (nhánh `qc-frames`) trước khi gửi Trọng như mục THAY ĐỔI 28/12.
Tự soát khung thật video kinh tế VN (29/12) tìm ra 3 lỗi phụ đề và cắt cảnh, 2 lỗi đã sửa gốc trong code:
(a) phụ đề né đường kẻ không đầu mũi tên (sợi dây) nên bị đẩy lên đè thân nhân vật: `short_cut.overlay_boxes` không tính nét không đầu;
(b) 2 cụm phụ đề in chồng giờ nhau: `short_cut.long_sub_ass` cho cụm trước tắt trước khi cụm sau hiện (test `tests/test_board_subtitles.py`);
(c) cảnh riêng cho câu 3 chữ có lúc cắt trễ, chớp chưa tới 1 giây sau khi đã đọc xong: chưa rõ gốc, viết bảng thì gộp câu rất ngắn vào cảnh trước, neo chip bằng `at`.

THAY ĐỔI 28/12 (Trọng: "lỗi dựng cơ bản nè? sau làm kĩ hơn nhé", "soát lại 1 lượt trước khi gửi tôi bản phân cảnh, đừng có ỷ lại",
"nhớ luôn fix kích thước nhân vật phù hợp với khung hình nhé"). Áp cho MỌI video dài, mọi AI:
1. TỰ SOÁT BẢNG PHÂN CẢNH TRƯỚC KHI GỬI TRỌNG (bắt buộc, không ỷ vào việc Trọng duyệt để bắt lỗi):
   `python3 board_long.py review <kịch bản> <bảng> out/rv` ra tờ vẽ ĐÚNG CỠ video, lỗi bố cục khoanh đỏ; MỞ XEM TỪNG TỜ, từng cảnh:
   chữ/thẻ/đồ vật có đè mặt, thân nhân vật không, có lòi khung không, có chồng nhau không, nhân vật có vừa khung không, chữ trên hình
   có khớp câu đọc không. Sửa hết, chạy lại, xem lại. Xong mới ghi biên bản:
   `python3 board_long.py reviewed <kịch bản> <bảng> "đã xem N tờ, thấy..., sửa..."` (ghi `qc/board-review/<tên>.json`, máy chỉ ghi khi 0 lỗi).
   Workflow DỪNG gửi bảng phân cảnh khi thiếu biên bản hoặc bảng / kịch bản sửa sau lần tự soát.
2. Máy đo bố cục thật (`board_layout.py`, đo đúng như RigTest vẽ trên khung 1920x1080, tính cả máy quay đẩy vào):
   `board_long.py check` báo LỖI khi chữ, thẻ, số, dấu, ghim, đồ vật đè MẶT nhân vật; chữ đè THÂN quá 4% diện tích món;
   2 món chữ chồng nhau cùng lúc; món chữ lòi ngoài khung; món chữ nằm trong dải phụ đề (dưới 86% chiều cao).
   Tờ bảng phân cảnh giờ vẽ đúng cỡ video (trước 28/12 thẻ bài chỉ vẽ thành 1 viên chữ nhỏ nên không thấy thẻ đè mặt).
3. CỠ NHÂN VẬT vừa khung (máy tự áp lúc nạp bảng, `board_layout.fit_char`): thân nhìn thấy cao tối đa 68% khung (tính lúc máy quay
   đã đẩy vào cuối cảnh), thấy trọn chân, đỉnh đầu cách mép trên 3%, thân không lòi mép trái phải. `check` in dòng `TỰ CHỈNH cỡ nhân vật`
   cho mỗi nhân vật bị chỉnh: viết bảng mới thì đặt cỡ sẵn khoảng `h=0.74 đến 0.84, y=0.98` (tuỳ ảnh), đừng để máy phải chỉnh nhiều.
4. DỰNG XONG CŨNG TỰ SOÁT: workflow đẩy tờ khung hình THẬT (mỗi cảnh 1 khung gần cuối cảnh) lên nhánh `qc-frames`
   (`<tên kịch bản>/frames-*.jpg`). AI kéo về (`git fetch origin +qc-frames:refs/remotes/origin/qc-frames`) xem từng tờ.
   Video dài dựng bằng bảng tay KHÔNG tự gửi Telegram nữa (workflow in `GIỮ LẠI video chờ AI tự soát`): soát đạt thì AI chạy
   `resend-video.yml` với `run_id` của lượt dựng để gửi Trọng, kèm link xem nhanh. Muốn gửi ngay không chờ soát: `"send_now": true` (chỉ khi Trọng bảo).
5. Dòng thời gian (`tl`) có mốc là chữ (vd "Mua tiệm", "Năm 2: hoàn vốn"): trước 28/12 RigTest tính chữ trừ chữ ra NaN nên mốc dồn
   sai chỗ; giờ mốc không phải số thì chia đều. Mốc cuối dòng thời gian trước đây chỉ phóng tới 20% cỡ (gần như vô hình), chữ mốc
   bị xuống dòng từng chữ: đã sửa (mốc nào cũng đủ cỡ, chữ mốc không xuống dòng).
6. Món neo vào chữ CUỐI câu (số đếm, nhãn) trước đây bật ra sát lúc cắt cảnh: số chưa chạy xong (500 giờ mới tới 216), nhãn chưa kịp
   hiện. Giờ máy cho món hiện sớm nhất là 1,6 giây trước khi hết cảnh (`board_long.build_spec`), log in dòng `Cảnh báo: ... neo chữ sát
   cuối cảnh`. Viết bảng thì neo `at` vào chữ đầu hoặc giữa câu nói về con số, đừng neo vào chữ cuối câu.
   Số đếm còn được rút ngắn thời gian đếm khi cảnh ngắn, để luôn chạy tới số cuối trước khi cắt cảnh.
   Hai lỗi 5 và 6 chỉ thấy được ở khung thật (nhánh `qc-frames`), vì vậy bước tự soát sau khi dựng là bắt buộc.

THAY ĐỔI 13 ĐẾN 15/12 (AI nào vắng mấy ngày này: `git pull` rồi đọc mục này trước, chi tiết ở các mục được nhắc):
1. Video dài làm theo "bản thử 1" (Trọng chốt 15/12, bản Blender 2.5D bị loại): đọc trọn kịch bản, viết TAY bảng phân cảnh
   `boards/<tên>.py` bằng `board_kit.py`, dựng qua `board_long.py` + khuôn `RigTest`. Xem Bước 2b và mục 12.
2. Duyệt bảng phân cảnh trước khi dựng (luật 14/12): `dung.json` có `"storyboard": true` gửi tờ xem trước; Trọng duyệt thì ghi
   `"storyboard_ok"`. Workflow chặn nếu bảng hoặc kịch bản đổi sau khi duyệt (board_hash, fingerprint). Xem Bước 2b.
3. Đoạn kết like + đăng ký với avatar phù thuỷ: `board_long.with_outro` tự gắn từ câu CTA, máy tự đọc thêm "Yêu quý các bạn." sau câu CTA (22/12). Xem Bước 2b.
4. Penguin nhiều màu thân, tối đa 1 con thân đen; `board_long check` tự chặn. Xem mục 4.
5. KHÔNG giọng phòng thủ ("ví dụ minh hoạ", "không đảm bảo"...): nói thẳng con số. `video_lint` và `board_long check` tự báo. Xem mục 3.
6. Nhạc nền: `"music_level"` trong kịch bản (0.6 = nhỏ hơn mức chuẩn); cảnh intro thương hiệu thì nhạc tự nổi lên lúc giọng nghỉ
   sau câu chào kênh. Xem Bước 3 và mục 12.
7. Sửa lỗi nét đen lơ lửng trên đầu penguin khi đầu nghiêng (bản đồ méo hình phủ rộng hơn ảnh 10%). Test `tests/test_rig_head_edge.py`.
8. Lịch: NVDA dài 12:00 T7 19/12 (YouTube + TikTok), Short Buffett 1 đến 15 mỗi ngày 18:00 từ 15/12. Xem `scripts/posts/`.
9. Short cắt thẳng từ video dài: `short_cut.py` (dò mốc câu, cắt, logo, ảnh bìa) + kế hoạch `scripts/short-cuts/<tag>.json`. Xem Bước 7.
10. Đồng bộ tiêu đề TikTok và YouTube (luật 15/12): tiêu đề / dòng đầu caption TikTok trên vidIQ phải giống hệt `youtube.title`, đổi tiêu đề YouTube phải cập nhật lại TikTok. Xem Bước 7.
11. Vietsub video dài (Trọng chốt 15/12, sửa 19/12): phụ đề video dài in bằng `short_cut.burn_long_subs` sau khi Remotion dựng xong (RigTest không in phụ đề: trường subtitles từng bị `rig_test.build` làm rơi nên video dài trước 19/12 không có phụ đề). Công thức y hệt Short: cùng dòng kiểu chữ `sub_style`, cùng chia cụm `chunks`/`line_cues`, dàn trên cùng khung ngang 1080 (PlayRes 1080x608) nên cỡ chữ, viền, bề ngang dòng so với khung hình giống Short. Khác duy nhất: Short đặt phụ đề ở dải mờ dưới hình, video dài đặt sát đáy và TỰ NÉ chữ trên hình (`place_cue` đọc chip, số, dấu, ghim, thẻ tên, nhãn... trong rig-spec.json). Cụm phụ đề không được kết thúc bằng từ treo (`DANGLING`: &, và, của, là, of...). Tự kiểm `sub_check` chạy trước khi in, in dòng `KIỂM PHỤ ĐỀ` vào log và ghi `<video>-sub-check.txt`; còn lỗi thì sửa code, không vá tay. Tắt phụ đề bằng `"subtitles": false`. Short cắt từ video dài có thể bật `"aspect": "16:9"` trong plan để giữ 100% chiều ngang.
12. Mô tả YouTube chuẩn Gemini (Trọng chốt 16/12; từ 24/12 CHỈ cho VIDEO DÀI, Short theo "Luật mô tả SHORT" ở Bước 7): viết `seo_description` như đang train cho Gemini bên YouTube hiểu sâu ngữ cảnh để phân phối rộng nhất (chủ đề, thực thể, câu chuyện/con số cốt lõi, vấn đề người xem quan tâm, bài học và tệp khán giả phù hợp), rồi **bắt buộc tự review, chấm điểm và nâng cấp thêm 1 vòng nữa** để tối đa điểm phân phối trước khi chốt. Bỏ dòng "Nguồn:" và bỏ câu "không phải lời khuyên đầu tư" khỏi mô tả. Xem Bước 7.
13. Đồng bộ trọn quy trình cho AG (Trọng 16/12: "tôi cần đồng bộ quy trình dựng video hiện tại cho AG"): luật trong repo THẮNG mặc định
    riêng của từng AI (công cụ vẽ có sẵn, cách dựng quen tay). Bổ sung: mục 4 thêm luật ẢNH THẬT trước, không ảnh stock, và thứ tự nguồn vẽ
    ghi rõ cho mọi AI (Google Flow trên Chrome của Trọng trước, công cụ vẽ có sẵn trong app AI KHÔNG nằm trong chuỗi); Bước 7 thêm
    "Luật đăng bài" (bình luận mồi, caption không link...). Phiên chat nào chưa đọc repo (vd chat clone kịch bản) thì chưa được làm video.
14. TỰ SOÁT VÀ NÂNG CẤP PROMPT TRƯỚC KHI GỬI (Trọng chốt 19/12: "nghĩ xong promt thì thêm bước review kĩ để tìm cách nâng cấp
    nó lên rồi mới gửi"): MỌI prompt (vẽ hình Flow/Codex/ai_image, câu gửi đọc giọng, prompt sinh khác) viết xong phải đọc lại theo
    checklist, viết lại cho tốt hơn, chạy `prompt_review.py`, rồi mới gửi. Riêng Google Flow: MỌI prompt (không riêng penguin) phải qua
    bước DEEP THINKING nâng cấp (mục 4, bước 2: chủ thể, biểu cảm, bố cục, ánh sáng, phong cách, chi tiết, bối cảnh, loại bỏ) rồi mới vẽ. Code vẽ tự soát sẵn. Mỗi prompt chỉ vẽ ĐÚNG 1 ảnh trên Flow
    (chỉnh số ảnh mỗi lượt về 1, không vẽ đôi để so) để không hết credit Flow. Xem mục 4 "TỰ SOÁT PROMPT" và mục 12.
15. VIDEO DÀI KỂ LIỀN MẠCH, KHÔNG TÓM TẮT CHƯƠNG, KHÔNG CÂU BÀI HỌC (Trọng chốt 21/12 sau khi xem video Trump: "về sau xoá
    những phần tóm tắt chương và cả câu bài học cho người mới, hãy nghĩ ra những câu nối, chuyển tiếp để câu chuyện mạch lạc và cuốn
    hút hơn"): KHÔNG đọc tên phần thành tiếng, KHÔNG thẻ `chapter(...)` trong bảng, KHÔNG câu "bài học cho người mới", "bài học lớn
    nhất", "tóm lại". Thay bằng câu nối cuối mỗi đoạn (câu hỏi mở, nút thắt, "nhưng...", hé lộ chuyện sắp tới) và câu chuyển ở đầu
    đoạn sau, để người xem bị kéo sang đoạn kế. `heading` vẫn ghi trong kịch bản (bỏ chữ "Phần n:") chỉ để làm mốc chương YouTube.
    Code: `board_long.speak_headings` mặc định tắt (kịch bản cũ cần đọc tên phần thì ghi `"speak_headings": true`); `board_long check`
    báo LỖI khi còn thẻ chapter hoặc câu bài học/tóm tắt (`video_lint.lesson_issues`). Con số lạ, chuyện ngoài lề (vd memecoin)
    phải nối vào mạch truyện chính, không treo lửng ở đoạn kết như một lời rút ra.
16. BOT CỐ VẤN VIDEO DÀI (Trọng 25/12 "Áp dụng cả 9", bản "Cố vấn video dài cho Smart Penguin Insights"): `long_advisor.py` +
    sổ tay `scripts/long-advisor/playbook.md` (cùng khung bot cố vấn Short). Video dài mới: hook 30 giây (tối đa khoảng 90 chữ trước
    lời hứa), 1 câu hỏi lớn xuyên video, dài 8 đến 12 phút, khung tiêu đề mới (hạn chế dấu hỏi, bỏ "Tóm tắt", "(bài học...)"),
    2 cụm chủ đề, cửa `long_advisor.py check` 0 LỖI trước khi gửi nháp, đo 48 giờ và 7 ngày, 3 lời khuyên mỗi Chủ nhật, 2 đến 3 cặp
    tiêu đề + bìa để Trọng thử A/B. Chi tiết: mục 3 "BOT CỐ VẤN VIDEO DÀI".
17. HỌC TỪ 10 VIDEO DÀI THÀNH CÔNG, CHỈ ĐO VIDEO LÀM THEO BÀI HỌC, 2 BOT CỐ VẤN ĐỘC LẬP (Trọng 26/12): máy xem trọn 10 video dài
    thành công cùng phân khúc (Atlas Napkin Buffett 683 nghìn view của kênh 5 nghìn sub, Bò và Gấu Vingroup, Chú Béo, MrBeast,
    Chick-fil-A...), bài học vào sổ tay mục 4 và cửa `long_advisor.py check`: lời hứa trước giây 45 (được là 1 câu hỏi lớn),
    mạch có cú ngã, thoại chen `voice_lines` mỗi 45 đến 120 giây, kết vòng về con số hoặc hình ảnh ở hook + câu hỏi bình luận cụ
    thể, đổi hình mỗi 2 đến 4 giây, con số hiện thành nhãn đúng lúc đọc. Trọng 26/12: "giờ chỉ học từ video thành công và áp dụng,
    đợi video đầu tiên được áp dụng test thành quả rồi cải tiến tiếp": bot KHÔNG chấm video dài cũ, chỉ đo video trong
    `scripts/long-advisor/theo-doi.json` (thêm bằng `long_advisor.py track` khi đặt lịch). Trọng 26/12: "bot cố vấn dài và short là
    tách biệt đừng học nhầm ông này cắm ông nọ nhé", "đây là 2 cố vấn độc lập": 2 bot không import nhau, sổ tay, dữ liệu, bài học
    lưu riêng. Hậu kỳ (Trọng 26/12 "học cả cách hậu kì"): Bước 7 mục "HẬU KỲ VIDEO DÀI". Chi tiết: mục 3 "BOT CỐ VẤN VIDEO DÀI".

Mục tiêu đồng bộ: một AI hết credit thì Trọng mở AI còn lại, dán prompt ở mục 10, và làm tiếp đúng chỗ dở
mà không phải giải thích lại gì.

---

## 1. Chủ dự án và cách nói chuyện

- Chủ dự án: Trọng, không có nền code (vibe coding). Luôn trả lời TIẾNG VIỆT dễ hiểu, giải thích từng bước,
  thuật ngữ thì giải thích ngắn ngay bên cạnh.
- Kênh: Smart Penguin Insights (YouTube + Facebook), định vị "Đầu tư dễ hiểu cho người mới", nhắm newbie và Gen Z.
  Chủ đề: crypto, chứng khoán, tiền bạc, vĩ mô, bài học đầu tư.
- Podcast hằng ngày Trạm Podcast Crypto CHỈ có trên web (trampodcast.pages.dev) và Telegram. Trọng đã xoá kênh YouTube podcast 23/12/2026: KHÔNG BAO GIỜ đăng podcast lên YouTube nữa, ở bất kỳ kênh nào, không nối RSS, không tạo lại kênh.
- Repo: GitHub `LHTrong0322/trampodcast`, nhánh `main`. Dữ liệu (bài học, review) ở nhánh `podcast-data`.
  Bản trên Mac: `~/Desktop/trampodcast-mascot` (Claude) và `~/.gemini/antigravity/scratch/trampodcast` (Antigravity).
  Hai bản là 2 bản sao của CÙNG một repo: GitHub là bản gốc, luôn `git pull` trước khi làm (mục 9).

## 2. Luật cứng (vi phạm là Trọng trả bài)

1. TUYỆT ĐỐI không dùng dấu gạch dài (em dash, en dash) ở bất cứ đâu: lời đọc, chữ trên hình, commit, file, caption.
   Dùng dấu phẩy hoặc dấu hai chấm.
2. KHÔNG tự đăng gì lên YouTube, Facebook, TikTok, không xoá video, không đổi secret khi Trọng chưa nhắn rõ.
   Việc gì không hoàn tác được: hỏi Trọng trước.
3. Không bịa số liệu. Thiếu số thì ghi `[PLACEHOLDER: cần số X]` và hỏi Trọng.
4. Video có giọng dựng trên GitHub Actions (Mac không có key và ffmpeg của pipeline). Mac chỉ để viết, kiểm, thử nghiệm.
5. Mỗi kịch bản là riêng biệt: KHÔNG mở kịch bản cũ trong `scripts/` hay `script_extractor/rewritten_scripts/`
   ra làm mẫu, không dùng lại tên nhân vật của series khác. Được đọc `scripts/TEMPLATE-approved.json` (khuôn định dạng).
6. VÙNG ĐỎ (pipeline podcast 5:00 sáng và đăng bài): `podcast.py`, `news_flash.py`, `insight*.py`, `social_*.py`,
   `.github/workflows/`. Sửa vùng đỏ phải: nói Trọng rủi ro + cách quay lại TRƯỚC khi sửa, được Trọng OK,
   rồi ghi `CẦN SOÁT` vào PHOI-HOP.md để AI kia soát lại.
7. Code ngoài vùng đỏ: AI nào cũng được sửa khi cần cho video, nhưng sửa nhỏ, đúng chỗ, ghi vào PHOI-HOP.md
   kèm `CẦN SOÁT`. Không `git add -A` / `git add .`, chỉ add đúng file mình sửa.
8. Không chờ lệnh chạy lâu. Lệnh nào quá vài chục giây thì chạy nền rồi kiểm lại sau.
9. Video dài (Trọng chốt 14/12, "cho anh duyệt bảng phân cảnh trước khi dựng ... hãy áp dụng nhé"): Trọng duyệt
   BẢNG PHÂN CẢNH trước MỌI lượt dựng (nháp hay bản chính). Workflow tự chặn lượt dựng `"visual": "long"` thiếu
   `"storyboard_ok"`. Cách làm: Bước 2b. Từ 15/12 bảng phân cảnh do AI tự tay viết theo vibe bản thử 1 (không để bot
   chọn cảnh), dựng khuôn RigTest.

## 3. Luật nội dung kịch bản

### Từ ngữ
- Dùng: "insider" (không "người trong cuộc"), "retail" (không "nhỏ lẻ"), "unlock" (không "mở khoá"),
  "revenue" hoặc "doanh thu" (không "lợi nhuận").
- Từ chuyên ngành giữ tiếng Anh: buyback, unlock, revenue, tokenomics, holder, overhang, low float...
- Viết tắt phổ thông dùng nguyên, không giải thích: FDV, DCA, TVL, VC, ETF, ATH, APY, TGE, DEX, CEX, KOL.
- Cấm từ mồi scam: x100 chắc chắn, giveaway, gửi coin nhận lại, airdrop miễn phí, lãi đảm bảo.
- Không hô hào mua bán.
- Không nhắc, không chia sẻ bot trading riêng của Trọng trong video; số backtest của bot chỉ được dùng làm dữ liệu thô để vẽ biểu đồ.
- KHÔNG GIỌNG PHÒNG THỦ (Trọng chốt 15/12: "lần sau các video cũng không được phòng thủ nữa nhé, cứ tự tin bung lụa";
  "bỏ ví dụ minh hoạ mà nói luôn con số", "không cần phòng thủ quá, cứ tự tin mà chém gió + cook"). Lời đọc và chữ trên hình
  nói thẳng, chắc giọng: "giờ đã thành hơn 5 tỷ đồng", không "giả định... có thể... ví dụ minh hoạ, không đảm bảo".
  Bỏ cả kiểu "nếu lãi 10% một năm" (Trọng: "Bỏ hẳn"). `video_lint.py` và `board_long.py check` báo lỗi khi gặp cụm rào đón.
  Từ cấm mồi scam ở trên vẫn giữ.
- KHÔNG NÊU NGUỒN TRONG KỊCH BẢN VÀ VIDEO (Trọng chốt 22/12: "luôn luôn bỏ mọi source trong kịch bản và video của tôi nhé"): lời đọc và chữ trên hình
  không có câu kiểu "theo Bộ X", "theo khảo sát Y", "nguồn: Z"; nói thẳng con số. File nháp gửi Trọng cũng không kèm mục nguồn.
  Nguồn chỉ ghi ở ghi chú làm việc của AI (để tự kiểm số), không đưa vào kịch bản, video, mô tả.
- Câu "không phải lời khuyên đầu tư" và dòng "Nguồn:": KHÔNG đọc lên và KHÔNG ghi vào mô tả video (Trọng chốt 16/12: bỏ khỏi mô tả cả video dài lẫn Short; `publish_plan.py` đã bỏ). `script_bot.py` và `script_review.py` chặn câu này trong lời đọc.
- Kịch bản viết chữ số (phụ đề hiện `9`), máy đọc tự chuyển số sang chữ (`vi_num.py`).
- Câu ngắn, ví dụ đời thường, câu hỏi bắc cầu giữa các phần. Mỗi câu mang 1 điều mới, câu lặp/đệm thì bỏ.

### Số liệu real time
- Giá, vốn hoá, báo cáo: kéo TRỰC TIẾP lúc viết, ghi ngày kéo cạnh số trong nháp, kéo lại trước khi dựng.
- Giá cổ phiếu/coin: `curl -A "Mozilla/5.0" "https://query1.finance.yahoo.com/v8/finance/chart/<MÃ>?range=2y&interval=1d"`
  (coin dùng mã kiểu `BTC-USD`). Vốn hoá: companiesmarketcap.com. Báo cáo công ty: thông cáo + 8-K trên sec.gov.

### Hook và giữ chân
- SHORT (Trọng chốt 10/12: theo khung của Antigravity; độ dài sửa 25/12 theo bot cố vấn Short, Bước 7):
  - Short 1 ý, 1 con số: nhắm 20 đến 40 giây. Trọn 1 câu chuyện có lời hứa ngay câu đầu: 60 đến 90 giây (tối đa 3 phút).
    Trọn vẹn 1 bài học hoặc 1 công thức áp dụng được ngay.
    Không cắt cụt ý chỉ để ép ngắn, không nhảy cóc làm người xem ngơ ngác.
  - Giây 0: `hook_screen` TỐI ĐA 8 TỪ, có 1 con số hoặc 1 tên lớn hoặc 1 nghịch lý.
  - Câu nghe đầu tiên đọc ngay giây 0, là highlight đắt nhất. CẤM mở bằng lời chào, logo, tên tác giả, @handle.
  - VÒNG LẶP 0 GIÂY: câu cuối nối mượt về câu mở để video lặp.
- CÀI SẴN CÂU MỞ CHO SHORT TRONG KỊCH BẢN VIDEO DÀI (Trọng duyệt 25/12, đề xuất 5): Short cắt từ chính giọng video dài, nên
  mỗi phần lớn của kịch bản phải mở bằng 1 câu TỰ ĐỨNG ĐƯỢC (không "Nhưng", "Đúng lúc đó", "Thứ hai", "Ông ấy"...) có con số,
  nghịch lý hoặc câu hỏi, ví dụ "Tỷ phú 150 tỷ đô, bữa sáng chưa từng quá 3,17 đô." Mỗi phần kết bằng 1 câu chốt khép trọn ý.
  Câu nối, chuyển tiếp (luật 21/12) đặt TRƯỚC câu mở đó (cuối phần trước), để Short cắt từ câu mở không dính câu nối.
- VIDEO DÀI (Trọng 25/12, thay dòng cũ "khoảng 4 phút, evergreen 6 đến 8 phút"): mục tiêu 8 đến 12 phút (khoảng 1.500 đến
  2.250 chữ); dài hơn chỉ khi đoạn nào cũng có lý do giữ người xem. Video clone theo luật từng video Trọng chốt.
  - 30 giây đầu = Hook (kết quả hoặc nghịch lý có con số, KHÔNG mở bằng bối cảnh năm tháng) + LỜI HỨA cụ thể ("Hết video này,
    bạn sẽ biết..."), tối đa khoảng 90 chữ trước lời hứa.
  - 1 câu hỏi lớn hoặc quyết định trung tâm xuyên video, các đoạn nối theo nhân quả; video danh sách có câu chuyện khung chạy suốt.
  - Lời chào SAU lời hứa, đúng 1 câu: "Chào mừng mọi người đã quay trở lại với Smart Penguin Insights".
  - HỌC TỪ 10 VIDEO DÀI THÀNH CÔNG (26/12, sổ tay mục 4, ghi chép từng video ở `scripts/long-advisor/study/`):
    lời hứa xong trước giây 45, có thể là 1 câu hỏi lớn ("Vậy làm thế nào một cậu bé giao báo biến 100 đô thành 150 tỷ đô?");
    kể theo dòng thời gian, có CÚ NGÃ thật trước khi thắng, không chen đoạn "N sự thật" lạc chuyện; THOẠI CHEN: chim cánh cụt ngây
    thơ hỏi, chim cánh cụt chuyên gia đáp 1 câu gọn, cứ 45 đến 120 giây, dùng để giải thích thuật ngữ (ghi vào `voice_lines` giọng
    riêng, câu khớp nguyên văn); KẾT VÒNG: quay về con số hoặc hình ảnh ở hook, chốt bằng con số so sánh, rồi 1 câu hỏi bình luận cụ
    thể hỏi trải nghiệm thật; câu ngắn, động từ mạnh, mỗi con số kèm phép so sánh đời thường (bao nhiêu bát phở, bằng 3 hãng cộng lại).
  - Bố cục: Hook + lời hứa, Mở đầu, các đoạn kể liền mạch nối nhau bằng câu chuyển tiếp, Kết (câu hỏi bình luận + màn CTA like + đăng ký). Không tóm tắt chương, không câu bài học (luật 21/12, mục 15).
- Tiêu đề (Trọng 25/12, thay dòng cũ "trộn câu khẳng định có số với câu hỏi"): dưới 70 ký tự; ưu tiên khung "tên lớn + động từ
  mạnh + con số", "biến X thành Y", "điều không ai kể"; HẠN CHẾ kết bằng dấu hỏi (nhóm này chỉ 0,82 lần mức trung bình trong
  nghiên cứu hơn 4 triệu video của vidIQ); KHÔNG "Tóm tắt...", KHÔNG "(bài học cuối cùng)".
- TIÊU ĐỀ NGẮN ĐI CÙNG ẢNH BÌA (Trọng 23/12: "sau title video viết ngắn gọn kết hợp với thum gây tò mò nhé"): tiêu đề ngắn gọn,
  đọc chung với chữ trên ảnh bìa thành một câu đố gây tò mò, KHÔNG lặp lại chữ đã có trên bìa (bìa nói con số / nghịch lý, tiêu đề hé
  một ý khác để người xem phải bấm). Luôn đưa 2 đến 3 tiêu đề cho Trọng chọn kèm ảnh bìa.
  Video CLONE: Trọng 23/12 dặn tiêu đề giữ đúng bản dịch tiêu đề gốc, không bịa hay đổi. Hai luật vướng nhau ở video clone thì HỎI Trọng.
- Mỗi video thuộc 1 series (Tư duy làm giàu, Crypto cho người mới, Macro 60 giây, Insider đang mua gì, Unlock tuần này...).

### BOT CỐ VẤN VIDEO DÀI (Trọng duyệt 25/12: "Áp dụng cả 9")
Trọng 25/12: "tôi cần cả bot cố vấn cho video dài luôn, hãy research những video thành công và so sánh với những video dài đã
push trên kênh, nghiên cứu (cả thuật toán) để đưa ra những lời khuyên cho bot đạo diễn dựng video dài khi cần và cả cho tôi";
"cố vấn này cần hiểu thuật toán, hành vi user và cách đọc + research những video thành công để đúc kết".
Lý do: video dài giữ chân ổn (xem trung bình 27,7 đến 41,1%) nhưng chỉ 29 đến 374 view: yếu ở tiêu đề, hook dài, chủ đề rời.
- Sổ tay `scripts/long-advisor/playbook.md` (AI nào viết kịch bản, bảng phân cảnh, tiêu đề + bìa video dài cũng ĐỌC TRỌN trước):
  mục 1 thuật toán, mục 2 hành vi người xem, mục 3 9 luật Trọng duyệt (chỉ sửa khi Trọng chốt), mục 4 mẫu video dài thành công
  cùng phân khúc, mục 5 kết quả video dài của kênh. Mục 4, 5 do bot tự viết lại.
- 9 luật (chi tiết mục 3 sổ tay): (1) hook 30 giây; (2) 1 câu hỏi lớn; (3) 8 đến 12 phút; (4) khung tiêu đề mới; (5) 2 cụm chủ
  đề: huyền thoại đầu tư và tỷ phú, tiền lương và làm giàu của người trẻ Việt; mỗi video dài có Short cùng chủ đề trỏ sang, có
  playlist và màn hình kết thúc trỏ video cùng cụm; (6) bot chấm trước khi gửi Trọng; (7) đo 48 giờ, 7 ngày, 3 lời khuyên mỗi
  tuần; (8) workflow chỉ đọc; (9) 2 đến 3 cặp tiêu đề + bìa để Trọng thử A/B.
- Cửa luật cứng, không cần key, AI nào cũng chạy (Mac được): `python3 long_advisor.py check --draft scripts/<ten>-draft.md`
  (nháp) hoặc `--script scripts/<ten>-approved.json [--board boards/<ten>-approved.py]`. LỖI: thiếu lời hứa, hook quá 90 chữ trước
  lời hứa, quá 20 phút, tiêu đề "Tóm tắt"/"(bài học...)", câu bài học/tóm tắt, giọng phòng thủ, nêu nguồn, gạch dài. CẢNH BÁO:
  mở bằng bối cảnh năm, quá 12,5 phút, tiêu đề kết bằng dấu hỏi hoặc quá 70 ký tự, hơn 10 đoạn, đoạn mở bằng câu cần ngữ cảnh,
  nhiều đoạn thiếu câu nối, bảng phân cảnh hơn khoảng 13 giây (40 chữ) không đổi hình, video từ 6 phút không có thoại chen
  (`voice_lines`), câu trong `voice_lines` không khớp lời đọc. GỢI Ý (26/12, bài học 10 video thành công): thoại chen thưa, kết chưa
  quay về con số ở hook, kết chưa có câu hỏi bình luận, đoạn "N sự thật" chen giữa chuyện, câu dài trung bình quá 22 chữ, bảng phân
  cảnh trung bình quá khoảng 4 giây mới đổi hình, dưới 60% lần nhắc số có nhãn số bật đúng lúc đọc. Lời hứa dạng câu hỏi lớn được
  nhận. Clone: luật hook, độ dài, tiêu đề, thoại chen hạ xuống cảnh báo hoặc gợi ý.
  Máy đoán câu nối bằng từ khoá nên có thể báo nhầm: đọc lại, câu nối đã có thì bỏ qua.
- Vòng 1 `script_review.py` (script-review.yml) với nháp video dài tự đọc sổ tay + chạy cửa trên; còn LỖI thì không qua.
  `board_long.py check` in thêm dòng `CỐ VẤN` (nhịp bảng phân cảnh, lỗi kịch bản), không chặn dựng vì kịch bản đã duyệt.
- Bot Gemini chấm sâu + 3 cặp tiêu đề, bìa: `long-advisor.yml` bấm tay mode `advise`, script = file nháp hoặc JSON
  (board tuỳ chọn): chấm 8 tiêu chí (hook_30s, cau_hoi_lon, cau_noi, do_dai, tieu_de_bia, cum_chu_de, thoai_chen, ket_vong), từ 8 điểm và hook_30s từ 8
  mới đạt, gửi Telegram việc sửa + 3 cặp tiêu đề + bìa + 3 chủ đề kế tiếp. Chỉ đề xuất, không sửa file.
- CHỈ HỌC TỪ VIDEO THÀNH CÔNG, CHỈ ĐO VIDEO LÀM THEO BÀI HỌC (Trọng 26/12: "giờ chỉ học từ video thành công và áp dụng, đợi video
  đầu tiên được áp dụng test thành quả rồi cải tiến tiếp"): bot KHÔNG chấm, không rút bài học từ video dài cũ của kênh (chưa có data
  thật kiểm chứng). Danh sách theo dõi `scripts/long-advisor/theo-doi.json` đang TRỐNG. Khi đặt lịch video dài đầu tiên làm theo bài
  học (kịch bản qua cửa check và bài học sổ tay mục 4), AI đặt lịch chạy `python3 long_advisor.py track --id <yt id> --title "..."`
  rồi commit file đó. Sổ tay mục 5 ghi "chờ video đầu tiên" cho tới khi có số liệu.
- Tự học: `long-advisor.yml` mỗi ngày 9:30 VN chạy `measure`: CHỈ video trong danh sách theo dõi tới mốc 48 giờ hoặc 7 ngày (view,
  % xem trung bình, % còn xem sau 30 giây, nguồn view, đăng ký mới; dưới 60% sau 30 giây, dưới 30% xem trung bình, hoặc Trang chủ +
  Đề xuất dưới 40% thì cảnh báo). Danh sách trống hoặc hôm nay không video nào tới mốc: không nhắn Telegram. Đo tay `--ids` video
  cũ thì xem được số nhưng không lưu để học. Chủ nhật 10:30 VN chạy `research` (YouTube Data API tìm video dài view vượt xa số sub
  kênh, Gemini xem 150 giây đầu + mục lục, viết lại mục 4; mục 5 chỉ từ video làm theo bài học; 3 lời khuyên dựa trên video thành
  công, không chê video cũ). `study --ids a,b` (bấm tay) cho máy xem TRỌN video thành công, ghi `scripts/long-advisor/study/<id>.json`.
  `postprod --ids a,b` (bấm tay) học hậu kỳ: tiêu đề, bìa, mô tả, chương, thẻ, bình luận của kênh, giờ đăng, 30 giây cuối, ghi
  `scripts/long-advisor/postprod/<id>.json`.
  Đã xem lưu `scripts/long-advisor/research.json`. CTR (tỷ lệ bấm) YouTube API không trả: xem trong Studio.
- 2 BOT CỐ VẤN ĐỘC LẬP (Trọng 26/12: "bot cố vấn dài và short là tách biệt đừng học nhầm ông này cắm ông nọ nhé", "đây là 2 cố
  vấn độc lập"): `long_advisor.py` và `short_advisor.py` không import nhau. Video dài: sổ tay, dữ liệu đo, bài học ở
  `scripts/long-advisor/`, workflow `long-advisor.yml` chỉ ghi thư mục đó, measure bỏ mọi video từ 3 phút trở xuống. Short: ở
  `scripts/short-cuts/_co-van/`, workflow `short-advisor.yml`. Phần dùng chung DUY NHẤT là ống gọi Gemini `advisor_gemini.py`
  (không chứa sổ tay, luật hay dữ liệu) và token YouTube đọc số liệu. Test chặn: `tests/test_advisor_tach_biet.py`.
- Mọi đề xuất của bot vẫn qua Trọng: Trọng duyệt kịch bản, bảng phân cảnh như cũ; bot không đăng, không đổi lịch, tiêu đề, bìa.

### Góc nhìn kênh
- Góc nhìn riêng chỉ lấy từ `qc/kho_loi.md`. Không dòng nào hợp thì ghi "Lõi đề xuất: ..." để Trọng chốt.
- Đọc `qc/qc_script.md` (ví dụ Trọng đã chê) trước khi viết.

### Clone kịch bản
- Làm theo `script_extractor/MASTER_PROMPT_CLONE.md` (lệnh `./se` trong `script_extractor/`).
- Video nước ngoài (Trọng 22/12, thắng các dòng cũ): bám gốc tới đâu là Trọng chốt TỪNG VIDEO, chưa rõ thì hỏi Trọng trước khi viết.
  Ví dụ cùng ngày 22/12: Trump (npwJIgskbpk) dịch sát y hệt gốc, không sửa số, chỉ thêm đoạn Trọng dặn (ngân hàng cứu Trump, memecoin);
  Gen Z Trung Quốc (to3Y7ConpH8) viết lại dễ hiểu, thêm giá trị, kết hướng về Gen Z Việt Nam. Đoạn kênh thêm thì đánh dấu khi gửi duyệt.
- Video tiếng Việt: chỉ học khung, viết lời mới, `./se overlap` dưới 10%.

## 4. Luật HÌNH

Khuôn kể chuyện kiểu Lóng (`docs/khuon-ke-chuyen.md`): giọng kể ngoài khung, câu nào cũng có hình riêng,
món bật ra đúng lúc nói tới. Đạo diễn: `story_bot.py`. Chấm khung: `story_review.py` (chấm TRƯỚC khi đọc giọng).
VIDEO DÀI từ 15/12: AI tự tay viết bảng phân cảnh theo vibe bản thử 1 (Bước 2b), dựng khuôn RigTest; bot đạo diễn
`story_bot.py` chỉ còn cho Short và đường cũ dự phòng.

- Hình phải đúng người, vật, LOGO được nhắc. Món thiếu thì vẽ thêm (`draw_kit.py`), không dùng món na ná.
- Mọi nhân vật (kể cả người thật như Buffett) vẽ thành penguin kiểu Pudgy NFT: đầu vòm tròn, mặt trắng,
  mắt chấm xa nhau, má hồng, mỏ cam nhỏ, viền đen dày, mỗi con 1 màu thân + 1 món đặc trưng. Trọng có giấy phép Pudgy.
  Tất cả nhân vật trong video phải chuẩn vector penguin 2D phẳng sắc nét, viền đen đều, đúng tỉ lệ Pudgy, tuyệt đối không làm ẩu (Trọng chốt 17/12).
- PENGUIN NHIỀU MÀU (Trọng chốt 15/12: "vẽ penguin vector thì nhiều màu đa dạng lên nhé, sao cứ 1 màu mãi thế"):
  mỗi nhân vật MỚI một màu thân riêng như bộ NFT (bạc hà, tím nhạt, hồng, xám ấm, xanh trời, nâu, vàng bơ, đỏ san hô, teal, đào).
  KHÔNG vẽ thân đen hay xanh đen cho nhân vật mới. Mọi dáng của cùng 1 người giữ đúng 1 màu. Prompt vẽ (Flow hay code) luôn ghi rõ
  "BODY FEATHER COLOR <màu> (not black, not navy)"; code lấy màu từ `draw_cast.body_color(tên)`. Ghi màu vào `"body"` của mục đó
  trong `kit.json` (và `"who"` nếu tên file không bắt đầu bằng tên người). `board_long.py check` báo LỖI khi 1 video có hơn 1 nhân vật
  thân đen/xanh đen, báo cảnh báo khi 2 nhân vật khác nhau trùng màu thân hoặc chưa ghi màu. Linh vật Smart Penguin giữ màu thương hiệu.
- ẢNH THẬT TRƯỚC, KHÔNG ẢNH STOCK (Trọng chốt, ảnh stock "quá tệ"): logo, sản phẩm, người, biểu đồ, sự kiện thật thì tìm ảnh thật đúng chủ đề
  (trang chính thức, thông cáo, Wikimedia...) hoặc vẽ lại số liệu thật thành biểu đồ. Không dùng ảnh stock kiểu Shutterstock/Pexels/Unsplash
  minh hoạ chung chung. Chỉ khi không có ảnh thật nào hợp (và với cảnh kể chuyện có linh vật) mới vẽ bằng AI (Trọng OK từ 02/12).
  Món đã có trong `assets/kit/` + `assets/cast/` thì dùng lại trước (bot có giới hạn số lần lặp), thiếu mới vẽ thêm.
- NGUỒN VẼ (Trọng chốt 11/12, nhắc lại 16/12 cho mọi AI): hình còn thiếu vẽ bằng GOOGLE FLOW TRƯỚC (flow.google.com, trên Chrome của Trọng
  đã đăng nhập sẵn: Claude dùng Browser pane / Chrome của Trọng, AG dùng trình duyệt của AG trên Mac nếu có, không có thì ghi `CẦN CLAUDE`
  vào PHOI-HOP kèm danh sách món cần vẽ + prompt), Nano Banana 3, kèm ảnh `assets/cast/pudgy_nft_ref.png` làm tham chiếu, free theo credit
  tháng của Flow. Flow hết credit mới đến Codex (gói Plus), rồi Cloudflare/Vercel/Gemini theo `ai_image.py`. Flow không có API nên bot
  trên GitHub Actions vẫn đi theo chuỗi cũ. Công cụ vẽ có sẵn trong app AI (vd `image-generator` của Antigravity) KHÔNG nằm trong chuỗi:
  chỉ dùng khi Trọng nhắn OK cho lần đó.
  Prompt viết xong KHÔNG gửi ngay: làm bước "TỰ SOÁT PROMPT" ngay dưới rồi mới dán vào Flow.
  Ảnh Flow rộng 512, có dấu sao Google ở góc dưới phải: phải xoá dấu sao, tách nền trong suốt, resize 768 rồi mới vào `assets/kit/props/`.
  Không dùng vidIQ để gen ảnh (tốn credit riêng của Trọng).
- TỰ SOÁT PROMPT TRƯỚC KHI GỬI (Trọng chốt 19/12, cho Claude Code, Claude app, AG như nhau; không tốn lượt Gemini):
  1. Viết nháp prompt.
  2. DEEP THINKING NÂNG CẤP (Trọng chốt 19/12: "lần đầu viết promt xong phải deep thinkink để nâng cấp lên rồi mới push"; áp cho
     MỌI prompt vẽ trên Google Flow: nhân vật, phông, đạo cụ, ảnh bìa, logo, cảnh không có penguin cũng vậy). Bản viết lần đầu KHÔNG
     bao giờ là bản gửi. Suy nghĩ kỹ từng mặt rồi viết lại:
     a. Chủ thể: vẽ cái gì, đúng người, vật, logo, bối cảnh của câu đang đọc chưa (không món na ná).
     b. Hành động và biểu cảm: đang làm gì, cảm xúc có khớp nghĩa câu không (tin xấu không cười).
     c. Bố cục và góc nhìn: 1 chủ thể chính, đặt ở đâu, góc nào, nhìn rõ ở khung nhỏ trên điện thoại.
     d. Ánh sáng và màu: tông màu hợp cảm xúc cảnh, nhân vật nổi khỏi nền.
     e. Phong cách: đúng style bản thử 1 (vector 2D phẳng, viền đen đều); có penguin thì nét Pudgy, nhiều màu, ghi `BODY FEATHER COLOR`.
     f. Chi tiết cụ thể: thay chữ mơ hồ (beautiful, nice, something) bằng chất liệu, màu, dáng, đạo cụ nói lên ý câu chuyện.
     g. Bối cảnh và nhất quán: tiền đúng nước (chuyện Việt là polymer VND 500k/200k, chuyện Mỹ là đô), nhân vật giống các cảnh trước
        (cùng màu, cùng món đặc trưng, kèm ảnh mẫu), phông hợp nơi chốn.
     h. Loại bỏ: chữ lạ (No text, no letters, no numbers, no watermark), chi tiết thừa, ý mâu thuẫn nhau.
     Ghi ra ít nhất 3 điểm nâng cấp cụ thể so với bản đầu, rồi VIẾT LẠI prompt. Đọc lại bản mới một lượt nữa: còn chỗ nào tốt hơn được
     thì sửa tiếp, hết mới sang bước 3.
  3. Chạy `python3 prompt_review.py hinh "<prompt đã nâng cấp>" --kind prop|person|set --body "<màu>" --currency VND --tool flow --tag <tên video>
     --ban-dau "<bản viết lần đầu>" --nang-cap "điểm 1; điểm 2; điểm 3"` (thiếu 3 điểm nâng cấp thì lệnh báo CẦN SỬA TAY)
     (nhiều prompt: `python3 prompt_review.py file prompts.json --tag <tên video>`). Lệnh tự sửa chỗ sửa được (gạch dài, màu thân,
     loại tiền, không chữ, bố cục, nền trắng để tách nền), in "CẦN SỬA TAY" cho chỗ phải nghĩ lại, in BẢN GỬI ĐI và ghi log trước/sau
     vào `qc/prompt-log/<tên video>.jsonl` (commit cùng hình để Trọng xem được). Mã thoát 1 = còn cảnh báo: sửa rồi chạy lại,
     hoặc ghi lý do giữ nguyên vào PHOI-HOP.
  4. Dán BẢN GỬI ĐI vào Flow và vẽ ĐÚNG 1 ẢNH (Trọng chốt 19/12: "chỉ tạo 1 ảnh chứ không phải double ảnh lên làm hết credit
     ggflow nhanh"). Trước khi bấm vẽ, mở cài đặt của Flow, chỉnh số ảnh mỗi lượt (Outputs per prompt) về 1 nếu đang để 2 hoặc 4.
     Mỗi prompt bấm vẽ 1 lần. Nâng cấp là ở PROMPT trước khi vẽ, không vẽ 2 bản để so, không vẽ lại chỉ để chọn bản đẹp hơn.
     Chỉ vẽ lại khi hình hỏng thật (sai người, sai món, sai màu thân, có chữ lạ, méo): sửa prompt, soát lại từ bước 2, rồi vẽ lại 1 ảnh.
  Code tự vẽ (`draw_cast.codex_draw`, `ai_image.generate`) đã tự soát ngay trước khi gửi (log `assets/kit/logs/prompt-review.jsonl`,
  tắt: `PROMPT_REVIEW=0`). Prompt sinh khác (prompt gửi Gemini viết kịch bản, SEO, bot chấm...): cùng tinh thần, viết xong tự hỏi
  "mục tiêu rõ chưa, đủ luật repo chưa, định dạng đầu ra rõ chưa, có ví dụ chưa, cách nào ra kết quả tốt hơn" rồi viết lại mới dùng.
- Bộ `pudgy_*` (38 penguin vector kiểu NFT, cờ `person` trong `kit.json`): bot đạo diễn thấy mô tả có câu "dùng khi nói ..." để chọn đúng con
  theo câu đang đọc (vd thợ lặn cho mua đáy, thẩm phán cho SEC, cướp biển cho hack). Mỗi video tối đa 2 đến 3 con. Con ghi "chỉ dùng khi nói"
  (CEO NVIDIA, Buffett) chỉ dùng khi lời đọc nhắc đúng người đó. Thêm con mới thì viết luôn câu "dùng khi nói ..." vào `vi` trong `kit.json`.
- Số liệu luôn kèm 1 hình minh hoạ đúng nghĩa. Số trống trơn là tệ.
- Chỉ vẽ món hợp chủ đề kênh (không xe cộ, thể thao, nấu ăn).
- Mỗi video có phông/cảnh MỚI hợp nội dung; 2 video đăng liền nhau không lặp phông quen.
- Mọi video mới (Trọng chốt 17/12): các phông cảnh, nhân vật, đạo cụ mới đều phải vẽ bằng **Google Flow** để đảm bảo prompt và hình ảnh phù hợp sát bối cảnh của video đó; không dùng lại bộ phông/đồ cũ trước video NVIDIA (12/12).
- KIỂU NHÃN CHỮ linh hoạt theo nội dung (Trọng chốt 10/12), chọn ở trường `label_style` trong kịch bản, ghi trong nháp cho Trọng thấy:
  `clean` (mặc định: nền tối, chữ sạch, hợp nội dung nghiêm túc, số liệu, nhân vật lớn) hoặc `sticker` (vàng viền đen kiểu Lóng,
  hợp nội dung đời thường, vui). Từng nhãn có thể đặt `"style"` riêng để trộn. Font chỉ cần sạch, đẹp, đủ dấu tiếng Việt.
- "Vibe OG" là chuyện CÂU CHỮ trên hình (ngắn, đắt, có chất), không phải kiểu khung nhãn.
- Ví dụ Trọng đã chê hình: `qc/qc_hinh.md`.

## 5. Quy trình từng bước (giống hệt nhau cho mọi AI)

### Bước 0: Chuẩn bị (mỗi lần bắt đầu)
```bash
git pull -q origin main
git fetch -q origin podcast-data
git show origin/podcast-data:insight/lessons.md     # bài học từ các video trước, BẮT BUỘC đọc
```
Báo cáo tăng trưởng tuần (Telegram, `insight/performance.json`) CHỈ ĐỂ XEM (Trọng 28/12): không AI nào áp dụng vào kịch bản,
tiêu đề, lịch hay luật cho tới khi Trọng confirm.
Đọc `PHOI-HOP.md`, `DIEM-CAN-REVIEW.md`, `qc/kho_loi.md`, `qc/qc_script.md`, `qc/qc_hinh.md`.
Ghi 1 dòng nhận việc vào `PHOI-HOP.md`, commit + push ngay (để AI kia thấy).

### Bước 1: Kịch bản nháp, gửi Trọng duyệt
Lưu `scripts/<ten>-draft.md` (tên không dấu, gạch nối). Gồm: nguồn, dạng (short / dài / cả hai), series,
ngày kéo số liệu, `Trạng thái: CHỜ "ok kịch bản"`, 2 tiêu đề, hook + lời hứa (`Lời đọc:` + `Chữ trên hình:`),
các phần, góc nhìn kênh, gợi ý nhân vật + phông mới, câu hỏi bình luận ghim, ảnh bìa (`thumb_stat`, `thumb_text`, `thumb_tag`,
`thumb_vs` hoặc `thumb_before` + `thumb_after`).
Video dài (Trọng 25/12): trước khi gửi, đọc trọn sổ tay `scripts/long-advisor/playbook.md`, chạy
`python3 long_advisor.py check --draft scripts/<ten>-draft.md` tới khi 0 LỖI (cảnh báo nào không sửa thì ghi lý do trong nháp),
và đưa 2 đến 3 cặp tiêu đề + chữ bìa khác kiểu nhau (luật 9, để Trọng chọn và thử A/B). Muốn bot chấm sâu: `long-advisor.yml`
mode `advise`.
TRƯỚC KHI GỬI: làm lượt đạo diễn rà lại từng câu (THAY ĐỔI 31/12 ở đầu file), ghi mục "Lượt đạo diễn rà lại" vào nháp.
Gửi nháp cho Trọng rồi DỪNG. Chỉ đi tiếp khi Trọng nhắn "ok kịch bản".

### Bước 2: Ghi kịch bản đã duyệt (JSON) + kiểm
Ghi `scripts/<ten>-approved.json` theo `scripts/TEMPLATE-approved.json`. Lời đọc giữ ĐÚNG TỪNG CHỮ đã duyệt.
Short lẻ: `sections` có 1 phần, `shorts: [0]`.
```bash
python3 -c "import json; json.load(open('scripts/<ten>-approved.json')); print('JSON hợp lệ')"
python3 video_lint.py scripts/<ten>-approved.json
python3 -c "import sys; t=open(sys.argv[1]).read(); print('CÓ gạch dài, sửa!' if (chr(8212) in t or chr(8211) in t) else 'Không có gạch dài')" scripts/<ten>-approved.json
```
Sửa lỗi lint; lỗi chạm tới lời đã duyệt thì hỏi Trọng. Kéo lại số liệu; số đổi thì báo Trọng.

### Bước 2b: Bảng phân cảnh TAY, gửi Trọng duyệt (BẮT BUỘC với video dài; cách bản thử 1, Trọng chốt 15/12)
Trọng 15/12: "tôi muốn quy trình mới sẽ giống hệt quy trình bạn làm đoạn đầu" (60 giây đầu bản thử 1 video NVDA) và
"vibe bản 1 oke chứ k phải sách giáo khoa 100%, hãy linh hoạt miễn là nó đẹp như vibe bản 1".
Từ 15/12 video dài KHÔNG để bot đạo diễn chọn cảnh nữa. AI đang làm việc với Trọng (Claude, Antigravity, AI nào cũng được)
đọc TRỌN kịch bản đã duyệt rồi tự tay viết bảng phân cảnh. Trọng không cần ngồi online: chỉ cần duyệt tờ bảng phân cảnh gửi về Telegram.

**1. Viết file `boards/<tên kịch bản>.py`** (cùng tên với `scripts/<tên>-approved.json`, vd `boards/nvidia-pudgy-approved.py`).
Dùng hàm trong `board_kit.py` (đọc docstring từng hàm). Mẫu thật đã được Trọng khen: `hybrid-test/rig-nvda60.json` (60 giây đầu,
ghi giây tay) và `hybrid-test/nvda_full_board.py` (phần còn lại, 122 cảnh, neo theo câu chữ). Khung file:
```python
from board_kit import *
TOTAL = 5   # số phần
SHOTS = [
    sc("Nvidia là công ty", "set_data_center", [C("pudgy_v_nv_ceo_stage", 0.72, 0.92, anim="right")],
       mg=[logo("NVDA", 0.27, 0.25, 0.15), chip("Phần lớn chip AI thế giới", 0.27, 0.43, at="phần lớn chip AI"),
           num(3000, 0.27, 0.66, at="3 nghìn tỷ đô", prefix="$", suffix=" tỷ", size=150, panel=True, kicker="VỐN HOÁ")]),
    bd("Với một hãng chip, 40 nghìn đô", [M("money")], props=[P("founders_seed_cash", 0.22, 0.62, 0.34)],
       mg=[num(40000, 0.22, 0.24, at="40 nghìn đô", prefix="$", size=110, panel=True)]),
    chapter(2, "Nước đi số 1, giết thật nhanh con chip tồi", "Nước đi số 1", total=TOTAL),
    sc("Nhưng chỉ 2 năm sau", "set_startup_cash_crisis", [C("pudgy_v_jensen_anxious", 0.6, 0.88)],
       mg=[chip("Chỉ 2 năm sau", 0.24, 0.18, d=0.4)], **grey("suýt mất tất cả")),
    ...
]
```
- Mỗi cảnh có `from` = vài chữ ĐẦU câu nói mở cảnh, chép NGUYÊN VĂN kịch bản, theo đúng thứ tự đọc. Món nào bật giữa cảnh thì `at` =
  cụm chữ nguyên văn lúc nói tới nó (`d` = giây cộng thêm). Không ghi giây: máy đo giọng thật rồi tự khớp.
- Từ 21/12 tên phần KHÔNG đọc thành tiếng và KHÔNG có thẻ `chapter(...)` (mục 15). Đầu mỗi đoạn là cảnh của câu chuyển tiếp.
- NHỊP DỰNG HỌC TỪ 10 VIDEO DÀI THÀNH CÔNG (26/12, sổ tay video dài mục 4): đổi hình mỗi 2 đến 4 giây (cảnh mới, zoom biểu cảm,
  pan theo dòng thời gian, nhãn bật); máy cảnh báo khi quá 40 chữ (khoảng 13 giây) không đổi gì. Con số đọc lên hiện thành nhãn số
  (`num`, `stamp`, `chip` với `at` = đúng cụm chữ con số) ngay lúc đọc; tiền thành chồng xu, tiền bay, cột biểu đồ; xanh cho lời,
  đỏ cho lỗ; có vật biểu tượng lặp lại xuyên video; câu thoại chen thì nhân vật nói câu đó lên khung (khẩu hình hoặc bong bóng).
- Câu chào kênh có intro thương hiệu: `vid("Chào mừng mọi người", "assets/brand/intro-<tên>-16x9.mp4")`.
- Đoạn kết like + đăng ký (avatar phù thuỷ, Trọng duyệt 15/12): KHÔNG cần viết vào bảng. Máy tự nối câu "Nếu bạn thấy video này hữu ích,
  đừng quên nhấn like và đăng ký kênh..." vào cuối đoạn Kết và tự phủ `assets/brand/outro-dang-ky-16x9.mp4` từ câu đó tới hết
  (`board_long.with_outro`, nút like bấm đúng chữ "like", nút đăng ký bấm đúng chữ "đăng ký"). Cảnh cuối của bảng là câu hỏi bình luận.
  Tắt cho một video: kịch bản ghi `"outro_cta": false`. Làm lại đoạn kết: `python branding/make_outro_dang_ky.py 16x9`.
- Câu cuối "Yêu quý các bạn." (Trọng 22/12, "outro mới áp dụng cho mọi video về sau", "áp dụng từ video sau"): máy tự đọc ngay
  sau câu CTA, trong đoạn kết like + đăng ký (`board_long.finish_outro`, dùng chung cho soát, voice-pre và dựng). KHÔNG viết vào kịch bản.
  Lúc đọc giọng, câu này nhập chung một câu với câu CTA (câu ngắn đứng một mình Gemini đọc lỗi, Trọng báo 22/12).
  Trọng duyệt mẫu đoạn kết này 22/12 ("outro đạt rồi tôi duyệt nhé"): dùng chung cho mọi video dài từ video sau, không đổi gì nữa.
  Video dựng trước 22/12 (Trump bản 2, 7 bí quyết, Anthropic IPO, kinh doanh nhỏ) ghi `"outro_love": false` để giữ nguyên.
- Ảnh: bối cảnh ở `assets/kit/sets_wide/`, nhân vật và đồ vật ở `assets/kit/props/`, linh vật `assets/mascot/`, logo `assets/logos/`.
- Màu nhân vật (Trọng 15/12): dàn nhân vật của video phải nhiều màu thân, tối đa 1 con thân đen. Thiếu con đúng màu thì vẽ lại
  trên Flow với màu thân mới (mục 4, PENGUIN NHIỀU MÀU), không để cả bảng toàn penguin đen. `check` phải 0 lỗi màu mới gửi Trọng.
  Thiếu ảnh thì vẽ thêm theo mục 4 (nguồn vẽ, kiểu Pudgy) TRƯỚC khi viết cảnh dùng nó.
- Viết JSON cũng được: `boards/<tên>.json` = `{"shots": [...]}`, mỗi cảnh là dict giống hàm `sc`/`bd` trả ra.

**2. Vibe bản 1 (cảm giác cần giữ, KHÔNG phải luật cứng; linh hoạt miễn là đẹp như bản 1):**
- Đọc cả đoạn rồi mới chọn cảnh; đúng người, đúng vật, đúng logo câu đang nói (người thật vẽ kiểu Pudgy, đúng tuổi, đúng đặc điểm).
- Nhân vật TO, rõ mặt (thường cao từ 0,6 khung, được cắt mép dưới), có hồn: đầu nghiêng, mắt chớp tự có.
- Mỗi cảnh ít chữ: thường 1 nhãn ngắn ghim vào chỗ hoặc sát mép, không chồng nhãn to giữa khung.
- Con số đặt trên bảng giấy sạch (`bd`, `panel=True`), số đếm chạy, kèm 1 hình đúng nghĩa; không đè số lên cảnh rối.
- Mỗi nhịp thêm 1 thứ mới (món bật, ghim, mũi tên, con dấu); giữ 1 bối cảnh vài câu, máy quay tự đẩy vào chậm.
- Bối cảnh mới hợp từng đoạn, không lặp phông quen của video trước; tin xấu thì cho màu nhạt dần (`grey`).
- Linh vật Smart Penguin dẫn chuyện ở các bảng giải thích, mở mỏ theo giọng.

**3. Soát trên máy (không cần key), sửa đến khi 0 lỗi, xem tờ ảnh trước khi gửi:**
```bash
python3 board_long.py check  scripts/<ten>-approved.json boards/<ten>-approved.py      # thiếu ảnh, sai cụm chữ
python3 board_long.py sheets scripts/<ten>-approved.json boards/<ten>-approved.py out/sb  # tờ bảng phân cảnh xem trước
```

**4. Gửi Trọng duyệt:** ghi đè `render-requests/dung.json`, commit cả file bảng phân cảnh, push:
```json
{"script": "scripts/<ten>-approved.json", "visual": "long", "board": true, "storyboard": true, "note": "BẢNG PHÂN CẢNH: <mô tả>, ngày <dd/mm>"}
```
TRƯỚC KHI ĐẨY `"storyboard": true` (Trọng 28/12, "đừng có ỷ lại"): tự soát bảng bằng mắt + ghi biên bản theo mục THAY ĐỔI 28/12
(lệnh `board_long.py review` rồi `board_long.py reviewed`). Thiếu biên bản hoặc biên bản cũ thì workflow dừng, không gửi Trọng.
Workflow `dialogue-render.yml` soát lại, gửi Telegram các tờ (mỗi ô 1 cảnh: ảnh vẽ đúng cỡ video, số #, câu nói nó phủ) và bản chữ
`storyboard.md`, rồi ghi dấu bảng đã gửi vào `drafts/<ten>-approved/board-storyboard.json`. Không đọc giọng, không tốn lượt.
- Trọng sửa (vd "#12 đổi sang phông văn phòng"): sửa đúng cảnh đó trong file bảng phân cảnh, chạy lại, gửi lại.
- Trọng nhắn "duyệt phân cảnh" (hoặc ý tương đương rõ ràng): từ Bước 3 trở đi thêm `"storyboard_ok": "<dd/mm>"` (giữ `"board": true`).
- Lưu ý: kể cả khi Trọng uỷ quyền duyệt bảng phân cảnh trước, AI vẫn BẮT BUỘC chạy `"storyboard": true` một nhịp (~1 đến 2 phút, không tốn lượt AI) để sinh file dấu `board-storyboard.json` trước khi đẩy lượt dựng có `"storyboard_ok"`.
- Workflow tự DỪNG lượt dựng khi thiếu `storyboard_ok`, hoặc file bảng phân cảnh hay kịch bản đã sửa sau lần gửi duyệt.
- Ngoại lệ đã có: video NVDA 15/12 Trọng uỷ quyền dựng không cần duyệt (chỉ lần đó).
- LINK XEM NHANH (Trọng chốt 15/12: "tạo link nào kiểu tôi không cần tải về như trên telegram mà có thể xem nhanh"):
  mỗi lượt gửi Trọng xem (tờ bảng phân cảnh, bản nháp, bản chính) ngoài Telegram còn kèm 1 link xem thẳng trên trình duyệt.
  Link là trang RIÊNG trong tài khoản Claude của Trọng (chỉ Trọng mở được), Claude làm bằng công cụ artifact:
  tờ bảng phân cảnh xếp dọc; video thì bản 720p (dưới 32 MB) phát ngay trên trang. Mỗi video 1 trang, lượt sau cập nhật
  đúng trang đó (cùng link). KHÔNG dùng GitHub Pages/Release (repo công khai) và KHÔNG đăng YouTube ẩn/không công khai
  (là đăng bài, phải hỏi Trọng). AI nào không làm được trang này (vd AG) thì vẫn gửi Telegram như cũ và ghi ngay
  `CẦN CLAUDE` vào `PHOI-HOP.md` kèm tên video + lượt, để Claude làm link.

Đường cũ (dự phòng, bot đạo diễn + khuôn `Story.tsx`): bỏ `"board"` khỏi dung.json là chạy y như trước 15/12, chỉ dùng khi Trọng bảo.
Chi tiết đường cũ (khi Trọng bảo dùng lại bot đạo diễn):
Sửa trên giấy nhanh hơn sửa video nhiều. Ghi đè `render-requests/dung.json`:
```json
{"script": "scripts/<ten>-approved.json", "visual": "long", "storyboard": true, "note": "BẢNG PHÂN CẢNH: <mô tả>, ngày <dd/mm>"}
```
Workflow `dialogue-render.yml` chỉ đạo diễn + chấm khung (không đọc giọng, không dựng video), rồi gửi Telegram các tờ
bảng phân cảnh (mỗi ô 1 cú hình: ảnh khung tham chiếu, câu lời đọc nó phủ, phông + nhân vật + chữ + bảng số liệu,
chuyển động) và bản chữ `storyboard.md`; khung được lưu vào `drafts/<ten>-approved/` (có cả `storyboard.md`).
- Trọng sửa (vd "#12 đổi sang phông văn phòng"): sửa đúng cú hình đó trong `drafts/<ten>-approved/hinh-long.json`,
  chạy lại `"storyboard": true` (không có `fresh` thì máy dùng lại khung đã lưu, chỉ xuất lại tờ), gửi lại.
  Muốn đạo diễn lại toàn bộ: `"storyboard": true, "fresh": true`.
- Trọng nhắn "duyệt phân cảnh" (hoặc ý tương đương rõ ràng): từ Bước 3 trở đi thêm `"storyboard_ok": "<dd/mm>"` vào dung.json.
- Workflow tự DỪNG lượt dựng video dài khi: thiếu `storyboard_ok`, có `fresh` (đạo diễn lại = bỏ bảng đã duyệt),
  hoặc kịch bản bị sửa sau khi duyệt (khung đã lưu không còn khớp). Khi đó làm lại Bước 2b.
- Xem trước trên Mac (chỉ bản chữ, không ảnh): `python3 storyboard.py drafts/<ten>-approved/hinh-long.json out/sb --no-stills`.
- Bot cố vấn video dài (Trọng 25/12): trước khi gửi tờ bảng phân cảnh, `python3 board_long.py check ...` in thêm dòng `CỐ VẤN nhịp`
  (đoạn hơn khoảng 24 giây không đổi hình, không bật món mới): thêm cảnh hoặc thẻ số ở đó. Muốn bot chấm sâu cả bảng: `long-advisor.yml`
  mode `advise` với script + board.

### Bước 3: Bản nháp giọng free (ĐÃ BỎ từ 29/12, Trọng: "từ giờ không dựng giọng free nữa"; chỉ giữ để đọc cách workflow chạy, dựng thì sang Bước 6)
Ghi đè `render-requests/dung.json` (1 dòng):
```json
{"script": "scripts/<ten>-approved.json", "visual": "long", "board": true, "draft": true, "storyboard_ok": "<dd/mm>", "note": "NHÁP giọng free: <mô tả>, ngày <dd/mm>"}
```
Video dài: `storyboard_ok` = ngày Trọng duyệt bảng phân cảnh (Bước 2b); thiếu là workflow dừng ngay, không tốn lượt nào.
`visual`: `long` (16:9), `shorts` (9:16 cắt từ `shorts`), `story`, hoặc bỏ trống (khuôn đối thoại).
Dài + short: chạy dài trước, xong mới chạy shorts. Chạy lại cùng kịch bản: đổi chữ trong `note`.
Short do BOT chọn: thêm `"highlight": true` vào kịch bản (lúc ghi JSON ở Bước 2), rồi chạy `"visual": "shorts"`. Bot khán giả khó tính
chọn tối đa 3 Short bằng cách ghép các câu ĐÃ DUYỆT (không viết chữ mới), mỗi Short 30 đến 150 giây, đạt từ 8 điểm ở cả 4 tiêu chí
(hook 3 giây, dễ hiểu, giá trị, giữ chân). Bản chính dùng ĐÚNG các Short của bản nháp, không chọn lại.
Xem trước trên Mac: `python3 highlight_bot.py scripts/<ten>-approved.json` (chỉ in đề xuất, không sửa file).
Không có `"highlight"` thì vẫn dựng theo `shorts` (số phần) như cũ.
```bash
git add scripts/<ten>-draft.md scripts/<ten>-approved.json render-requests/dung.json
git commit -m "[AG] Nháp giọng free: <tên video>"      # Claude dùng tiền tố [Claude]
git push origin main
```
Workflow `dialogue-render.yml` tự chạy. Có `"board"` (video dài từ 15/12): đọc giọng, Whisper nghe lại cả file lấy mốc từng chữ,
khớp bảng phân cảnh ra giây (`out/rig-spec.json`), dựng khuôn RigTest (`remotion/src/RigTest.tsx`) với nhạc nền nhỏ dưới giọng,
tới cảnh intro thương hiệu (video `assets/brand/intro-*`) thì nhạc tự nổi to lên lúc giọng nghỉ sau câu chào kênh (Trọng chốt 15/12:
"sau đoạn intro nhớ cho nhạc nổi lên nhé", code `rig_test.intro_windows`, mọi video dài tự có, không cần ghi gì thêm),
ghi mốc chương `out/chapters.txt`, gửi Telegram nhãn "BẢN NHÁP". Không có `"board"`: đường cũ (bot đạo diễn, chấm khung, Story.tsx).
Mất 30 đến 90 phút.

### Bước 4: Theo dõi (không cần đăng nhập)
```bash
curl -s "https://api.github.com/repos/LHTrong0322/trampodcast/actions/workflows/dialogue-render.yml/runs?per_page=1" \
  | python3 -c "import json,sys; r=json.load(sys.stdin)['workflow_runs'][0]; print(r['id'], r['status'], r['conclusion'], r['html_url'])"
curl -s "https://api.github.com/repos/LHTrong0322/trampodcast/actions/runs/<run_id>/jobs" \
  | python3 -c "import json,sys; [print(s['name'], s['status'], s['conclusion']) for j in json.load(sys.stdin)['jobs'] for s in j['steps']]"
curl -s "https://api.github.com/repos/LHTrong0322/trampodcast/check-runs/<job_id>/annotations" \
  | python3 -c "import json,sys; [print(a['message']) for a in json.load(sys.stdin)]"
```
Kiểm 5 đến 10 phút một lần. Xong hoặc lỗi: CẬP NHẬT PHOI-HOP.md với kết quả THẬT (run id, thành công/lỗi, nguyên nhân).

### Bước 5: Trọng xem bản dựng (từ 29/12 là bản chính, không còn bản nháp)
- Chê lời: sửa approved.json, chạy nháp lại.
- Chê hình mà bot đã cho đạt: thêm 1 dòng vào "Ví dụ từ Trọng" trong `qc/qc_hinh.md`. Đạo diễn lại từ đầu: `"fresh": true`.
- Chê kịch bản đã duyệt: thêm ví dụ vào `qc/qc_script.md`.

### Bước 6: Bản chính giọng Gemini Ludo (từ 29/12 dựng thẳng sau bảng phân cảnh, không qua bản nháp)
1. Kiểm key trước: chạy workflow `key-check.yml` (báo Telegram key nào còn lượt TTS + text).
   Soát câu gửi đọc giọng trước (Trọng 19/12): `python3 board_long.py check ...` in dòng "CẢNH BÁO giọng" (lời dặn lẫn trong câu đọc,
   chữ nước ngoài lạ, câu quá 45 từ, tên phần đọc một mình, giọng phòng thủ). Sửa được thì sửa trước khi thu (đổi chữ đã duyệt phải
   hỏi Trọng); 1 câu lẻ: `python3 prompt_review.py giong "<câu>"`. Lời dặn giọng chỉ nằm ở style (speechMetadata), không nằm trong câu đọc.
2. Khung `drafts/<ten>-approved/` phải GIỮ NGUYÊN như bản nháp Trọng đã xem. Muốn sửa khung thì chạy NHÁP lại,
   Trọng xem lại, rồi mới chạy bản chính.
3. Bỏ `"draft"` trong dung.json (giữ `"board": true` và `"storyboard_ok"`), đổi note: `"BẢN CHÍNH giọng Ludo: <mô tả>, Trọng duyệt nháp <dd/mm>"`. Commit, push, theo dõi.
4. Máy tự: gộp tối đa 3 câu / 1 lượt gọi TTS (`TTS_BATCH`), cache câu đã đọc qua các lần chạy, xoay 10 key
   (`_SKIP_KEYS` bỏ key hết lượt), báo trước số lượt cần dùng (trần khoảng 40 lượt/ngày, reset 15:00 giờ VN).
   Lượt dựng video chỉ chừa ĐÚNG 1 key cuối của kho cho podcast (Trọng 25/12: "GIỮ 1 KEY CHO PODCAST THÔI"), tính trên kho đầy đủ,
   không tính trên danh sách đã lọc (lỗi gốc 25/12: mỗi lần tạo Gemini mới lại giấu thêm key, mất 8/10 key). Đổi số bằng "reserve_keys" trong dung.json.
   Cụm 3 câu mà mốc chữ nghe lại không khớp thì tự đọc lẻ từng câu (không cắt mò). Câu từ 5 chữ trở xuống được kiểm
   theo mặt chữ, nên tên tiếng Anh bị máy nghe tách chữ ("Warren" thành "oa ren") không còn bị báo lỗi oan.
   Câu nào đọc lỗi 4 lần thì lỗi in NGUYÊN câu đó: sửa chữ câu đó rồi mới chạy lại.
5. LUẬT DỪNG: bản chính lỗi 1 lần thì KHÔNG chạy lại y nguyên. Đọc lỗi, tìm nguyên nhân, ghi vào PHOI-HOP.md,
   báo Trọng; chỉ chạy lại khi đã sửa nguyên nhân hoặc sang ngày mới còn lượt. Hết lượt thì báo, không tự đổi giọng.

### Bước 7: Hậu kì (CHỈ sau khi Trọng duyệt bản chính)
- VIDEO DÀI (bot cố vấn video dài, Trọng 25/12): gửi Trọng 2 đến 3 cặp tiêu đề + ảnh bìa để Trọng tự bật "Thử nghiệm và so sánh"
  trong YouTube Studio (bot không tự đổi gì trên video); mỗi video dài có Short cùng chủ đề trỏ sang (Related video), vào playlist
  đúng cụm chủ đề, màn hình kết thúc trỏ video dài cùng cụm. Video làm theo bài học (26/12): đặt lịch xong chạy
  `python3 long_advisor.py track --id <yt id> --title "..."` và commit `scripts/long-advisor/theo-doi.json`, `long-advisor.yml` mới
  đo ở mốc 48 giờ và 7 ngày. Video dài cũ không thêm vào (Trọng 26/12).
- HẬU KỲ VIDEO DÀI HỌC TỪ 10 VIDEO THÀNH CÔNG (Trọng 26/12: "học cả cách hậu kì của các video dài đã thành công luôn nha"; chi tiết
  sổ tay video dài mục 4 phần "Hậu kỳ", ghi chép `scripts/long-advisor/postprod/`; chỉ cho video dài, tách khỏi bot Short):
  1. Tiêu đề dưới 60 ký tự khi được; bìa 1 đến 4 chữ, nổi nhất là 1 con số hoặc mốc năm, nhân vật chính to nhìn thẳng người xem,
     chữ vàng hoặc trắng viền đen, vật biểu tượng; bìa nói kết quả, tiêu đề hé ý khác, không lặp chữ (khớp luật 23/12).
  2. Mô tả: 2 câu đầu nhắc lại nghịch lý có số của hook (vẫn viết cho AI của YouTube đọc, luật 19/12); chương mở bằng 0:00, tên
     chương là nhịp chuyện 2 đến 6 chữ (lấy từ `heading`); 3 đến 5 hashtag; thẻ có tên nhân vật + "câu chuyện", "tiểu sử", "giàu cỡ
     nào", tên công ty, người liên quan.
  3. `pinned_comment` trong kịch bản: hỏi người xem CHỌN 1 trong các lựa chọn có trong video + 1 câu hẹn video kế tiếp,
     không kéo về Telegram (Trọng 01/01/2027). Trọng tự ghim (API không ghim được).
  4. Câu cuối trước outro nhắc tên 1 video dài cùng cụm để xem tiếp; màn hình kết thúc trỏ đúng video đó (Trọng gắn trong Studio).
  5. Giờ đăng: kênh Việt thành công đăng 19:00 giờ VN; lịch kênh mình (thứ 3, 5, 7) do Trọng chốt, chỉ đề xuất, không tự đổi.
  Máy soát: `long_advisor.py check` thêm GỢI Ý về chữ bìa, tiêu đề lặp chữ bìa, tiêu đề quá 60 ký tự, `pinned_comment`, 2 câu đầu
  mô tả, tên chương. Học thêm video: `long-advisor.yml` mode `postprod`, script = id video cách nhau dấu phẩy.
- BOT CỐ VẤN SHORT (Trọng duyệt 25/12, cả 6 đề xuất trong bản "Cố vấn cắt Short"; "cố vấn này cần hiểu thuật toán, hành vi user
  và cách đọc + research những video thành công để đúc kết"): `short_advisor.py` + sổ tay `scripts/short-cuts/_co-van/<kênh>/playbook.md`.
  Lý do: Short kênh chỉ giữ 35 đến 45% người xem qua 2 giây đầu (Short tốt trên 70%). Short thắng mở bằng nghịch lý có con số;
  Short yếu mở bằng câu cần ngữ cảnh và hình chỉ chiếm khoảng 40% khung dọc.
  - Sổ tay (AI nào cắt Short cũng ĐỌC TRỌN trước khi chọn đoạn): mục 1 thuật toán Shorts, TikTok, Reels; mục 2 hành vi người xem;
    mục 3 luật Trọng duyệt (chỉ sửa khi Trọng chốt luật mới); mục 4 mẫu Short thành công cùng phân khúc; mục 5 kết quả Short kênh.
    Mục 4, 5 do bot tự viết lại: `short-advisor.yml` mỗi Chủ nhật 10:00 VN chạy `research` (tìm Short nhiều view cùng phân khúc
    bằng YouTube Data API, Gemini xem thẳng từng Short, đúc kết lại nguyên tắc kèm ví dụ thật), mỗi ngày 9:15 VN chạy `measure`
    (đo Short đăng 48 đến 96 giờ trước: tỷ lệ ở lại sau giây đầu = lượt xem thật / lượt xem, % xem trung bình; dưới 60% thì
    báo Telegram "xem lại câu mở"). Đã xem lưu ở `scripts/short-cuts/_co-van/<kênh>/research.json`.
    CHỈ SHORT DO BOT CẮT (Trọng 26/12: "Bot cố vấn short chỉ hoạt động khi video đầu tiên do bot cố vấn cắt thôi, còn lại những
    video từ trước thì chưa cần vì chưa có data thật kiểm chứng hiệu quả"): plan đăng của Short do bot cắt ghi `"advisor_cut": true`;
    `measure` và mục 5 sổ tay chỉ tính các Short này, không chấm hay rút luật từ Short cũ. Bộ đầu tiên: 7 Short Anthropic + bà Ba
    đăng 12 đến 16/01/2027. Đợi có số đo của bộ này rồi mới cải tiến tiếp; trước đó bot chỉ học từ Short thành công ngoài thị trường.
  - 2 CỐ VẤN ĐỘC LẬP (Trọng 26/12: "bot cố vấn dài và short là tách biệt đừng học nhầm ông này cắm ông nọ nhé", "đây là 2 cố vấn
    độc lập"): bot cố vấn Short (`short_advisor.py`, kho `scripts/short-cuts/_co-van/`) chỉ học từ Short; bot cố vấn video dài
    (`long_advisor.py`, kho `scripts/long-advisor/`) chỉ học từ video dài. Không bot nào đọc sổ tay, số đo hay bài học của bot kia,
    không import nhau. Đường ống gọi Gemini dùng chung ở `advisor_gemini.py` (không giữ dữ liệu). `measure` của bot Short chỉ đo
    plan đăng có `youtube.item` là Short. Test chặn: `tests/test_advisor_tach_biet.py` (chung 2 bot), `tests/test_advisor_isolation.py` (phần Short).
  - TÁCH TỪNG KÊNH (Trọng 27/12: "bot cố vấn short nhớ tách biệt từng kênh nha, đừng gộp kênh này với kênh kia dễ nhầm nhé vì
    nội dung tuỳ quốc gia sẽ khác nhau"): mỗi kênh của Trọng khai trong `CHANNELS` của `short_advisor.py` (tên, thị trường, ngôn
    ngữ, truy vấn research) và có kho riêng `scripts/short-cuts/_co-van/<kênh>/` (sổ tay, Short đã xem, số đo). Hiện có 1 kênh:
    `smart-penguin-insights` (Việt Nam, tiếng Việt). Research của kênh chỉ nhận Short cùng thị trường (kênh nguồn cùng quốc gia,
    tiêu đề đúng ngôn ngữ; Short Ấn Độ, Mỹ bị loại) và ghi theo TỪNG KÊNH NGUỒN (`by_source`), mục 4 sổ tay chia "4a theo từng kênh
    nguồn" và "4b nguyên tắc chung" (chỉ mẫu lặp lại ở từ 2 kênh nguồn). Plan đăng Short ghi `"channel"`; `measure` chỉ đo Short
    của đúng kênh. Chưa có số đo thì mục 5 do máy viết "chưa có số đo", không để model đoán. Lệnh: `--channel <kênh>` (để trống thì
    đo, research lần lượt từng kênh, mỗi kênh một báo cáo). Thêm kênh mới: thêm vào `CHANNELS` trước, kênh lạ thì máy dừng.
  - 5 câu hỏi chọn đoạn (thiếu 1 là bỏ): (1) câu đầu tự đứng được; (2) câu đầu có con số, nghịch lý hoặc câu hỏi; (3) đủ mở, giữa,
    chốt; (4) hình 2 giây đầu có nhân vật, không mở trên bảng chữ, thẻ chương; (5) người mới hiểu được. Thường 4 đến 6 Short
    mỗi video dài 15 phút (tối đa 7).
  - Plan mới ghi `"v": 2`. Mỗi Short thêm: `hook_type` (`so_nguoc_doi`, `cau_hoi`, `ket_qua_truoc`, `doi_dau`, `goi_nguoi_xem`),
    `payoff` (câu chốt người xem mang về), tuỳ chọn `cold_open: [a, b]` (đưa câu gây sốc nhất lên 2 giây đầu rồi kể lại từ đầu,
    vẫn giọng gốc, câu đó tự bỏ khỏi chỗ cũ), `story: true` (Short kể trọn chuyện 60 đến 90 giây), `focus` (tâm x 0..1 khi muốn
    ép khung cắt). Cửa soát `python short_advisor.py check --align ... --plan ...` chạy tự động khi `short_cut.py cut` gặp plan v2:
    có dòng LỖI thì không cắt (câu mở cần ngữ cảnh, câu cuối chưa khép, trùng câu, quá dài mà không `story`, thiếu `hook_type` hay
    `payoff`). `--force` chỉ khi Trọng duyệt cắt luôn.
  - Bot chọn đoạn: `python short_advisor.py advise --align scripts/short-cuts/<tag>-align.json --tag <tag> --spec work/rig-spec.json
    --chapters work/chapters.txt --out scripts/short-cuts/<tag>-v2.json` (Gemini đọc sổ tay, chọn đoạn, tự chấm 5 tiêu chí từ 8 điểm,
    rồi qua cửa soát). Trên GitHub: `short-cut.yml` với `advise: yes` (chỉ đề xuất, gửi Telegram để soát) hoặc `advise: cut` (cắt luôn).
    AI cắt tay (Claude, AG) vẫn viết plan v2 theo đúng 5 câu hỏi và qua cửa `check`.
  - Khung plan v2 (`short_cut.py`, bố cục `fill`): vùng hình 1080x1350 (y 330 đến 1680). Từng cảnh tự phóng sát nhất có thể theo
    `rig-spec.json` mà KHÔNG cắt nhân vật, đồ vật, chữ: nội dung gọn (1 nhân vật) thì lấp kín vùng đó (70% chiều cao màn hình);
    nội dung trải rộng (bảng nhiều chip, 2 nhân vật) thì cắt cửa sổ vừa ôm nội dung, phóng lên bề ngang 1080 (thường cao 40 đến
    50% màn hình, trước đây 32%); cảnh video, thẻ chương thì đặt trọn khung 16:9. Video bảng tay hiện bố cục ngang nên đa số cảnh
    ở mức 40 đến 50%; muốn lấp 70% cho mọi cảnh phải dựng thêm bản bảng dọc (việc lớn, chờ Trọng quyết). Cần `--spec work/rig-spec.json` và video KHÔNG in sẵn phụ
    đề (`video-nosub.mp4`); thiếu một trong hai thì máy tự lùi về khung 16:9 đủ ngang và in cảnh báo.
  - Phụ đề Short (đề xuất 3): cỡ 72 (trước 64), vẫn nằm TRÊN logo; con số kèm đơn vị tô vàng cam;
    không tách con số khỏi đơn vị ("150 tỷ đô" một cụm). Phụ đề video dài GIỮ cỡ 64 như cũ.
  - XEM THỬ TRÊN ĐIỆN THOẠI TRƯỚC KHI GỬI (Trọng 26/12: "bìa vẫn đang to quá kìa, liệu lên short trên điện thoại có hiển thị xấu
    không", "bạn chỉ cắt sơ sài mà chưa tính đến hiển thị thực tế"). Bản 25/12 lỗi: logo (y 1528) và dòng "XEM PHẦN 2" nằm dưới
    tên kênh, chú thích của app; nhãn phần (150) sát thanh tìm kiếm; phụ đề dài chạm cột nút; ảnh bìa bị kéo dãn cao 1350 nên
    TikTok, Facebook cắt mất chữ trên và nhãn đỏ. Luật từ giờ, AI nào cắt Short cũng theo:
    1. Vùng app che trên khung 1080x1920 (gộp YouTube Shorts, TikTok, Reels): đỉnh đến 170, đáy từ 1490, cột nút x từ 930 khi
       y 860 đến 1760. Short đặt: nhãn phần 190, tiêu đề 262, dòng xem phần sau 1040, phụ đề 1180 (lề 150 hai bên, dòng tối đa 780),
       logo 1400. Số nằm ở `short_cut.py` (PART_Y, TITLE_Y, NEXT_Y, SUB_MARGIN_V, SHORT_SUB_LR, BRAND_Y), test chặn nếu lấn vùng che.
    2. Ảnh bìa chỉ hiện ở lưới kênh, kệ Shorts, tìm kiếm: YouTube giữ 9:16, TikTok cắt 3:4, Facebook 4:5, tìm kiếm cắt vuông.
       Chữ, khung hình, nhãn đỏ nằm trọn ô vuông giữa (y 420 đến 1500); logo kênh ở trên; khung hình 900 ngang không kéo dãn.
       Chữ bìa ngắn: dòng trắng dưới 22 ký tự, vàng dưới 20, nhãn đỏ dưới 16 (cửa `check` cảnh báo). `short_cut.py cover` tự dừng
       nếu bìa lấn ra ngoài ô vuông.
    3. `phone_preview.py` (hoặc `short_advisor.py preview`) làm ảnh xem thử: bìa trên 4 lưới kênh ở cỡ thật điện thoại, khung
       đầu mỗi Short dưới giao diện YouTube Shorts, TikTok, Reels. `short-cut.yml` tự làm, lưu `scripts/short-cuts/<tag>/previews/`,
       gửi Telegram kèm Short. AI soát (Claude, AG) NHÌN ảnh này trước khi gửi Trọng; đổi bố cục Short hay mẫu bìa thì gửi Trọng
       ảnh xem thử trước khi dựng lại cả bộ.
  - Mỗi Short qua bot xong vẫn gửi Telegram cho Trọng duyệt; đặt lịch, đăng chỉ khi Trọng nhắn rõ giờ.
- Short 9:16 (luật Trọng 12/12): CẮT THẲNG từ video dài đã duyệt bằng `short_cut.py`, không đọc giọng lại, không dựng lại
  (`"visual": "shorts"` và `highlight_bot.py` đọc giọng lại: KHÔNG dùng cho Short kênh nữa). Số Short không cố định: chỉ đoạn qua
  đủ 5 câu hỏi của bot cố vấn (thường 4 đến 6). Không giới hạn thời lượng, nhưng 3 giây đầu phải hook, Short mang trọn 1 thông điệp, không hết giữa câu;
  chỉ được dừng ở chỗ gay cấn khi Short sau là phần tiếp (`PHẦN 1/2/3` + dòng "XEM PHẦN 2: ..." 3,5 giây cuối).
  CHẤT LƯỢNG HƠN SỐ LƯỢNG (Trọng 22/12, bỏ 2 trong 8 Short Trump: "chỉ cắt những short giá trị, tôi cần short chất lượng không cần
  số lượng nhiều"): chỉ cắt đoạn tự đứng được như một câu chuyện trọn vẹn và có cú bất ngờ hoặc con số đắt. Bỏ đoạn chỉ là 1 câu số liệu,
  đoạn kể lại ý của Short khác, đoạn cần nghe phần trước mới hiểu. Phân vân thì KHÔNG cắt. Ít Short hay hơn nhiều Short nhạt.
  Khung: plan v2 dùng bố cục fill (ở trên); plan cũ (v1) hình 4:3 hoặc 16:9 sắc nét giữa nền mờ. Tiêu đề trên, phụ đề 1 hàng,
  logo kênh (avatar phù thuỷ + chữ) ngay DƯỚI phụ đề, nhích lên khỏi vùng nút của app (từ 26/12: 1400, xem "XEM THỬ TRÊN ĐIỆN THOẠI"). Phụ đề luôn nằm TRÊN logo.
  KHÔNG 2 LỚP PHỤ ĐỀ (23/12): video dài từ 19/12 đã in phụ đề. Artifact dialogue-video giờ có thêm `video-nosub.mp4`; `short-cut.yml`
  cắt từ file đó. Video cũ chỉ có bản đã in phụ đề (render.log có `KIỂM PHỤ ĐỀ`) thì cắt với `--src-subs`: không in thêm phụ đề Short. Mẫu đầy đủ: 15 Short Buffett, `scripts/short-cuts/warren-buffett-1212.json`.
  0. Cài đặt 1 lần trên Mac (máy nào chạy `short_cut.py` cũng cần): `brew install ffmpeg` (có sẵn ffprobe và libass để in phụ đề;
     chưa có Homebrew thì cài theo brew.sh trước), rồi `python3 -m pip install Pillow pytest`. Kiểm: `ffmpeg -version`, `ffprobe -version`,
     `ffmpeg -hide_banner -filters | grep " ass "` (phải ra 1 dòng), `python3 -m pytest -q tests/test_short_cut.py` (đạt hết).
  1. Lấy ĐÚNG bản video dài đã duyệt, bản đang hẹn giờ đăng (không lấy bản nháp hay lượt cũ). Tra run trong `scripts/posts/<tag>.json`
     (khối `"artifact"`: run_id + tên) và dòng PHOI-HOP. Video dựng theo bảng tay: `gh run download <run_id> -n dialogue-video -D work/`
     lấy `video.mp4` + `rig-spec.json` (Artifacts chỉ giữ 14 ngày: cắt Short sớm). Video kiểu cũ: file mp4 trong Release của video
     + `drafts/<ten>-approved/hinh-long.json`.
     NVDA (hẹn 12:00 19/12, YouTube h6yhkb-05O4): run 49353259279, video `nvda-full-rig.mp4` trong prerelease `style-test-1412`
     (`gh release download style-test-1412 -p nvda-full-rig.mp4 -D work/`), mốc cảnh `hybrid-test/rig-nvda-full.json`.
     KHÔNG dùng `drafts/nvidia-pudgy-approved/hinh-long.json` cho NVDA: đó là lời bản cũ, đoạn mở đầu khác bản đã đăng.
  2. Dò mốc từng câu:
     Video dựng theo bảng tay (ưu tiên): `python short_cut.py align --video work/video.mp4 --spec work/rig-spec.json --out work/align.json`
     (lấy mốc cảnh theo giọng thật, máy tự nâng ngưỡng im lặng vì có nhạc nền).
     Video kiểu cũ: `python short_cut.py align --video long.mp4 --lines drafts/<ten>-approved/hinh-long.json --out work/align.json`
     (máy in tỉ lệ thời lượng thật / ước; câu nào lệch thì ép bằng `--anchor <số câu>=<giây>` hoặc đổi `--rate` 3.5 đến 4.2).
  3. Đọc TRỌN kịch bản đánh số: `python short_cut.py list --align work/align.json`. Chọn mọi đoạn có value thật: mở bằng câu hook
     mạnh (con số, nghịch lý, câu hỏi), có trọn 1 thông điệp, dừng ở câu có dấu chấm (dòng ghi "câu chưa hết" thì không dừng ở đó).
     Bỏ câu chào kênh, thẻ tên phần, câu kêu gọi đăng ký. Chuyện dài thì chia P1, P2, P3 nối nhau.
     Viết `scripts/short-cuts/<tag>.json`: mỗi Short có `slug`, `title` (2 dòng, xuống dòng bằng `\\N`), `lines` (khoảng câu theo số ở
     bước list, ghép được nhiều khoảng), `part`, `next`, `cover`. `trim`: câu mở bỏ chữ đầu cho hook gọn (`"37": [giây bắt đầu mới, số chữ bỏ]`,
     đo chỗ nghỉ giọng). `video_from`: câu đọc trùng thẻ chương thì lấy hình chỗ khác (`"55": giây`).
  4. Cắt: `python short_cut.py cut --video long.mp4 --align work/align.json --plan scripts/short-cuts/<tag>.json --brand work/brand.png --out out/shorts`
     (`--only 1,3` để cắt lại vài Short; `brand.png` tự tạo nếu chưa có). XEM LẠI khung đầu và cuối từng Short trước khi gửi Trọng.
  5. Ảnh bìa (kiểu Trọng duyệt 14/12: chữ hook trên, khung hình giữa, nhãn đỏ có tên Warren Buffett/nhân vật, logo dưới):
     `python short_cut.py cover --plan ... --shorts out/shorts --brand work/brand.png --video long.mp4 --out out/covers`.
     Khối `cover`: `frame` (số k từ 0.5 đến 6.5, hoặc `"L<giây>:<x>"` lấy thẳng từ video dài), `white`, `yellow`, `label`.
     Chọn k: `python short_cut.py sheet --shorts out/shorts --prefix <prefix> --n 3 --out out/sheet03.jpg`. Gửi Trọng duyệt TỪNG ảnh.
  Gửi Trọng duyệt (Short và ảnh bìa): gửi bản nào xong là gửi ngay, kèm link xem thẳng trên trình duyệt (luật 15/12).
     Cách dễ: `gh release create shorts-<tag> --prerelease --title "Short <tag> chờ duyệt" --notes "Không đăng"` rồi
     `gh release upload shorts-<tag> out/shorts/*.mp4 out/covers/*.jpg --clobber`, gửi Trọng link trang release + đường dẫn thư mục trên Mac.
     Trọng chê đoạn nào thì sửa `lines`/`trim` rồi `--only <số>` cắt lại đúng Short đó. Chỉ đặt lịch khi Trọng nhắn rõ giờ đăng.
  6. Lịch đăng: mẫu `scripts/buffett_shorts_plans.py` (mỗi Short có Related video, bình luận mồi; bỏ dòng Telegram trong mẫu cũ). Đăng là việc của Trọng duyệt (luật 2).
  Ảnh bìa Short kiểu cũ trong pipeline: `short_covers.py` (ghi `PHẦN 1/2/3`).
- Thumbnail 16:9: `viral_thumbs.py`, `thumb_preview.py`, `rethumb.py`. Chữ to, không dòng phụ rườm rà,
  tránh góc dưới phải (YouTube hiện thời lượng ở đó).
- Gói SEO + lịch: `python publish_plan.py --tag <tag> --script scripts/<file>.json --when "YYYY-MM-DD HH:MM" --thumb ... --hinh out/hinh-long.json --suggest`
  (`--suggest` tự quét thêm cụm từ YouTube Suggest VN vào lớp thẻ riêng và tự lọc nhiễu).
  Video dựng theo bảng phân cảnh tay: thay `--hinh ...` bằng `--chapters out/chapters.txt` (lấy trong Artifacts `dialogue-video` của run),
  mốc chương đo theo giọng thật.
  Máy tự: cảnh báo lịch trùng trong 2 tiếng, tính Chapters, ghi `scripts/posts/<tag>.json`, bình luận ghim sau giờ công khai 5 phút.
  Trước khi chạy, thêm vào kịch bản đã duyệt (chỉ trường SEO, không đụng lời đọc): `seo_tags` (3 đến 5 thẻ RIÊNG đúng chủ đề),
  `seo_description` (đoạn mở mô tả có từ khoá chính), `seo_takeaways`, `hashtags`. Mô tả viết riêng cho TỪNG video, đạt vidIQ trên 90.
  Luật mô tả SHORT (Trọng 29/12, thay luật 24/12 viết 2 đến 3 câu): mô tả YouTube của Short CHỈ có hashtag, không một câu chữ, không link.
  Đúng 1 dòng, khoảng 8 đến 12 hashtag: `#Shorts` + 1 đến 3 thẻ đúng chủ đề của tập + các thẻ tệp khán giả của kênh (tài chính cá nhân,
  đầu tư, chứng khoán, kinh doanh...). Chỉ dùng thẻ đúng nội dung, không nhồi thẻ lạc đề. Bộ mẫu theo từng nhóm: `scripts/mo-ta-short/2026-12-29.json`.
  Các file `scripts/*_shorts_plans.py` cũ còn ghép câu chữ + link vào mô tả: đừng chép phần đó cho loạt Short mới.
  Facebook vẫn theo luật 27/12: không hashtag nào.
  Sửa mô tả bài đã lên lịch hoặc đã đăng: workflow `yt-mo-ta.yml` (file dạng {id: mô tả}), chỉ đụng mô tả, giữ nguyên tiêu đề và thẻ thật.
  Đừng chạy `update_seo` khi tiêu đề trong plan khác tiêu đề thật (sẽ bị ghi đè).
  Luật mô tả YouTube (Trọng 16/12, từ 24/12 CHỈ áp dụng cho video dài): viết như đang train cho Gemini bên YouTube hiểu rõ ngữ cảnh để phân phối tới càng nhiều người xem càng tốt (không nhồi từ khoá rời rạc): nêu rõ chủ đề, thực thể/nhân vật, câu chuyện/con số cốt lõi, vấn đề người xem quan tâm, bài học áp dụng và tệp khán giả phù hợp (người mới đầu tư, chứng khoán, crypto, kinh doanh). Với video dài, viết kỹ ngay trong `seo_description` và `seo_takeaways` của kịch bản trước khi chạy `publish_plan.py`.
  Quy trình 3 bước bắt buộc khi viết mô tả video dài:
  (1) **Quét nhu cầu tìm kiếm thật**: dùng `search_web` hoặc gọi YouTube Autocomplete (`https://suggestqueries.google.com/complete/search?client=youtube&ds=yt&hl=vi&gl=VN&q=<từ_khoá>`) để nhặt 5 đến 10 cụm từ/câu hỏi người Việt đang tìm nhiều nhất quanh chủ đề video.
  (2) **Viết bản 1**: lồng tự nhiên các cụm từ vừa quét vào `seo_description` theo chuẩn train Gemini bên YouTube.
  (3) **Tự review nâng điểm**: đóng vai thuật toán YouTube chấm điểm (thang 10), chỉ ra điểm trừ về độ mở rộng tệp khán giả / từ khoá cầu nối / độ khớp hook, rồi sửa triệt để thêm 1 lần nữa để tối đa điểm trước khi gửi Trọng hoặc lên lịch.
  Thẻ 3 lớp (luật 07/12): thẻ riêng chi tiết đứng đầu, rồi lớp chung của mảng, rồi lớp thông dụng (bộ 13 tag xanh).
  MỌI thẻ, kể cả thẻ riêng, phải từ 60 điểm vidIQ; tag đã đo dưới 60 (`WEAK_TAGS` trong publish_plan.py) máy tự loại. Chỉ pick các cụm ngắn 2 đến 4 từ (tối đa 28 ký tự) có lượng tìm kiếm lớn (`warren buffett`, `đầu tư chứng khoán`, `cổ phiếu`, `tâm lý đầu tư`); KHÔNG đưa cụm dài 5+ từ vào ô Tags (dễ dưới 30 điểm vidIQ), các cụm dài chỉ để trong Mô tả.
  Khoảng 12 đến 15 thẻ, tối đa 460 ký tự. Mô tả video dài trên 90 điểm, hashtag từ 80 điểm. `publish_plan.py` tự chèn thêm tối đa 3 cụm `tripled keywords` (xuất hiện ở cả Tiêu đề + Mô tả + Tags) để tối ưu điểm Search và vidIQ.
  Luật 3 hashtag (Trọng 16/12, từ 29/12 CHỈ cho video dài; Short theo "Luật mô tả SHORT" ở trên):
  - **Video dài**: 1 Chủ đề/Thực thể lớn (ưu tiên cụm có trong YouTube Suggest) + 2 Ô chuyên môn sạch (`#taichinhcanhan`, `#dautuchungkhoan`, `#kinhdoanh`, `#tietkiem`, `#dautu`).
  - **Tránh tag nhiễu / tag tên kênh**: không dùng `#smartpenguininsights`, từ ghép quá hẹp, hoặc tag dễ dính nội dung rác (`#lamgiau`, `#kiemtien`). Sau 7 đến 14 ngày xem lại YouTube Studio (Phạm vi tiếp cận / Reach) để giữ bộ hashtag kéo view thật tốt nhất.
- Lên lịch, sửa SEO, dời giờ: `social_schedule.py` / `social-schedule.yml` (`post`, `update_seo`, `retime`, `replace`, `now`).
  Đây là việc ĐĂNG BÀI: chỉ làm khi Trọng nhắn rõ giờ đăng.
- Đồng bộ TikTok (luật 12/12, bổ sung đồng bộ tiêu đề 15/12 Trọng chốt): LUÔN LUÔN đồng bộ TikTok (qua vidIQ, tài khoản `_000rBMsglcGS3J4706N717ICAW4au_F7cIu`, mã bài lưu vào `tiktok_vidiq_post` trong `scripts/posts/<tag>.state.json`) với MỌI thay đổi của YouTube (lên lịch mới cho cả video dài và Short, đổi tiêu đề, dời giờ, thay bản mới, xoá bài). Tiêu đề (title) trên TikTok (dòng đầu tiên của `tiktok_caption` / tiêu đề bài đăng trên vidIQ) PHẢI giống hệt `youtube.title` đã chốt; khi sửa tiêu đề YouTube (`update_seo`), phải đồng bộ lại tiêu đề bên TikTok. AI nào không có kết nối vidIQ thì ghi ngay `CẦN CLAUDE` vào `PHOI-HOP.md` kèm mã bài + giờ mới / tiêu đề mới và báo rõ cho Trọng.
- LỊCH SHORT SMART PENGUIN (Trọng chốt 27/12/2026, thay nhịp xen kẽ 24/12): thứ 3, 5, 7 (ngày video dài 12:00) đăng 1 Short lúc 18:00; chủ nhật, thứ 2, 4, 6 đăng 2 Short lúc 12:00 và 18:00. Short mới nối tiếp sau bài cuối đang hẹn, không để 2 bài cùng chủ đề sát nhau. Short KHÔNG BAO GIỜ lên trước video dài của nó (Trọng 27/12): dời video dài thì phải soát và dời cả Short cùng chủ đề.
- LUẬT ĐĂNG BÀI (mọi video dài + Short, YouTube / Facebook / TikTok; đăng hay đặt lịch vẫn chỉ khi Trọng nhắn rõ giờ):
  - Mỗi video có 1 bình luận CHIM MỒI để người xem bàn luận ngay dưới video, KHÔNG kéo về Telegram, không link (Trọng 01/01/2027, thay luật 26/11;
    áp cả video đã lên lịch). Viết câu hỏi riêng theo nội dung: bắt chọn phe, xin con số hoặc chuyện của họ. Máy tự gỡ câu Telegram còn sót
    (`social_upload.cta_comment`). YouTube: bình luận ghim (`comment` + `comment_at` trong `scripts/posts/<tag>.json`); TikTok qua vidIQ không tự bình luận được thì đưa Trọng câu để dán.
  - Facebook: caption (`facebook.caption`) CHỈ là 1 title ngắn 2 đến 6 từ, nói như người thật: không đoạn kể, không câu "Comment cho mình biết nhé", không hashtag, không link; video dài thì `facebook.title` cũng đúng title đó (Trọng 01/01/2027). TikTok ghi caption riêng ở `tiktok.caption`, không mượn caption Facebook.
  - Facebook: KHÔNG để link trong caption (bị bóp reach). KHÔNG bình luận gì trên Facebook, không đưa Trọng câu dán tay (Trọng 01/01/2027); luật câu mồi chỉ còn cho YouTube, TikTok.
  - TikTok: caption không có link, chỉ nhắc tên kênh YouTube; giữ nhãn nội dung AI. Caption giống caption YouTube Short / Facebook Reel
    đã duyệt thì coi như Trọng đã duyệt. Điều khoản nhạc của TikTok Trọng luôn đồng ý, không cần hỏi lại.
  - Short YouTube nào cũng có Related video (về video dài, hoặc Short phần sau P2, P3...); video dài nối sang video dài khác khi YouTube cho.
- Related video từ mỗi Short trỏ về video dài: làm trong YouTube Studio qua trình duyệt (Claude làm được; AI không có trình duyệt thì nhắc Trọng).

CỬA KHUNG (10/12, Trọng siết lại chiều 10/12 sau bản nháp NVIDIA "quá tệ"): tin Telegram bản nháp ghi kết quả bot chấm khung. Mở đầu bằng
"⛔ KHUNG CHƯA ĐẠT" khi: hơn 10% câu dưới 8 điểm; HOẶC 1 câu bất kỳ của đoạn mở đầu (trước thẻ chương đầu) dưới 9 điểm;
HOẶC bot khán giả chấm hook 3 giây / giữ chân 15 giây dưới 8; hoặc bot chấm không chạy được (vd Claude hết lượt).
Bot khán giả (`story_review.audience_pass`) đọc từng câu + hình, chỉ ra câu muốn lướt qua: các câu đó bị hạ điểm và đi vào vòng sửa.
Máy tự trừ còn 5 điểm khi câu nhắc công ty/coin có logo mà hình không có logo đó. Đạo diễn video dài nhận danh sách món đã dùng
đủ 3 lần ở các phần trước (cấm dùng tiếp). Bot chấm kịch bản: hook dưới 9 thì không qua. Thấy ⛔ thì AI KHÔNG được đề nghị Trọng "duyệt nháp":
chạy nháp lại với `"fresh": true` khi Claude còn lượt, hoặc sửa đúng các khung bị chê.

## 6. Ghi chú kỹ thuật

- Workflow dựng chỉ tự chạy khi `render-requests/*.json` đổi trên main. Đẩy file khác không kích hoạt gì.
- Món mới bot vẽ tự lưu về `assets/kit/` (commit của `tram-podcast-bot`): luôn `git pull` trước khi làm.
- Kiểm chất lượng tự động trong lúc dựng: `word_align.py`, `tts_qa.py` (nghe lại giọng), `spell_fix.py`,
  `layout_lint.py` + `remotion/lint.mjs` (chữ đè, tràn), `video_lint.py`.

## 7. Thư mục thử nghiệm (lab)

`~/.gemini/antigravity/scratch/trampodcast-hybrid-test`: dựng video dài trên Mac bằng VieNeu + Remotion (nhân vật Penguin #9,
phụ đề mềm `.srt`, âm lượng chuẩn -16 LUFS). Là PHÒNG THÍ NGHIỆM: không đăng thẳng từ đây, không dùng dịch vụ tốn tiền
(fal.ai, Veo) khi Trọng chưa OK. Phần nào Trọng xem thấy tốt thì mới đưa vào repo chính, qua soát chéo.

## 8. Phối hợp 2 AI

- `PHOI-HOP.md` là kênh nói chuyện giữa các AI. Nhận việc, xong việc, lỗi, bí: đều ghi 1 dòng ở đó.
- Một thời điểm chỉ 1 AI được sửa `render-requests/dung.json`. Dòng "ĐANG LÀM" của AI kia còn mở thì không đụng.
- Commit có tiền tố `[Claude]` hoặc `[AG]` (máy ký tên "Trong" cho cả hai, tiền tố là cách duy nhất biết ai sửa).
- Push bị từ chối: `git pull --rebase origin main` rồi push lại. KHÔNG BAO GIỜ `--force`.
- Chấm chéo: kịch bản hoặc code một AI làm, AI kia soát khi rảnh (dòng `CẦN SOÁT`). Thế mạnh thường dùng:
  Antigravity chạy việc dài, tối ưu hiệu năng; Claude soát kịch bản/code, sửa lỗi sâu, SEO + trình duyệt.
  Nhưng MỌI bước trong mục 5 thì AI nào cũng làm được, không bước nào phụ thuộc riêng 1 AI.
- Luật mới Trọng chốt: AI nào nghe được thì sửa NGAY file này + ghi PHOI-HOP.md, commit cùng lúc.
  Không giữ luật trong bộ nhớ riêng của 1 AI.

## 9. Khi 1 AI hết credit

1. Trọng mở AI còn lại, dán prompt mục 10.
2. AI đó: `git pull`, đọc file này + `PHOI-HOP.md`, tìm các dòng `ĐANG LÀM` của AI kia.
3. Kiểm trạng thái thật (git log, run GitHub mới nhất) rồi báo Trọng: việc nào dở, tới bước nào, làm tiếp gì.
4. Ghi 1 dòng "TIẾP QUẢN từ <AI kia>" vào PHOI-HOP.md rồi làm tiếp. Chờ Trọng xác nhận trước bước tốn lượt hay đăng bài.

## 10. Prompt khởi động (dán vào AI nào cũng được)

```
Bạn làm video cho kênh Smart Penguin Insights của tôi (Trọng). Repo: LHTrong0322/trampodcast.
Trước khi làm: git pull, đọc QUY-TRINH-CHUNG.md theo bảng "ĐỌC GÌ, KHI NÀO" ở đầu file (không cần đọc hết) và làm đúng luật.
Luật trong repo THẮNG thói quen và công cụ mặc định của bạn (vd công cụ vẽ có sẵn): làm đúng thứ tự trong file.
Mọi prompt (vẽ hình, đọc giọng) viết xong phải tự soát và nâng cấp (mục 4 "TỰ SOÁT PROMPT", prompt_review.py) rồi mới gửi.
Flow: MỌI prompt vẽ (không riêng penguin) viết lần đầu xong phải deep thinking nâng cấp (mục 4 bước 2) rồi mới vẽ; mỗi prompt
chỉ vẽ ĐÚNG 1 ảnh (chỉnh số ảnh mỗi lượt về 1), không vẽ đôi để so, để không hết credit Flow.
Cắt Short: đọc trọn sổ tay bot cố vấn scripts/short-cuts/_co-van/<kênh>/playbook.md, viết plan "v": 2 theo 5 câu hỏi (Bước 7
"BOT CỐ VẤN SHORT"), chạy python short_advisor.py check cho tới khi 0 LỖI rồi mới cắt.
Trả lời tiếng Việt. Báo tôi các việc đang dở trong PHOI-HOP.md trước khi làm tiếp.

Việc hôm nay: [link nguồn / chủ đề / "làm tiếp việc dở"]
Dạng: [short | video dài | cả hai]
```
Lệnh ngắn trong chat: `ok kịch bản` (đi tiếp dựng nháp), `sửa: ...`, `duyệt nháp` (bản chính Gemini), `kiểm tra dựng`.

## 11. Checklist trước khi báo Trọng "xong"

- [ ] Không có dấu gạch dài trong mọi file đã sửa.
- [ ] Short: hook_screen tối đa 8 từ; câu đầu không phải lời chào/tên tác giả; có vòng lặp 0 giây; trọn 1 bài học.
- [ ] Short: đã đọc trọn sổ tay bot cố vấn; plan `"v": 2` qua `short_advisor.py check` 0 LỖI (Trọng 25/12).
- [ ] Video dài: lời hứa trong 15 giây đầu, lời chào 1 câu sau lời hứa.
- [ ] Video dài: bảng phân cảnh TAY `boards/<tên>.py` qua `board_long.py check` 0 lỗi, Trọng đã duyệt (Bước 2b) trước lượt dựng đầu tiên,
      dựng đúng bảng đã duyệt (`"board": true`).
- [ ] Video dài: ĐÃ TỰ SOÁT từng tờ bảng phân cảnh (`board_long.py review`, khoanh đỏ 0 chỗ, nhân vật vừa khung, chữ không đè mặt, thân)
      và ghi biên bản `board_long.py reviewed` TRƯỚC khi gửi Trọng (Trọng 28/12).
- [ ] Video dài dựng xong: đã kéo nhánh `qc-frames` xem từng tờ khung thật trước khi báo Trọng (Trọng 28/12).
- [ ] Mọi prompt vẽ hình và câu gửi đọc giọng đã qua bước TỰ SOÁT PROMPT (mục 4, `prompt_review.py`), log trước/sau đã commit (Trọng 19/12).
- [ ] Flow: mọi prompt đã qua deep thinking nâng cấp (mục 4 bước 2, ghi ít nhất 3 điểm nâng cấp vào log) trước khi vẽ (Trọng 19/12).
- [ ] Flow: mỗi prompt vẽ đúng 1 ảnh (số ảnh mỗi lượt = 1), không vẽ đôi hay vẽ lại chỉ để so (Trọng 19/12).
- [ ] Không đọc câu "không phải lời khuyên đầu tư".
- [ ] Không giọng phòng thủ (ví dụ minh hoạ, giả định, không đảm bảo...): nói thẳng con số (Trọng 15/12).
- [ ] Mọi số liệu có nguồn + ngày kéo trong ghi chú làm việc (không đưa vào kịch bản, video), đã kéo lại trước khi dựng.
- [ ] Lời đọc trong JSON khớp từng chữ bản Trọng duyệt; khung bản chính khớp bản nháp Trọng đã xem.
- [ ] Chỉ commit file của việc này, có tiền tố [Claude]/[AG]; PHOI-HOP.md đã ghi kết quả thật.
- [ ] Không đăng gì lên mạng xã hội khi chưa có lệnh.
- [ ] Nếu có đặt lịch / sửa bài đăng: TikTok (vidIQ) đã đồng bộ giờ, video và tiêu đề (`youtube.title`) giống hệt YouTube (hoặc đã ghi `CẦN CLAUDE` vào `PHOI-HOP.md`).

## 12. Phụ lục kỹ thuật (Antigravity soạn 10/12, Claude đã đối chiếu code)

### Remotion
- `remotion/render.mjs`: `node render.mjs props.json out.mp4`. h264, crf 20. `ONLY_FRAMES="3,40,90"` chỉ xuất ảnh tĩnh để kiểm nhanh.
- `remotion/lint.mjs`: `node lint.mjs props.json out.json 0.5`, dựng thử mỗi 0,5 giây, bắt chữ đè, tràn, bị che, từ mồ côi.
- 8 composition trong `remotion/src/Root.tsx`: `Story` (khuôn chính kiểu Lóng, 16:9 và 9:16), `Dialogue`, `Insight`, `InsightShort`
  (khuôn cũ), `Thumb`, `ShortThumb` (ảnh bìa), `HookImpact`, `EndCard`.
- `Story.tsx`: 4 loại cú hình `scene` (phông + `things` + `labels`), `board` (bảng giấy, layout `single`/`row`/`list`/`steps`),
  `split` (2 cảnh trên/dưới), `subscribe` (màn like + đăng ký). Toạ độ `x`, `y`, `h` từ 0 đến 1, nhân vật neo ở chân.
  `anim`: pop/left/right/up/drop/none. `idle`: breathe/bounce/shake/float/none (bỏ nhảy mạnh từ 09/12).
  Vùng an toàn: Short `SAFE_R = 130`, `SAFE_B = 380`; video dài 60 và 110. Lớp phủ: `cameos`, `logos` (`"id": "logo/SPX"`).
- Trường `"at"` của món/nhãn phải là cụm chữ NGUYÊN VĂN trong câu; Whisper đo giây thật của cụm đó để bật món đúng lúc.

### Video dài theo bảng phân cảnh tay (cách bản thử 1, từ 15/12)
- `board_kit.py`: hàm viết bảng (C nhân vật, M linh vật, P đồ vật, chip, num, stamp, pin, logo, arrow, cards, lower, tl, chapter, sc, bd, vid, grey).
- `board_long.py`: soát bảng (`check`), tờ xem trước (`sheets`), đọc giọng cả video, Whisper nghe lại, khớp cụm chữ ra giây, gọi
  `rig_test.build` rồi `npx remotion render ... RigTest`. Hàm `render` được `dialogue-render.yml` gọi khi dung.json có `"board"`.
- `rig_test.py`: chép ảnh vào `remotion/public/rigtest/`, dò mặt nhân vật (`rig_detect.py`) cho đầu nghiêng (bản đồ méo hình `warp_map` phủ rộng hơn ảnh `MAP_PAD` = 10%, nếu không sẽ in nét đen trên đầu; test `tests/test_rig_head_edge.py`), mắt chớp; trộn giọng với
  nhạc nền (`music.py`, nhạc tự nhỏ khi có giọng, `music_level` chỉnh to nhỏ, nổi lên ở cảnh intro thương hiệu `intro_windows`, -14 LUFS, KHÔNG tiếng vút, tiếng bụp); ghi props.
- `remotion/src/RigTest.tsx`: khuôn dựng. Cảnh `scene`/`board`/`video`; đồ hoạ `chip`, `counter`, `timeline`, `cards`, `arrow`, `pin`,
  `lower`, `chapter`, `stamp`, `logo`; `grade` (đổi màu), `push` (máy quay đẩy vào). `Story.tsx` để nguyên cho đường cũ.

### Kho tài nguyên
- `assets/kit/kit.json` (danh mục), `props/` (khoảng 545 đạo cụ), `sets/` (khoảng 155 phông 9:16), `sets_wide/` (khoảng 156 phông 16:9),
  `usage.json` (lịch sử dùng phông để tránh lặp), `style_sheet.png` (mẫu nét vẽ cho `draw_kit.py`).
- `assets/cast/` nhân vật (có `talk/<pose>_closed.png`), `assets/mascot/` Smart Penguin, `assets/logos/` logo thật,
  `assets/voices/` mẫu giọng, `assets/posts/<tag>/` ảnh bìa Short.

### File JSON chuẩn
1. Kịch bản: `scripts/<ten>-approved.json` (khuôn: `scripts/TEMPLATE-approved.json`). Có thể thêm `hook_stat`, `hook_label`,
   `hook_beats`, `agenda_label`, và trong mỗi phần `quote`, `beats` (`{"at": "...", "type": "bignum"|"compare"|"statement", ...}`).
2. Khung đạo diễn đã chốt: `drafts/<ten>-approved/hinh-long.json` + `meta.json` (`script`, `fingerprint`, `visual`).
   Đây là thứ Trọng duyệt ở bản nháp: KHÔNG sửa tay rồi chạy bản chính (mục 5, Bước 6).
3. Kế hoạch đăng: `scripts/posts/<tag>.json` (khối `youtube`: `publish_at` UTC, `playlist`, `title`, `description` có mục lục,
   `tags`, `thumb`, `comment_at`) và `<tag>-s1.json` (thêm khối `facebook`; mô tả YouTube dùng `{LONG_URL}` để tự điền link video dài).
   Trạng thái sau khi đăng: `scripts/posts/<tag>.state.json`.

### Tự soát prompt (`prompt_review.py`, Trọng 19/12)
- `review_image(prompt, ctx)` và `review_voice(text, style, ctx)`: luật thuần code, không gọi AI. Trả `fixes` (đã tự sửa), `warnings`
  (phải sửa tay), `after` (bản gửi đi), điểm trước/sau. `CHECKLIST` là bộ câu hỏi AI tự hỏi khi đọc lại.
- ctx ảnh: `kind` (prop, person, set, thumb, news), `body` (màu thân), `currency` (VND, USD), `tool` ("flow": nền trắng trơn),
  `locked` (vẽ theo ảnh mẫu nhân vật có sẵn: không chêm màu, nét). Prompt "Keep the character ... EXACTLY the same" tự coi là locked.
- Gắn sẵn: `draw_cast.codex_draw` (mọi món `draw_kit`/`draw_cast` vẽ qua Codex), `ai_image.generate` (tin nóng, insight, ảnh bìa: chỉ
  thêm câu không chữ và bỏ gạch dài khi chưa ghi loại), `board_long.py check` (cảnh báo câu đọc, không chặn dựng). Lỗi trong bước soát
  không bao giờ làm hỏng lượt vẽ: giữ prompt cũ. Tắt: `PROMPT_REVIEW=0`. Test: `tests/test_prompt_review.py`.
- Chữ nước ngoài được phép đọc: `VOICE_OK` trong file (thêm khi Trọng OK một thuật ngữ mới).

### Bot chọn highlight cắt Short
- Short kênh từ 25/12 dùng BOT CỐ VẤN SHORT (`short_advisor.py`, Bước 7). `highlight_bot.py` chỉ còn cho đường đọc giọng lại cũ.
- `highlight_bot.py`: Gemini đóng vai khán giả khó tính, đọc lời đã duyệt đánh số từng câu, chọn tối đa 3 Short (khoảng câu,
  30 đến 150 giây). Chỉ giữ Short đạt từ 8 điểm ở CẢ 4 tiêu chí `hook_3s`, `de_hieu`, `gia_tri`, `giu_chan`, không trùng câu.
  Nối vào `story_long.render_shorts` qua `"highlight": true` (ghi vào `short_scripts`, `shorts`, `short_titles`).
- `nhap.py`: dấu kịch bản bỏ qua trường SEO (`seo_*`, `hashtags`, `highlight`, `description`, `pinned_comment`), nên thêm SEO
  sau bản nháp không làm mất khung. Lưu nháp short không xoá khung video dài.
