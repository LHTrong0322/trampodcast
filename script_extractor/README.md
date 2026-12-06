# Script Extractor

Lấy toàn bộ lời thoại từ video/audio để làm tư liệu kịch bản cho Smart Penguin Insights.
Chạy 100% trên Mac M2, không dùng API trả phí.

Nguồn hỗ trợ: YouTube (Shorts + video dài), TikTok, Instagram Reels, Facebook Reels (nếu nền tảng cho xem không cần đăng nhập),
file MP4, MOV, MP3, WAV, M4A trên máy.

## Dùng hằng ngày

Mở Terminal, vào thư mục này:

```bash
cd ~/Desktop/trampodcast-mascot/script_extractor
```

| Việc | Lệnh |
|---|---|
| Lấy 1 link | `./se get "https://www.youtube.com/shorts/..."` |
| Lấy nhiều link một lần | `./se get link1 link2 link3` |
| Lấy cả danh sách (mỗi dòng 1 link) | `./se get danh_sach.txt` |
| Lấy từ file trên máy | `./se file ~/Desktop/video.mp4` |
| Batch bị ngắt (tắt máy, mất mạng) | `./se resume` |
| Xem thư viện đã có | `./se list` |
| Đọc bản sạch của 1 video | `./se show youtube:VIDEO_ID` |
| Soát chữ nghe nhầm (ra proofread.md) | nhờ Claude trong chat, hoặc `./se proofread youtube:VIDEO_ID --run` |
| Clone kịch bản (video EN: dịch 100% sang VN; video VN: học khung) | dán khối trong `MASTER_PROMPT_CLONE.md` vào chat |
| Kiểm kịch bản tiếng Việt có chép video gốc tiếng Việt không | `./se overlap <nháp.md> <key gốc>` |
| Phân tích nội dung 1 video | `./se analyze youtube:VIDEO_ID --run` |
| Phân tích cả batch (tìm pattern chung) | `./se analyze batch:BATCH_ID --run --name ten-nhom` |

Tuỳ chọn thêm cho `get` / `file`: `--force` (làm lại dù đã có), `--whisper` (bỏ phụ đề gốc, luôn nghe bằng Whisper),
`--lang vi` (ép ngôn ngữ), `--engine faster` (dùng engine dự phòng).

Cách nhanh nhất: dán link vào chat Claude Code và nói "lấy script video này". Claude chạy lệnh và đọc kết quả giúp.

## Pipeline

1. **Phụ đề gốc** (nhanh nhất, không tải video): ưu tiên phụ đề chính thức đúng ngôn ngữ gốc, sau đó phụ đề tự động
   của ngôn ngữ gốc. Không bao giờ lấy phụ đề tự động đã bị nền tảng DỊCH sang ngôn ngữ khác.
   Riêng tiếng Việt: phụ đề TỰ ĐỘNG của YouTube kém hơn Whisper (không dấu câu, hay sai chữ, ví dụ "BTC thật" thay vì "BTC sập"),
   nên gặp là chuyển sang Whisper. Phụ đề chủ kênh tự đăng vẫn dùng. Đổi danh sách ở `whisper_over_auto_langs` trong config.
2. **Tải audio**: chỉ tải luồng âm thanh, FFmpeg chuẩn hoá về WAV 16 kHz mono. Xoá file tạm sau khi xong
   (muốn giữ thì đặt `keep_audio: true`).
3. **Whisper local**: MLX Whisper chạy GPU Metal của M2, model `whisper-large-v3-turbo`, tự nhận ngôn ngữ.
   Model tải 1 lần vào `models/` (1,6 GB), giữ trong RAM suốt batch.
4. **Lỗi**: báo nguyên nhân cụ thể (riêng tư, đã xoá, đòi đăng nhập, chặn khu vực, DRM, lỗi mạng...).
   Lỗi mạng/429 tự thử lại tối đa 3 lần. Không vượt paywall, DRM, giới hạn truy cập. Không bịa transcript:
   video không có lời thì báo lỗi `no_speech`, không trả về chữ.

## Mỗi video lưu gì

`transcripts/<nền tảng>/<ID>/`

| File | Nội dung |
|---|---|
| `meta.json` | ID, link, nền tảng, tiêu đề, kênh, độ dài, ngôn ngữ, cách lấy, model, ngày lấy, trạng thái, lỗi. Không lấy được thì để `null` |
| `raw.txt` | Lời thoại gốc đúng chữ nguồn trả về, chưa sửa gì |
| `clean.md` | Bản sạch: bỏ timestamp, gỡ dòng lặp, chuẩn hoá dấu câu, ngắt đoạn. Đầu file ghi rõ máy đã chỉnh những gì |
| `timestamps.srt` | Bản có mốc thời gian để đối chiếu |
| `segments.json` | Chi tiết từng đoạn, kèm độ tin cậy của Whisper |

Đánh dấu trong bản sạch:
- `[không rõ: ...]`: Whisper nghe kém tin cậy đoạn này, nên nghe lại.
- `[nghi Whisper tự thêm, kiểm lại: ...]`: câu Whisper hay tự bịa khi gặp nhạc/im lặng (ví dụ "đăng ký kênh..."). Giữ lại để người kiểm, không xoá.

Bản sạch chỉ chỉnh cơ học theo luật cố định, KHÔNG dùng AI viết lại, không tóm tắt, không dịch.
Phân tích và viết lại (do AI làm) nằm riêng ở `analysis/` và `rewritten_scripts/`.

Thư viện + cache: `cache/library.sqlite`. Video đã lấy xong thì lần sau trả kết quả ngay, không tải lại.

## Soát chữ nghe nhầm (proofread)

Whisper sai khoảng 6% chữ tiếng Việt, chủ yếu là chữ âm gần giống ("thị trường tranh" thay vì "chanh", "cụ phần" thay vì "cổ phần").
Máy không tự biết mình sai ở mấy chỗ này, nên cần Claude đọc theo ngữ cảnh.

- Claude chỉ trả DANH SÁCH SỬA (chữ máy nghe, chữ sửa, lý do). Code áp đúng từng chỗ, chỗ không khớp chữ thì từ chối.
  Claude không thể lặng lẽ viết lại câu khác.
- Kết quả ra `proofread.md`: chữ sửa in đậm kèm số [n], bảng lý do ở cuối. `raw.txt` và `clean.md` giữ nguyên.
- Tên người, tên dự án chỉ sửa khi ngữ cảnh chứng minh được. Ví dụ "Kai" không tự sửa thành "Kyle" vì transcript không đủ căn cứ.
- Test trên short "thị trường chanh": sai số 5,8% xuống 2,9%.

Cách chạy:
- Trong chat (không tốn thêm): nói "soát chính tả video <key>". Claude chạy `./se proofread <key>`, đọc prompt, rồi áp bằng `./se proofread <key> --apply <file json>`.
- Tự động: `./se proofread <key> --run` (gọi `claude -p`, tốn hạn mức gói Pro). Cả batch: `./se proofread batch:<id> --run`.

## Batch

- Hàng đợi tự tạo, thanh tiến độ, log ở `logs/batch-<id>.log`.
- 3 video lấy phụ đề / tải audio song song, Whisper chạy 1 video mỗi lúc (RAM 16 GB an toàn, GPU không tranh nhau).
  Đổi ở `config/settings.json` (`fetch_workers`).
- 1 video lỗi không làm dừng batch. Bị ngắt giữa chừng: `./se resume` chạy tiếp phần còn lại.
- Xong batch có báo cáo: `logs/batch-<id>-report.md`.

## Phân tích nội dung (Content Intelligence)

`./se analyze <key> --run` làm 2 lớp:
1. Máy đếm (không đoán): độ dài, tốc độ nói (chữ/phút), câu mở đầu 15 giây, câu hỏi, câu kêu gọi hành động,
   câu có số liệu cần fact-check. Ghi ở `analysis/<key>-facts.json`.
2. Claude phân tích 13 mục: chủ đề, hook, key insights, cấu trúc kể chuyện, nỗi đau khán giả, cảm xúc, kỹ thuật giữ chân,
   giá trị giáo dục, CTA, điểm mạnh, điểm yếu, cần fact-check, ý tưởng video mới.
   Chạy bằng `claude -p` (gói Pro, không phải API trả phí). Bỏ `--run` thì chỉ soạn prompt ở `analysis/<key>-prompt.md` để dán vào chat.

Nhiều video: thêm phần pattern chung và chủ đề nổi bật trong tập video.

## Instagram / Facebook đòi đăng nhập

Mặc định không dùng đăng nhập. Nếu báo lỗi "đòi đăng nhập":
- Cách 1: tải video về máy rồi `./se file <đường dẫn>`.
- Cách 2: trong `config/settings.json` đặt `"cookies_from_browser": "brave"` (hoặc `"chrome"`), để yt-dlp dùng phiên đăng nhập
  của chính Trọng trên trình duyệt đó. Chỉ xem được những gì tài khoản Trọng được xem.

## Cài lại từ đầu

```bash
./setup.sh
```

Cài Python 3.12 riêng trong `.venv/` (không đụng Python của máy), yt-dlp, MLX Whisper, faster-whisper, FFmpeg đóng gói sẵn.

## Kiểm thử

```bash
.venv/bin/python -m pytest tests -q
./se bench <file mẫu> [file lời đúng .txt]
```

## Benchmark engine trên Mac M2 16 GB

Kết quả đầy đủ: `logs/benchmark.md` (chạy lại bằng `./se bench`).

Mẫu: smart-penguin-20261121-1615-short1-9x16.mp4, dài 37s

| Engine | Model | Ngôn ngữ | Thời gian | Nhanh hơn thời gian thực | Sai số chữ (WER) | RAM đỉnh tiến trình |
|---|---|---|---|---|---|---|
| mlx | mlx-community/whisper-large-v3-turbo | vi | 4.4s | 8.3x | 5.8% | 1.0 GB |
| mlx | mlx-community/whisper-small-mlx | vi | 2.3s | 15.8x | 6.5% | 1.0 GB |
| faster | small | vi | 9.6s | 3.8x | 7.2% | 1.1 GB |
| faster | large-v3-turbo | vi | 25.6s | 1.4x | 4.3% | 2.0 GB |

RAM là bộ nhớ CPU của tiến trình; model MLX nằm thêm trong bộ nhớ GPU dùng chung (khoảng 1,6 GB với turbo).

Chọn mặc định: **MLX + large-v3-turbo**. Nhanh gấp khoảng 6 lần faster-whisper cùng model, sai số chỉ kém 1,5 điểm.
Video 10 phút mất khoảng 1 đến 1,5 phút nghe. faster-whisper giữ làm dự phòng (`--engine faster`) khi MLX lỗi.
whisper.cpp: chưa đưa vào vì máy không có Homebrew/cmake để build bản Metal; MLX đã dùng GPU Metal nên không cần thêm.
