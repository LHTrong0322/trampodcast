"""Mẫu nội bộ 22/12: đoạn kết chung cho mọi video (câu hỏi bình luận chung chung, màn like + đăng ký, câu "Yêu quý các bạn.").
Không đăng. Đoạn kết like + đăng ký do board_long tự thêm từ câu CTA."""
from board_kit import *

TOTAL = 1

SHOTS = [
    bd(
        "Bạn thấy câu chuyện hôm nay thế nào",
        [M("think", x=0.80, h=0.50)],
        mg=[chip("Bình luận cho mình biết nhé", 0.40, 0.46, at="Bình luận", color=GOLD, size=64)],
    ),
]
