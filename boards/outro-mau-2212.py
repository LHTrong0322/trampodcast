"""Mẫu nội bộ 22/12: đoạn kết mới cho Trọng xem (câu hỏi bình luận, màn like + đăng ký, câu "Yêu quý các bạn..."). Không đăng.
Cảnh câu hỏi lấy từ cảnh cuối video Trump bản 2. Đoạn kết like + đăng ký do board_long tự thêm từ câu CTA."""
from board_kit import *

TOTAL = 1

SHOTS = [
    bd(
        "Còn bạn, nếu được chọn",
        [M("think", x=0.86, h=0.46)],
        props=[P("prop_trump_tower_model", 0.22, 0.52, 0.28), P("prop_trump_name_sign", 0.56, 0.44, 0.20)],
        mg=[chip("Tòa nhà hay cái tên?", 0.40, 0.18, color=GOLD, size=64), chip("Bình luận cho mình biết nhé", 0.40, 0.80, at="Bình luận", color=INK)],
    ),
]
