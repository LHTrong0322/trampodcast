---
name: impact
description: Tóm tắt bàn giao đoạn chat hiện tại thành 1 khối ngắn để Trọng dán sang chat mới, Claude nắm ngay bối cảnh mà không phải đọc lại cả chuỗi dài (tiết kiệm credit). Dùng khi Trọng gõ /impact, hoặc nói "tóm tắt để sang chat mới", "bàn giao", "chat dài quá rồi", "handoff".
---

# /impact: tóm tắt bàn giao sang chat mới

Mục tiêu: chat mới chỉ cần đọc khối này (khoảng 300 đến 700 từ) là làm tiếp được đúng ý, không hỏi lại điều đã chốt, không làm lại việc đã xong. Chat càng dài thì mỗi tin nhắn càng tốn credit, nên bàn giao sớm khi chuyển sang việc mới.

## Quy tắc
- Tiếng Việt dễ hiểu. KHÔNG dùng dấu gạch ngang dài (em dash, en dash).
- Chỉ ghi điều có trong đoạn chat hoặc đã kiểm chứng bằng lệnh. Trạng thái "đã đẩy lên GitHub", "workflow đã chạy" phải kiểm tra thật trước khi ghi (vd `git ls-remote`). Không chắc thì ghi "chưa kiểm tra".
- Ghi QUYẾT ĐỊNH và LÝ DO của Trọng, không chép lại cả cuộc trao đổi.
- Không ghi secret, token, mật khẩu, email. Chỉ ghi tên secret.
- Không lặp lại điều đã có sẵn trong CLAUDE.md, HANDOFF.md hay skill (chat mới tự đọc được). Chỉ ghi điều MỚI của đoạn chat này.
- Ghi đường dẫn file, tên nhánh, mã commit, link Release cụ thể để chat mới tìm ngay, khỏi dò lại.

## Định dạng đầu ra
In đúng 1 khối code (```text ... ```) để Trọng bấm copy, theo khung:

```text
BÀN GIAO TỪ CHAT TRƯỚC (<ngày giờ>) | Repo: <owner/repo>, nhánh <...>

MỤC TIÊU: <1 đến 2 câu Trọng đang muốn đạt được>

ĐÃ CHỐT (không hỏi lại):
- <quyết định> (lý do ngắn)

ĐÃ XONG (đã kiểm chứng):
- <việc> | <file/commit/link>

ĐANG DỞ / CHỜ TRỌNG:
- <việc> | <đang kẹt ở đâu, ai cần làm gì>

VIỆC TIẾP THEO (theo thứ tự):
1. <bước cụ thể>

BÀI HỌC / BẪY ĐÃ GẶP:
- <lỗi, nguyên nhân, cách tránh>

FILE VÀ ĐƯỜNG DẪN QUAN TRỌNG:
- <đường dẫn>: <là gì>

CÂU MỞ ĐẦU CHO CHAT MỚI: "Đọc bàn giao trên, <việc cần làm ngay>."
```

Sau khối code, viết 1 dòng: chat này nên dừng ở đây, mở chat mới và dán khối trên.
Nếu đoạn chat có sửa code chưa gộp hay chưa đẩy, thêm vào ĐANG DỞ: nhánh nào, phần nào sẽ bị ảnh hưởng khi gộp, cách quay lại.
