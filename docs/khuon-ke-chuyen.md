# Khuôn kể chuyện kiểu Lóng (03/12/2026)

Trọng xem bản Buffett khuôn đối thoại và chê "chữ và hình không liên quan". Tham khảo video Lóng (youtube a_YB3hTgGSE), Trọng muốn đúng chất đó.

## Lóng làm gì, mình làm theo thế nào

| Lóng | Khuôn mới (story.py + remotion/src/Story.tsx) |
|---|---|
| Giọng kể ở ngoài, không bong bóng, không phụ đề | Giọng Ludo@kol đọc ngoài khung, không bong bóng, không phụ đề |
| Câu nào cũng có hình riêng | Mỗi câu đọc có 1 đến 4 "cú hình", cú thứ 2 trở đi đổi đúng lúc đọc tới cụm chữ "at" |
| Món trong hình hiện ra đúng lúc nói tới | Mỗi món có "at", mốc giây lấy từ giọng thật bằng Whisper |
| Bảng trắng infographic: tiêu đề, icon, số to, nguồn | Cú hình "board": tiêu đề gạch vàng, từng ô icon + số + chú thích hiện dần, dòng nguồn |
| 1 bộ tranh vẽ tay dùng đi dùng lại (cùng phố, cùng nhân vật) | Bộ đồ nghề cố định assets/kit, máy tự ghép cảnh |
| Linh vật thò vào phản ứng | "cameo": Smart Penguin thò từ góc dưới vài giây |
| Tiếng bụp, tiếng vút | Máy tự tổng hợp tiếng bụp mỗi lần 1 món bật ra, tiếng vút lúc đổi hình |

## Vì sao tranh đồng đều (cái Trọng bảo "fix triệt để")

Không vẽ tranh mới cho từng video nữa. Chỉ có 1 bộ đồ nghề:
- `assets/kit/sets/`: phông trống (con phố, ngân hàng, sàn giao dịch, nhà, văn phòng, Fed, trường quay, công viên, biển, thành phố đêm) + 3 phông cũ.
- `assets/kit/props/`: khoảng 75 đạo cụ nền trong suốt, CHỈ thuộc chủ đề kênh (coin, tiền, vàng, ví, biểu đồ, ngân hàng, Fed, ETF, AI chip, bài học đầu tư...). Không có xe cộ, thể thao, nấu ăn.
- Nhân vật: Smart Penguin (thêm 10 tư thế thò vào: peek, popcorn, calculator...), FOMO, cụ Buffett.
- Mọi món vẽ theo CÙNG 1 tờ mẫu nét `assets/kit/style_sheet.png` (phòng gỗ, Smart Penguin, FOMO, cụ Buffett, tranh ngân hàng).

Video sau cần món chưa có: `python story.py check` báo "THIẾU ...", thêm 1 dòng vào `assets/kit/kit.json`, chạy `python draw_kit.py --first <tên>` trên Mac (Codex gói Plus). Món mới ở lại trong bộ cho mọi video sau, nên bộ ngày càng đủ và video càng nhanh.

Duyệt cả bộ: mở `assets/kit/review.html` (chạy `python draw_kit.py --sheet` để làm mới). Món chưa đạt: `python draw_kit.py --redo props/<tên>`.

## Lệnh

    python story.py check  scripts/buffett-story.json
    STORY_DRAFT=1 python story.py stills scripts/buffett-story.json out/   # duyệt nháp kể cả khi bộ còn thiếu món
    python story.py render scripts/buffett-story.json out.mp4             # chạy trên GitHub (có key Gemini)

Dựng trên GitHub: sửa `render-requests/dung.json` thành `{"script": "scripts/buffett-story.json", "note": "..."}` rồi push. Workflow dialogue-render.yml thấy `"kind": "story"` thì dùng story.py, không thì dùng khuôn đối thoại cũ.

## Kịch bản

Xem ví dụ đầy đủ `scripts/buffett-story.json`. Mỗi câu: `text` (lời đọc), `shots` (cú hình), `cameo` (tuỳ chọn).
- scene: `set`, `things` (món: tên đạo cụ hoặc "nhân vật/tư thế", x, y là chân món tính theo tỉ lệ khung, h là chiều cao), `labels` (nhãn chữ ngắn).
- board: `title`, `items` (icon, big, text, count để đếm số), `layout` (single, row, list, steps), `source`.
- split: `top`, `bottom` là 2 cảnh nhỏ, mỗi cảnh có `label`, `labelColor`, `labelAt`.

## Tin nóng tự ghép cảnh (04/12/2026)

Trọng chốt 04/12: kênh Lóng chỉ là vibe HÌNH, nội dung giữ cách viết cũ của kênh (như video index fund): đường chính là news_flash.format = story (bộ viết insight cũ + story_bot làm đạo diễn hình). Phần dưới là đường DỰ PHÒNG cho kịch bản khuôn đối thoại (chỉ chạy khi format = dialogue và visual = story); cảnh kêu gọi đăng ký (cta_line) dùng chung cho cả 2 đường.

- `story_auto.py` đổi kịch bản đối thoại thành kịch bản kể chuyện, không đổi 1 chữ lời thoại: skit/teach thành cảnh có nhân vật + đạo cụ bật ra đúng từ khoá, bignum thành bảng số to rồi cảnh phản ứng, versus thành màn hình chia đôi, tranh chèn của bot thành cảnh ghép từ bộ đồ nghề. Câu nhỏ nào chưa có hình riêng thì máy ghép 1 cảnh từ đạo cụ của câu đó.
- Mỗi câu đọc bằng giọng người nói (FOMO giọng FOMO, Smart Penguin giọng Ludo).
- Cuối video luôn có cảnh kêu gọi like + đăng ký có giá trị (`cta_line`, kiểu hình `subscribe`): tiêu đề lời hứa, 3 thẻ lợi ích bật đúng lúc đọc, nút ĐĂNG KÝ bị bấm thành ĐÃ ĐĂNG KÝ, chuông, like, dòng "Không phải lời khuyên đầu tư". 3 bộ lời (tin sập/hoảng, tin lớn, bài học) để không lặp.
- Công tắc: `sources.yaml` news_flash.visual = story (đổi dialogue để quay lại hình khuôn đối thoại cũ). Ghép cảnh lỗi thì bot tự lùi về khuôn cũ.
- Dựng tay 1 kịch bản đối thoại theo kiểu này: `render-requests/dung.json` ghi `{"script": "...", "visual": "story", "note": "..."}`.
- Thử trên máy: `python story_auto.py kịch_bản_đối_thoại.json ra.json` rồi `STORY_DRAFT=1 python story.py stills ra.json out/`.

## Logo dự án (luật cứng, Trọng 04/12/2026)

Dự án nào được nhắc trong lời đọc (coin, cổ phiếu, chỉ số) thì video tự bật logo dự án đó ở góc trên, đúng lúc giọng đọc tới tên
(`project_logos.py` dò tên, `story.project_logos` đặt mốc, `LogoView` trong `remotion/src/Story.tsx` vẽ huy hiệu).
Cùng 1 dự án nhắc lại trong 15 giây thì không bật lần nữa; cảnh kết đăng ký kênh không chen logo.
Logo lưu ở `assets/logos/<MÃ>.png` (thiếu thì tự tải 1 lần: coin từ CoinGecko, cổ phiếu từ kho logo công ty).
Tải không được thì hiện mã dự án trong vòng tròn và log báo "THIẾU LOGO": thêm file PNG vào `assets/logos/` là xong.

## Video dài 16:9 (04/12/2026)

Trọng chốt 04/12: video dài cũng dùng khuôn hình này, nội dung vẫn viết như cũ (insight_lab, kiểu video index fund).

- `story_long.py` chia kế hoạch đã duyệt thành: Mở đầu (hook + intro), từng phần, Tóm lại. Mỗi khối nhờ `story_bot.direct(..., wide=True)` làm đạo diễn hình cho khung ngang. Lời đọc không đổi 1 chữ.
- Mỗi phần tự mở bằng bảng tên chương "Phần i/n", mốc chương YouTube lấy đúng giây câu đầu của phần.
- Phông ngang: `assets/kit/sets_wide/` (vẽ lại từ chính phông dọc nên cùng 1 nơi). Thiếu bản ngang thì dùng tạm phông dọc. Vẽ bù: `python draw_kit.py --redo wide/<tên>`.
- Short 9:16 cắt ra (plan["shorts"]) dựng bằng khuôn short như tin nóng, kết bằng cảnh like + đăng ký kênh.
- Phần Tóm lại luôn có câu `insight.long_cta` (like và đăng ký kênh).
- Công tắc: `sources.yaml` insight.style = story (để trống hoặc xoá dòng là quay về cách dựng cũ). Khuôn mới lỗi giữa chừng thì bot tự quay về cách cũ.
- Khuôn mới mặc định KHÔNG tự đăng (insight.story_autopost: false), chỉ gửi Telegram cho Trọng duyệt.
- Thử trên Mac: `STORY_ASK=gpt STORY_DRAFT=1 python story_long.py stills scripts/index-fund-approved.json out/`.

## Bot chấm từng khung trước khi dựng (04/12/2026)

Trọng chê "nội dung và hình ảnh chẳng liên quan" (nói vợ cụ Buffett mà hình trái tim, thiếu logo S&P 500). Nên giờ:

- Luật số 1 của đạo diễn hình: nói tới ai thì có người đó, nói tới vật gì thì có vật đó, nói tới công ty, chỉ số, coin thì có LOGO THẬT (`logo/<MÃ>`, vd `logo/SPX`). Không dùng món na ná lạc nghĩa.
- Món bộ chưa có: đạo diễn khai báo trong "new", máy vẽ NGAY bằng Codex theo tờ mẫu nét (`draw_kit.draw_new`, không giới hạn số món), thêm vào `kit.json`. Người thật vẽ thành penguin kiểu Pudgy. Trên GitHub, `save_kit.sh` lưu món mới về nhánh main để video sau dùng lại.
- `story_review.py`: dựng ảnh tĩnh từng cú hình (lúc món cuối đã bật ra), ghép 6 khung 1 tờ, Claude chấm 1 đến 10 từng khung so với câu đang đọc. Câu có khung dưới 7: đạo diễn làm lại theo góp ý, chấm lại, tối đa 2 vòng, chỉ nhận bản tốt hơn. Kết quả ghi vào tin Telegram ("Bot chấm khung: ...").
- Chạy ở: video dài (story_long), short cắt ra, tin nóng (news_flash.build_story). Tắt: biến môi trường STORY_REVIEW=0.
- Logo chỉ số, sàn Việt Nam (VN30, HOSE, VNDiamond...) máy không tự tải: tin Telegram báo "THIẾU LOGO", Trọng gửi file PNG vào `assets/logos/<MÃ>.png`.
- Thử trên Mac: `STORY_ASK=gpt python story_review.py <kế hoạch.json> <kịch bản hình.json> <thư mục> wide`.

## Mỗi video có cảnh mới (05/12/2026)

Trọng duyệt Buffett lần 6 và dặn: "cứ lặp đi lặp lại vài cảnh quen thuộc cho nhiều video thì user sẽ chán, cần vẽ thêm".

- `assets/kit/usage.json`: nhật ký phông, đạo cụ từng video. Trọng 05/12: CHỈ video đăng công khai mới tính. Đạo diễn ghi bản NHÁP (theo mã `plan["tag"]` + mục short1/long, sửa lại thì ghi đè); lúc đặt lịch đăng `social_schedule.post` gọi `draw_kit.mark_public` chuyển thành công khai, mốc giờ = giờ đăng. Video dựng tay: ghi `"story": "<kịch bản hình>"` trong kế hoạch đăng scripts/posts/<mã>.json.
- Danh sách phông gửi đạo diễn có nhãn theo khoảng cách (Trọng 05/12: "cách nhau xa xa có thể dùng lại còn 2 video cạnh nhau thì hạn chế, không phải cấm hẳn"): phông 2 video gần nhất vừa dùng ghi "VỪA DÙNG: hạn chế" (tối đa 1 cú hình), dùng cách đây từ 3 video trở lên hoặc lâu chưa dùng thì dùng lại thoải mái. Bảng trắng 1 ô tối đa 2 cái.
- Đạo diễn được khai báo PHÔNG mới (`"new": [{"kind": "set", ...}]`), máy vẽ ngay bằng Codex theo tờ mẫu nét (`draw_kit.draw_new`), tối đa `MAX_NEW_SETS` = 2 phông mỗi lượt; video dài vẽ thêm bản ngang.
- `save_kit.sh` lưu phông mới (sets, sets_wide) và nhật ký về nhánh main để video sau dùng lại.
- Quay lại như cũ: đặt `MAX_NEW_SETS = 0` trong draw_kit.py (đạo diễn không được vẽ phông mới), hoặc `STORY_DRAW=0` để tắt vẽ thêm hoàn toàn.
- Số liệu phải có hình minh hoạ (Trọng 05/12: "số liệu kèm thêm 1 hình là đạt, còn số trống trơn không có gì minh hoạ là tệ"): luật trong lời dặn đạo diễn, và `story_bot.numbers_have_icons` gắn Smart Penguin chỉ vào số cho ô bảng có số mà thiếu hình.

## Bản nháp giọng free trước khi đốt lượt Gemini (Trọng duyệt 07/12/2026)

1. Nháp: `render-requests/dung.json` thêm `"draft": true`, ví dụ
   `{"script": "scripts/x-approved.json", "visual": "long", "draft": true, "note": "..."}` rồi push.
   Đọc giọng free VieNeu Hải Đăng (không tốn lượt Gemini), đạo diễn + chấm khung như thường, gửi Telegram
   có nhãn "BẢN NHÁP", lưu khung hình vào `drafts/<tên kịch bản>/` trên main (`nhap.py`).
2. Trọng chê thì sửa kịch bản, chạy nháp lại. Kịch bản sửa lời thì khung nháp cũ tự bỏ. Chỉ chê hình mà không sửa lời
   thì thêm `"fresh": true` để đạo diễn lại; không có thì nháp chạy lại dùng khung cũ (vd khi chỉ chỉnh giọng, khoảng nghỉ).
3. Trọng duyệt: bỏ `"draft"`. Bản chính đọc giọng Ludo trên ĐÚNG khung của bản nháp, không đạo diễn hay chấm lại
   (đỡ cả lượt Claude, Codex). Muốn đạo diễn lại từ đầu: `"fresh": true`.

Trần lượt: mỗi lượt chạy vẽ tối đa `KIT_DRAW_BUDGET` ảnh (mặc định 40, phông tính 2), chạm trần thì báo Telegram.
Trước khi đọc giọng Gemini, máy đếm số câu phải đọc mới (câu có trong kho không tính); quá khoảng 40 câu/ngày thì báo
trước trên Telegram là mất mấy ngày. Ví dụ Trọng chê thêm vào `qc/qc_hinh.md`, `qc/qc_script.md`; góc nhìn kênh ở `qc/kho_loi.md`.

Khoảng nghỉ như người thật (Trọng 07/12, `dialogue.natural_pause`): hết câu nghỉ 0,5 giây, câu hỏi 0,7, câu ngắt giữa chừng 0,25,
hết một chương 1,1. Khoảng nghỉ tính vào độ dài câu nên hình vẫn khớp giọng.
