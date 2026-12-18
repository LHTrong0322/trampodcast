"""Bảng phân cảnh tay cho video dài: Cách Claude vượt mặt ChatGPT để lập IPO 2,3 nghìn tỷ đô.
Khuôn RigTest (Bước 2b). Toàn bộ nhân vật, đạo cụ mới và background dùng Google Flow (17/12) + bộ từ video NVIDIA (12/12+).
"""
from board_kit import *

TOTAL = 5

SHOTS = [
    # --- HOOK + LỜI HỨA ---
    sc(
        "Năm 2022, cả thế giới",
        "set_code_room",
        [M("explain", x=0.84, h=0.46)],
        props=[P("chatgpt_chat_window", 0.34, 0.56, 0.44)],
        mg=[
            logo("OPENAI", 0.16, 0.22, 0.14),
            num(1000000, 0.62, 0.42, at="1 triệu người dùng", suffix=" users", size=110, panel=True, kicker="5 NGÀY ĐẦU"),
        ],
    ),
    sc(
        "Còn Anthropic, công ty vừa tách ra",
        "set_ftx_crisis_night",
        [C("pudgy_v_dario_mint", 0.68, 0.86, anim="up")],
        props=[P("prop_burning_money", 0.26, 0.62, 0.36)],
        mg=[
            logo("FTX", 0.22, 0.22, 0.14),
            num(500, 0.26, 0.38, at="500 triệu đô", prefix="$", suffix="M", size=110, color=RED, panel=True, kicker="FTX SỤP ĐỔ"),
        ],
        **grey("sụp đổ"),
    ),
    bd(
        "Thế nhưng ngày 19 tháng 11 năm 2026",
        [M("cool", x=0.86, h=0.46)],
        props=[P("prop_ipo_handshake", 0.35, 0.22, 0.18)],
        mg=[
            logo("ANTHROPIC", 0.16, 0.22, 0.16),
            logo("NASDAQ", 0.54, 0.22, 0.15),
            stamp("IPO $81B", 0.35, 0.44, at="81 tỷ đô la", color=GREEN, size=92),
            num(2.3, 0.42, 0.68, at="2,3 nghìn tỷ đô la", prefix="$", suffix="T", dec=1, size=130, color=GREEN, panel=True, kicker="ĐỊNH GIÁ PHA LOÃNG"),
        ],
        bg="set_nasdaq_ipo_stage",
    ),
    bd(
        "Hết video này, bạn sẽ biết",
        [M("point_right", x=0.84, h=0.46)],
        mg=[
            logo("CLAUDE", 0.22, 0.26, 0.16),
            arrow([0.30, 0.26], [0.46, 0.26], at="vượt mặt"),
            logo("OPENAI", 0.54, 0.26, 0.14),
            cards(4, "4 BƯỚC NGOẶT LỊCH SỬ", 0.38, 0.62, at="4 bước ngoặt"),
        ],
        bg="set_anthropic_modern_office",
    ),

    # --- INTRO THƯƠNG HIỆU ---
    vid("Chào mừng mọi người", "assets/brand/intro-phu-thuy-B-16x9.mp4"),

    # --- PHẦN 1 ---
    chapter(1, "Cú tách đàn khỏi OpenAI và canh bạc Hiến pháp AI", "Phần 1:", total=TOTAL),
    sc(
        "Để hiểu tại sao Claude thắng",
        "set_openai_lab_2020",
        [C("pudgy_v_dario_mint", 0.68, 0.86, anim="right")],
        mg=[
            chip("2020  |  2021  |  2024  |  2026", 0.30, 0.14, at="Năm 2020", light=True),
            logo("OPENAI", 0.18, 0.32, 0.13),
            chip("GPT-3 x100 GPT-2", 0.24, 0.48, at="100 lần", color=GREEN),
            chip("Dario Amodei - AI Safety Lead", 0.26, 0.66, at="Dario Amodei", color=INK),
        ],
    ),
    sc(
        "Sam Altman chọn tốc độ",
        "set_boardroom",
        [
            C("pudgy_v_sam_altman_sky", 0.32, 0.84, anim="left"),
            C("pudgy_v_dario_mint", 0.70, 0.86, anim="right"),
        ],
        mg=[
            chip("TỐC ĐỘ vs AN TOÀN", 0.50, 0.16, at="Dario chọn ngược lại", light=True),
            chip("Sam Altman - CEO OpenAI", 0.30, 0.88, at="Sam Altman", color=INK),
        ],
    ),
    sc(
        "anh rủ em gái mình là Daniela",
        "set_anthropic_modern_office",
        [
            C("pudgy_v_dario_mint", 0.36, 0.84, anim="left"),
            C("pudgy_v_daniela_lavender", 0.68, 0.84, anim="right"),
        ],
        mg=[
            stamp("2021", 0.18, 0.20, at="2021", color=INK),
            logo("ANTHROPIC", 0.50, 0.20, 0.13, at="Anthropic"),
            chip("Daniela Amodei - VP Safety", 0.52, 0.88, at="Daniela", color=INK),
        ],
    ),
    bd(
        "Thay vì dùng sức người",
        [M("explain", x=0.85, h=0.46)],
        props=[P("prop_constitution_scroll", 0.26, 0.56, 0.42)],
        mg=[
            chip("Constitutional AI", 0.52, 0.26, at="Constitutional AI", color=GREEN),
            chip("Tự kiểm tra theo Hiến pháp", 0.52, 0.42, at="nguyên tắc cốt lõi", light=True),
            stamp("SỰ TIN CẬY", 0.54, 0.64, at="sự tin cậy", color=GREEN, size=82),
        ],
        bg="set_anthropic_modern_office",
    ),

    # --- PHẦN 2 ---
    chapter(2, "Né đòn trực diện và đánh vào trí nhớ ngắn của ChatGPT", "Phần 2:", total=TOTAL),
    sc(
        "Cuối năm 2022, Anthropic dính cú đấm kép",
        "set_ftx_crisis_night",
        [C("pudgy_v_dario_mint", 0.68, 0.86, anim="up")],
        props=[P("prop_burning_money", 0.24, 0.62, 0.34)],
        mg=[
            logo("FTX", 0.20, 0.22, 0.14),
            logo("OPENAI", 0.38, 0.22, 0.14, at="ChatGPT"),
            stamp("KHỦNG HOẢNG", 0.28, 0.40, at="phá sản", color=RED, size=80),
        ],
        **grey("phá sản"),
    ),
    bd(
        "Thế là họ né đối đầu trực diện",
        [M("point", x=0.86, h=0.46)],
        mg=[
            num(100000, 0.36, 0.36, at="100.000 token", suffix=" token", size=120, color=GREEN, panel=True, kicker="BỘ NHỚ CLAUDE"),
            num(75000, 0.36, 0.64, at="75.000 từ", suffix=" từ", size=95, panel=True, kicker="GẤP 3 LẦN CHATGPT"),
        ],
        bg="set_data_center",
    ),
    sc(
        "Lần đầu tiên, người ta có thể ném",
        "set_anthropic_modern_office",
        [M("think", x=0.85, h=0.46)],
        props=[P("prop_claude_terminal", 0.34, 0.58, 0.42)],
        mg=[
            chip("Hợp đồng 80 trang", 0.24, 0.15, at="80 trang", light=True),
            chip("Báo cáo tài chính + Code", 0.28, 0.26, at="kho code khổng lồ", color=GREEN),
        ],
    ),

    # --- PHẦN 3 ---
    chapter(3, "Cái bắt tay với Amazon, Google và ngày Claude 3 lật kèo", "Phần 3:", total=TOTAL),
    bd(
        "Thấy Claude làm được việc thật",
        [M("money", x=0.86, h=0.46)],
        props=[P("prop_chip_google", 0.24, 0.64, 0.32)],
        mg=[
            logo("AMZN", 0.20, 0.22, 0.14),
            num(4, 0.42, 0.26, at="4 tỷ đô la", prefix="$", suffix=" tỷ", size=115, color=GREEN, panel=True, kicker="AMAZON RÓT VỐN"),
            logo("GOOGL", 0.20, 0.52, 0.14, at="Google"),
            chip("Chip AI riêng + Hàng tỷ đô", 0.52, 0.54, at="chip AI riêng", color=GREEN),
        ],
        bg="set_chip_empire_skyline",
    ),
    sc(
        "Nhờ nguồn lực và hạ tầng khổng lồ này",
        "set_data_center",
        [C("pudgy_v_dario_mint", 0.70, 0.86, anim="right")],
        mg=[
            logo("CLAUDE", 0.24, 0.24, 0.16),
            chip("Haiku / Sonnet / Opus", 0.28, 0.44, at="Haiku", color=INK),
            stamp("VƯỢT GPT-4", 0.28, 0.64, at="đánh bại GPT-4", color=GREEN, size=88),
        ],
    ),

    # --- PHẦN 4 ---
    chapter(4, "Bước ngoặt Claude Code, biến AI thành người làm việc thật", "Phần 4:", total=TOTAL),
    sc(
        "Đánh bại GPT-4 về điểm số",
        "set_code_room",
        [C("pudgy_v_boris_coral", 0.70, 0.86, anim="right")],
        props=[P("prop_claude_terminal", 0.28, 0.52, 0.40)],
        mg=[
            chip("Labs @ Anthropic", 0.24, 0.18, at="Labs", color=INK),
            chip("Boris Cherny - Principal Engineer", 0.30, 0.86, at="Boris Cherny", color=INK),
        ],
    ),
    sc(
        "Tháng 2 năm 2025, Claude Code ra đời",
        "set_anthropic_modern_office",
        [C("pudgy_v_coder", 0.68, 0.84, anim="up")],
        props=[P("prop_claude_terminal", 0.28, 0.56, 0.42)],
        mg=[
            chip("CLAUDE CODE", 0.24, 0.20, at="Claude Code", color=GREEN),
            chip("3 kỹ sư 2 tuần -> 1 kỹ sư 2 ngày", 0.34, 0.78, at="1 kỹ sư", light=True),
        ],
    ),
    bd(
        "Chỉ đến tháng 2 năm 2026",
        [M("cool", x=0.86, h=0.46)],
        mg=[
            num(2.5, 0.28, 0.28, at="2,5 tỷ đô la", prefix="$", suffix="B ARR", dec=1, size=105, color=GREEN, panel=True, kicker="CLAUDE CODE (02/2026)"),
            num(39, 0.62, 0.28, at="39%", suffix="%", size=105, panel=True, kicker="DEV DÙNG MỖI NGÀY"),
            num(33.24, 0.45, 0.64, at="33,24 tỷ đô la", prefix="$", suffix="B", dec=2, size=130, color=GREEN, panel=True, kicker="DOANH THU 9T/2026 (Q3: $17B)"),
        ],
        bg="set_wall_street_boardroom",
    ),

    # --- PHẦN 5 ---
    chapter(5, "Lằn ranh đỏ với Lầu Năm Góc và thương vụ IPO 2,3 nghìn tỷ đô", "Phần 5:", total=TOTAL),
    sc(
        "Khi Claude ngày càng mạnh",
        "set_pentagon_briefing",
        [C("pudgy_v_dario_mint", 0.68, 0.86, anim="up")],
        props=[P("prop_pentagon_shield", 0.26, 0.54, 0.38)],
        mg=[
            num(200, 0.26, 0.22, at="200 triệu đô", prefix="$", suffix="M", size=100, panel=True, kicker="HỢP ĐỒNG LẦU NĂM GÓC"),
            stamp("TỪ CHỐI", 0.26, 0.78, at="Dario lắc đầu", color=RED, size=88),
        ],
        **grey("hủy hợp đồng"),
    ),
    sc(
        "Tưởng là mất trắng, ai ngờ",
        "set_ai_campus_night",
        [M("cool", x=0.85, h=0.46)],
        mg=[
            logo("CLAUDE", 0.28, 0.28, 0.16),
            stamp("#1 APP STORE", 0.34, 0.52, at="Top 1 App Store", color=GREEN, size=95),
            chip("Vượt qua ChatGPT", 0.34, 0.72, at="vượt qua cả ChatGPT", color=GREEN),
        ],
    ),
    bd(
        "Đến ngày 19 tháng 11 năm 2026",
        [M("money", x=0.86, h=0.46)],
        mg=[
            logo("NASDAQ", 0.18, 0.20, 0.12),
            chip("NASDAQ: ANT", 0.36, 0.20, at="mã ANT", color=INK),
            num(81, 0.28, 0.44, at="81 tỷ đô la", prefix="$", suffix="B", size=115, color=GREEN, panel=True, kicker="HUY ĐỘNG IPO ($83/CP)"),
            num(2.3, 0.60, 0.44, at="2,3 nghìn tỷ đô la", prefix="$", suffix="T", dec=1, size=115, color=GREEN, panel=True, kicker="ĐỊNH GIÁ (CP ~$129)"),
            chip("Hơn 1.000 doanh nghiệp chi >= $1M/năm", 0.44, 0.74, at="1.000 công ty", light=True),
        ],
        bg="set_nasdaq_ipo_stage",
    ),

    # --- TÓM LẠI + CÂU HỎI BÌNH LUẬN ---
    bd(
        "Tóm lại, Anthropic thắng không phải",
        [M("explain", x=0.86, h=0.46)],
        mg=[
            cards(4, "1. Hiến pháp AI | 2. 100K token | 3. Claude Code | 4. Giữ nguyên tắc", 0.40, 0.44, at="4 nước đi"),
        ],
        bg="set_anthropic_modern_office",
    ),
    sc(
        "Nhưng từ khi gõ chuông lên sàn Nasdaq",
        "set_wall_street_boardroom",
        [C("pudgy_v_dario_mint", 0.68, 0.86, anim="up")],
        mg=[
            logo("NASDAQ", 0.22, 0.24, 0.12),
            chip("Nguyên tắc vs Cổ đông Phố Wall", 0.30, 0.48, at="cổ phiếu mỗi quý", color=RED),
        ],
    ),
    bd(
        "Theo bạn, Anthropic có giữ được",
        [M("point_right", x=0.84, h=0.46)],
        mg=[
            chip("BÌNH LUẬN BÊN DƯỚI NHÉ!", 0.38, 0.46, color=INK, size=34),
        ],
    ),
]
