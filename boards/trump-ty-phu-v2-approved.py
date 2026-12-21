"""Bảng phân cảnh tay cho video dài: Phá sản 4 lần vẫn thành tỷ phú 7 tỷ đô, câu chuyện thật của Donald Trump.
Khuôn RigTest (Bước 2b), vibe bản thử 1. Nhân vật, phông, đạo cụ mới vẽ bằng Google Flow (19/12), tên có chữ trump.
Trump thân vàng bơ ở mọi dáng; Fred Trump thân xám ấm; Ivana thân hồng.
"""
from board_kit import *

TOTAL = 12

SHOTS = [
    # --- HOOK + LỜI HỨA ---
    sc(
        "Tháng 5 năm 2025, ở Ấn Độ",
        "set_trump_india_tower",
        [M("shock", x=0.86, h=0.44)],
        props=[P("prop_trump_sold_out_sign", 0.30, 0.70, 0.30, at="bán sạch")],
        mg=[
            chip("Ấn Độ, 05/2025", 0.20, 0.14, light=True),
            num(298, 0.30, 0.38, at="298 căn hộ", suffix=" căn", size=120, panel=True, kicker="BÁN HẾT TRONG 1 NGÀY"),
        ],
    ),
    bd(
        "thu về 3.250 crore rupee",
        [M("money", x=0.86, h=0.46)],
        props=[P("prop_trump_rupee_bundle", 0.24, 0.62, 0.30)],
        mg=[num(380, 0.50, 0.44, at="380 triệu đô", prefix="$", suffix="M", size=140, color=GREEN, panel=True, kicker="3.250 CRORE RUPEE")],
        bg="set_trump_india_tower",
    ),
    sc(
        "Điều lạ là tòa nhà đó",
        "set_trump_india_tower",
        [C("pudgy_v_trump_tycoon", 0.70, 0.88, anim="right")],
        props=[P("prop_trump_name_sign", 0.30, 0.30, 0.20)],
        mg=[stamp("KHÔNG PHẢI CỦA TRUMP", 0.32, 0.58, at="không phải của Trump", color=RED, size=70)],
    ),
    bd(
        "Hết video này, bạn sẽ biết",
        [M("point_right", x=0.86, h=0.46)],
        mg=[
            stamp("PHÁ SẢN x4", 0.24, 0.30, at="phá sản 4 lần", color=RED, size=80),
            arrow([0.34, 0.30], [0.50, 0.30], at="hàng tỷ đô"),
            num(7, 0.62, 0.30, at="hàng tỷ đô", prefix="$", suffix="B", size=110, color=GREEN, panel=True),
            chip("Bị khoá mạng xã hội, vẫn quay lại Nhà Trắng", 0.42, 0.66, at="bị cấm khỏi mạng xã hội", color=INK),
        ],
        bg="set_trump_white_house",
    ),

    # --- INTRO THƯƠNG HIỆU ---
    vid("Chào mừng mọi người", "assets/brand/intro-phu-thuy-B-16x9.mp4"),
    sc(
        "Ai cũng biết Donald Trump là chính trị gia",
        "set_trump_white_house",
        [C("pudgy_v_trump_president", 0.66, 0.88, anim="up")],
        mg=[
            lower("Donald Trump", "Tổng thống Mỹ"),
            chip("DOANH NHÂN", 0.24, 0.22, at="doanh nhân cực kỳ khôn", color=GOLD),
        ],
    ),
    bd(
        "người kiếm tiền từ chính cái tên",
        [M("idea", x=0.86, h=0.46)],
        props=[P("prop_trump_name_sign", 0.42, 0.42, 0.26)],
        mg=[chip("Cái tên = cỗ máy in tiền", 0.42, 0.72, at="cái tên của mình", color=GREEN)],
    ),
    bd(
        "Và câu chuyện đó bắt đầu",
        [C("pudgy_v_trump_kid", 0.66, 0.84, anim="up")],
        mg=[chip("Không chịu thua bất kỳ ai", 0.32, 0.30, at="không chịu thua", color=GOLD, size=60)],
        bg="set_trump_queens_1950s",
    ),

    # --- ĐOẠN 1 ---
    sc(
        "Donald Trump sinh ngày 14 tháng 6 năm 1946",
        "set_trump_queens_1950s",
        [C("pudgy_v_trump_kid", 0.64, 0.80, anim="up")],
        mg=[
            stamp("1946", 0.20, 0.20, at="năm 1946", size=90),
            pin("Queens", 0.26, 0.46, at="Queens", sub="New York"),
        ],
    ),
    sc(
        "Cha ông là Fred Trump",
        "set_trump_queens_1950s",
        [C("pudgy_v_fred_trump", 0.66, 0.90, anim="right")],
        props=[P("prop_trump_house_blueprint", 0.26, 0.62, 0.30, at="xây nhà")],
        mg=[lower("Fred Trump", "Ông trùm xây nhà ở New York")],
    ),
    sc(
        "Nhưng Donald hồi nhỏ là một đứa trẻ nổi loạn",
        "set_trump_military_academy",
        [C("pudgy_v_trump_kid", 0.62, 0.82, anim="up")],
        mg=[
            num(13, 0.22, 0.24, at="13 tuổi", suffix=" tuổi", size=100, panel=True),
            chip("Trường quân sự nội trú", 0.26, 0.50, at="trường quân sự", color=INK),
        ],
    ),
    bd(
        "Ở đó ông học được kỷ luật",
        [M("think", x=0.86, h=0.46)],
        mg=[
            chip("NGƯỜI THẮNG", 0.28, 0.34, at="người thắng", color=GREEN, size=64),
            chip("KẺ THUA", 0.56, 0.34, at="kẻ thua", color=RED, size=64),
            stamp("ĐÓI CHIẾN THẮNG", 0.42, 0.64, at="đói chiến thắng", color=GOLD, size=72),
        ],
        bg="set_trump_military_academy",
    ),
    sc(
        "Và chẳng bao lâu, cơn đói đó",
        "set_trump_commodore_old",
        [C("pudgy_v_trump_young", 0.68, 0.86, anim="right")],
        mg=[chip("Con mồi đầu tiên", 0.26, 0.20, at="con mồi đầu tiên", color=GOLD),
            pin("Manhattan", 0.30, 0.46, at="giữa Manhattan", sub="khách sạn cũ nát")],
    ),

    # --- ĐOẠN 2 ---
    sc(
        "Học xong, Trump vào làm cho công ty của cha",
        "set_trump_queens_1950s",
        [C("pudgy_v_fred_trump", 0.34, 0.86, anim="left"), C("pudgy_v_trump_young", 0.70, 0.86, anim="right")],
        mg=[chip("Bắt đầu từ dự án nhỏ", 0.50, 0.14, at="dự án nhỏ", light=True)],
    ),
    sc(
        "Năm 1976, lúc 30 tuổi",
        "set_trump_commodore_old",
        [C("pudgy_v_trump_young", 0.68, 0.86, anim="up")],
        mg=[
            stamp("1976", 0.20, 0.18, size=90),
            chip("Commodore: cũ nát, đang lỗ", 0.28, 0.42, at="cũ nát", color=RED),
        ],
        **grey("đang lỗ"),
    ),
    bd(
        "Trump bắt tay với tập đoàn Hyatt",
        [C("pudgy_v_trump_young", 0.80, 0.80, anim="right")],
        props=[P("prop_trump_handshake_deal", 0.34, 0.30, 0.22)],
        mg=[
            chip("HYATT", 0.20, 0.22, at="Hyatt", color=INK, light=True),
            chip("Mua giá rẻ", 0.24, 0.52, at="mua lại với giá rẻ", color=GREEN),
            chip("Thành phố giảm thuế", 0.44, 0.62, at="giảm thuế", color=GREEN),
            chip("Đập đi làm lại", 0.24, 0.72, at="đập đi làm lại", color=INK),
        ],
    ),
    sc(
        "Năm 1980, khách sạn mở cửa trở lại",
        "set_trump_grand_hyatt",
        [C("pudgy_v_trump_tycoon", 0.70, 0.88, anim="up")],
        mg=[
            stamp("1980", 0.20, 0.18, size=90),
            chip("GRAND HYATT", 0.28, 0.40, at="Grand Hyatt", color=GOLD),
        ],
    ),
    bd(
        "Năm 1996, Trump bán phần của mình",
        [M("money", x=0.86, h=0.46)],
        props=[P("prop_trump_money_briefcase", 0.24, 0.62, 0.28)],
        mg=[num(140, 0.50, 0.42, at="140 triệu đô", prefix="$", suffix="M", size=140, color=GREEN, panel=True, kicker="BÁN PHẦN GRAND HYATT 1996")],
        bg="set_trump_grand_hyatt",
    ),
    bd(
        "Thắng ván đầu, Trump bắt đầu mơ lớn hơn",
        [M("think", x=0.86, h=0.46)],
        mg=[chip("Mơ lớn hơn", 0.30, 0.30, at="mơ lớn hơn", color=GOLD, size=64),
            chip("Cả khu phố nhà giàu đứng lên chặn", 0.36, 0.56, at="chặn ông lại", color=RED)],
        bg="set_trump_hudson_riverfront",
    ),

    # --- ĐOẠN 3 ---
    sc(
        "Có tiền và tự tin",
        "set_trump_hudson_riverfront",
        [C("pudgy_v_trump_young", 0.70, 0.86, anim="right")],
        props=[P("prop_trump_megaproject_model", 0.28, 0.60, 0.30)],
        mg=[chip("Dự án lớn nhất đời", 0.26, 0.16, at="dự án lớn nhất đời", color=GOLD)],
    ),
    sc(
        "Nhưng dự án bị chặn",
        "set_trump_hudson_riverfront",
        [C("pudgy_v_trump_stressed", 0.70, 0.86, anim="left")],
        props=[P("prop_trump_protest_signs", 0.28, 0.70, 0.36, at="Hàng xóm")],
        mg=[stamp("BỊ CHẶN", 0.30, 0.24, color=RED, size=100)],
        **grey("bị chặn"),
    ),

    # --- ĐOẠN 4 ---
    sc(
        "Ông xây giấc mơ thời thơ ấu của mình",
        "set_trump_fifth_avenue",
        [C("pudgy_v_trump_tycoon", 0.74, 0.86, anim="right")],
        mg=[
            tl([1979, 1983], at="Khởi công năm 1979"),
            num(58, 0.24, 0.44, at="58 tầng", suffix=" tầng", size=120, panel=True, kicker="TRUMP TOWER"),
        ],
    ),
    sc(
        "sảnh có thác nước cao 18 mét",
        "set_trump_tower_atrium",
        [M("shock", x=0.86, h=0.42)],
        mg=[num(18, 0.26, 0.30, at="18 mét", suffix=" m", size=110, panel=True, kicker="THÁC NƯỚC TRONG SẢNH")],
    ),
    sc(
        "Những người giàu và nổi tiếng nhất kéo về ở",
        "set_trump_tower_atrium",
        [C("pudgy_v_trump_celebrities", 0.62, 0.86, anim="up")],
        mg=[
            chip("Johnny Carson", 0.20, 0.20, at="Johnny Carson", color=INK),
            chip("Sophia Loren", 0.20, 0.34, at="Sophia Loren", color=INK),
            chip("Steven Spielberg", 0.20, 0.48, at="Steven Spielberg", color=INK),
        ],
    ),
    bd(
        "Căn hộ bán chạy không phải vì gạch đá",
        [M("explain", x=0.86, h=0.46)],
        mg=[
            chip("Không phải vì gạch đá", 0.30, 0.24, at="không phải vì gạch đá", color=RED),
            chip("Mà vì được sống cạnh người nổi tiếng", 0.42, 0.42, at="sống cạnh người nổi tiếng", color=GREEN),
            stamp("THƯƠNG HIỆU CÁ NHÂN", 0.42, 0.68, at="Trump nhìn ra điều đó", color=GOLD, size=76),
        ],
    ),
    sc(
        "Từ đây Trump có một luật riêng",
        "set_trump_party_yacht",
        [C("pudgy_v_trump_tycoon", 0.68, 0.88, anim="right")],
        props=[P("prop_trump_newspaper_front", 0.26, 0.64, 0.30, at="trên báo")],
        mg=[chip("Làm ăn + marketing chính mình", 0.28, 0.16, at="marketing chính bản thân", color=GOLD)],
    ),
    bd(
        "Ông trở thành \"vua bất động sản\"",
        [C("pudgy_v_trump_king", 0.70, 0.86, anim="up")],
        mg=[stamp("SOLD OUT", 0.28, 0.40, at="hết sạch", color=GREEN, size=90)],
        bg="set_trump_fifth_avenue",
    ),
    bd(
        "Nhưng với Trump, nhà cửa vẫn chưa đủ kịch tính",
        [M("cool", x=0.86, h=0.42)],
        props=[P("prop_trump_casino_chips", 0.30, 0.56, 0.26, at="sòng bạc")],
        mg=[chip("Sân chơi ồn ào hơn", 0.30, 0.20, at="ồn ào hơn", color=GOLD)],
        bg="set_trump_atlantic_city",
    ),

    # --- ĐOẠN 5 ---
    sc(
        "Năm 1985, Trump bước vào ngành casino",
        "set_trump_atlantic_city",
        [C("pudgy_v_trump_tycoon", 0.72, 0.88, anim="right")],
        props=[P("prop_trump_casino_chips", 0.24, 0.72, 0.24)],
        mg=[
            stamp("1985", 0.18, 0.16, size=80),
            cards(3, "3 CASINO", 0.30, 0.42, at="Trump Castle"),
        ],
    ),
    sc(
        "Trump Taj Mahal, khai trương năm 1990",
        "set_trump_atlantic_city",
        [M("cool", x=0.86, h=0.42)],
        mg=[
            num(1, 0.30, 0.30, at="1 tỷ đô", prefix="$", suffix="B", size=130, panel=True, kicker="TAJ MAHAL 1990"),
            chip("Kỳ quan thứ tám của thế giới", 0.32, 0.62, at="kỳ quan thứ tám", color=GOLD),
        ],
    ),
    bd(
        "Cuối thập niên 80 là những năm đẹp nhất",
        [C("pudgy_v_trump_celebrate", 0.66, 0.86, anim="up")],
        mg=[chip("Từ nhà phát triển BĐS thành người nổi tiếng", 0.30, 0.20, at="người nổi tiếng thật sự", color=GOLD)],
        bg="set_trump_atlantic_city",
    ),
    bd(
        "Ông đang đứng trên đỉnh",
        [M("warn", x=0.86, h=0.46)],
        mg=[stamp("ĐỈNH CAO", 0.38, 0.22, at="đứng trên đỉnh", color=GOLD, size=80),
            arrow([0.38, 0.34], [0.38, 0.78], at="cú rơi luôn rất dài")],
        bg="set_trump_atlantic_city",
    ),

    # --- ĐOẠN 6 ---
    sc(
        "Rồi năm 1990, suy thoái ập tới",
        "set_trump_empty_casino",
        [C("pudgy_v_trump_stressed", 0.68, 0.86, anim="left")],
        props=[P("prop_trump_debt_bills", 0.26, 0.70, 0.30, at="tiền vay")],
        mg=[chip("Casino ế khách", 0.26, 0.18, at="ế khách", color=RED)],
        **grey("suy thoái"),
    ),
    bd(
        "Taj Mahal phá sản năm 1991",
        [M("chart_down", x=0.86, h=0.46)],
        mg=[
            stamp("1991", 0.16, 0.30, at="năm 1991", color=RED, size=70),
            stamp("1992", 0.34, 0.30, at="năm 1992", color=RED, size=70),
            stamp("2004", 0.52, 0.30, at="năm 2004", color=RED, size=70),
            stamp("2009", 0.70, 0.30, at="2009", color=RED, size=70),
            num(4, 0.42, 0.64, at="Tổng cộng 4 lần", suffix=" lần", size=120, color=RED, panel=True, kicker="PHÁ SẢN"),
        ],
    ),
    sc(
        "Nhưng điều bất ngờ là",
        "set_boardroom",
        [C("pudgy_v_trump_tycoon", 0.68, 0.88, anim="right")],
        mg=[
            chip("Chủ tịch: nhận lương, thưởng", 0.26, 0.20, at="tự ngồi ghế chủ tịch", color=INK),
            chip("Thu phí dùng tên Trump", 0.26, 0.36, at="thu phí", color=GOLD),
            chip("McDonald's", 0.24, 0.58, at="McDonald's", color=RED, light=True),
        ],
    ),
    bd(
        "Từ năm 1995 tới 2004",
        [M("money", x=0.86, h=0.46)],
        mg=[
            num(39, 0.28, 0.40, at="39 triệu đô", prefix="$", suffix="M", size=120, color=GREEN, panel=True, kicker="TRUMP NHẬN"),
            num(8.72, 0.60, 0.40, at="8,72 đô", frm=100, prefix="$", dec=2, size=120, color=RED, panel=True, kicker="100 ĐÔ CỔ PHIẾU CÒN"),
        ],
    ),
    bd(
        "Casino gục là một chuyện",
        [C("pudgy_v_trump_stressed", 0.72, 0.86, anim="left")],
        props=[P("prop_trump_debt_bills", 0.22, 0.66, 0.26, at="túi riêng"), P("prop_trump_divorce_papers", 0.46, 0.66, 0.22, at="gia đình ông")],
        mg=[chip("Đòn nặng nhất", 0.30, 0.20, at="Đòn nặng nhất", color=RED)],
        bg="set_bank_loan_counter",
    ),

    # --- ĐOẠN 7 ---
    sc(
        "Bất động sản cũng lỗ",
        "set_bank_loan_counter",
        [C("pudgy_v_trump_stressed", 0.66, 0.86, anim="left")],
        props=[P("prop_trump_debt_bills", 0.26, 0.70, 0.30)],
        **grey("khó trả"),
    ),
    sc(
        "Cùng lúc đó, cuộc hôn nhân với Ivana đổ vỡ",
        "set_trump_divorce_office",
        [C("pudgy_v_ivana", 0.66, 0.86, anim="right")],
        props=[P("prop_trump_divorce_papers", 0.28, 0.66, 0.28)],
        mg=[
            lower("Ivana Trump", "Vợ cũ"),
            num(14, 0.26, 0.24, at="14 triệu đô", prefix="$", suffix="M", size=100, panel=True),
            chip("+ 350 nghìn đô mỗi năm", 0.28, 0.44, at="350 nghìn đô", color=INK),
        ],
    ),
    bd(
        "Trump từng nói",
        [C("pudgy_v_trump_tycoon", 0.72, 0.86, anim="right")],
        mg=[chip("\"Tôi nhìn mọi thứ như một thương vụ.\"", 0.34, 0.40, at="Tôi nhìn mọi thứ", color=INK, size=54)],
    ),
    bd(
        "Đây là quãng tối nhất đời ông",
        [M("sad", x=0.86, h=0.46)],
        props=[P("prop_trump_debt_bills", 0.18, 0.70, 0.26)],
        mg=[
            num(4, 0.34, 0.28, at="4 tỷ đô", prefix="$", suffix="B", size=120, color=RED, panel=True, kicker="NỢ HƠN 70 NGÂN HÀNG"),
            num(800, 0.64, 0.28, at="800 triệu đô", prefix="$", suffix="M", size=100, color=RED, panel=True, kicker="BẢO LÃNH CÁ NHÂN"),
            num(450, 0.48, 0.66, at="450 nghìn đô", prefix="$", suffix="K/tháng", size=90, panel=True, kicker="NGÂN HÀNG CẤP CHI TIÊU"),
        ],
        bg="set_bank_loan_counter",
        **grey("quãng tối nhất"),
    ),
    bd(
        "Bị dồn tới chân tường",
        [C("pudgy_v_trump_stressed", 0.70, 0.86, anim="left")],
        mg=[chip("Dồn tới chân tường", 0.30, 0.24, at="chân tường", color=RED),
            stamp("THỬ MỌI THỨ", 0.34, 0.54, at="thử mọi thứ", color=GOLD, size=80)],
    ),

    # --- ĐOẠN 8 ---
    bd(
        "Ông thử mở doanh nghiệp mới để gỡ lại",
        [M("facepalm", x=0.88, h=0.42)],
        props=[
            P("prop_trump_shuttle_plane", 0.16, 0.36, 0.20, at="Trump Shuttle", label="Trump Shuttle"),
            P("prop_trump_board_game", 0.36, 0.36, 0.20, at="Trump: The Game", label="Trump: The Game"),
            P("prop_trump_magazine", 0.56, 0.36, 0.20, at="Trump Magazine", label="Trump Magazine"),
            P("prop_trump_steaks", 0.26, 0.72, 0.20, at="Trump Steaks", label="Trump Steaks"),
            P("prop_trump_university_diploma", 0.48, 0.72, 0.20, at="Trump University", label="Trump University"),
        ],
        mg=[stamp("THẤT BẠI", 0.38, 0.54, at="Tất cả đều thất bại", color=RED, size=90)],
    ),
    bd(
        "Vậy cuối cùng cái gì đã cứu Trump",
        [M("think", x=0.80, h=0.56)],
        mg=[chip("Cái gì đã cứu Trump?", 0.36, 0.40, color=GOLD, size=64)],
    ),

    # --- ĐOẠN 9 ---
    sc(
        "Câu trả lời nằm ngay trong thứ ông có từ đầu",
        "set_trump_fifth_avenue",
        [C("pudgy_v_trump_tycoon", 0.70, 0.88, anim="up")],
        props=[P("prop_trump_name_sign", 0.28, 0.32, 0.20, at="cái tên")],
        mg=[chip("Thương hiệu cá nhân", 0.28, 0.58, at="thương hiệu cá nhân", color=GOLD)],
    ),
    bd(
        "Thế là ông đổi mô hình",
        [M("explain", x=0.88, h=0.44)],
        props=[P("prop_trump_tower_model", 0.20, 0.56, 0.30), P("prop_trump_name_sign", 0.60, 0.40, 0.18)],
        mg=[
            chip("Tự xây, tự sở hữu", 0.20, 0.20, at="tự bỏ tiền xây", color=RED),
            arrow([0.32, 0.40], [0.48, 0.40], at="sang cho người khác thuê tên"),
            chip("LICENSING: cho thuê tên", 0.60, 0.66, at="licensing", color=GREEN),
        ],
    ),
    sc(
        "Quay lại câu chuyện đầu video",
        "set_trump_india_tower",
        [C("pudgy_v_indian_developer", 0.68, 0.86, anim="right")],
        mg=[
            chip("Gurgaon: M3M", 0.22, 0.18, at="M3M", color=INK),
            chip("Mumbai: Lodha", 0.22, 0.32, at="Lodha", color=INK),
            chip("298 căn: Smartworld", 0.22, 0.46, at="Smartworld", color=GOLD),
        ],
    ),
    bd(
        "Các công ty Ấn Độ bỏ tiền xây",
        [M("money", x=0.86, h=0.46)],
        props=[P("prop_trump_name_sign", 0.24, 0.30, 0.18), P("prop_trump_rupee_bundle", 0.56, 0.32, 0.20)],
        mg=[
            arrow([0.52, 0.32], [0.36, 0.32], at="trả phí"),
            stamp("SOLD OUT", 0.40, 0.66, at="bán sạch", color=GREEN, size=80),
        ],
        bg="set_trump_india_tower",
    ),
    sc(
        "Song song, Trump dồn sức vào hình ảnh",
        "set_trump_party_yacht",
        [C("pudgy_v_trump_celebrate", 0.66, 0.86, anim="up")],
        props=[P("prop_trump_tv_camera", 0.24, 0.66, 0.30, at="TV")],
        mg=[chip("Tỷ phú ăn chơi", 0.26, 0.18, at="tỷ phú ăn chơi", color=GOLD)],
    ),
    bd(
        "Nhưng muốn cái tên đắt hơn nữa",
        [M("think", x=0.86, h=0.46)],
        props=[P("prop_trump_tv_camera", 0.28, 0.58, 0.30, at="một sân khấu")],
        mg=[chip("Sân khấu trước hàng triệu người", 0.36, 0.18, at="hàng triệu người", color=GOLD)],
        bg="set_trump_apprentice_studio",
    ),

    # --- ĐOẠN 10 ---
    sc(
        "Sân khấu đó tới vào năm 2004",
        "set_trump_apprentice_studio",
        [C("pudgy_v_trump_fired", 0.66, 0.86, anim="right")],
        mg=[
            stamp("2004", 0.18, 0.16, at="năm 2004", size=80),
            chip("The Apprentice", 0.26, 0.36, at="The Apprentice", color=GOLD),
        ],
    ),
    sc(
        "Thứ nhất là sự chú ý",
        "set_trump_apprentice_studio",
        [C("pudgy_v_trump_fired", 0.66, 0.86)],
        props=[P("prop_trump_tv_camera", 0.24, 0.66, 0.28)],
        mg=[chip("Hàng triệu người xem mỗi tuần", 0.28, 0.20, at="hàng triệu người xem", color=INK)],
    ),
    bd(
        "Thứ hai là tiền",
        [M("money", x=0.86, h=0.46)],
        mg=[
            chip("The New York Times", 0.24, 0.22, at="New York Times", color=INK, light=True),
            num(427, 0.46, 0.46, at="427 triệu đô", prefix="$", suffix="M", size=140, color=GREEN, panel=True, kicker="THE APPRENTICE + CHO THUÊ TÊN"),
        ],
    ),
    sc(
        "The Apprentice hồi sinh sự nghiệp của ông",
        "set_trump_fifth_avenue",
        [C("pudgy_v_trump_tycoon", 0.70, 0.88, anim="up")],
        mg=[
            chip("Bán tên", 0.22, 0.24, at="mua tên Trump", color=GOLD),
            arrow([0.30, 0.24], [0.42, 0.40], at="quay lại đầu tư"),
            chip("Đầu tư bất động sản", 0.30, 0.48, at="bất động sản", color=GREEN),
        ],
    ),
    bd(
        "Tiền có rồi, danh có rồi",
        [M("think", x=0.86, h=0.46)],
        mg=[chip("Tiền: có", 0.26, 0.24, at="Tiền có rồi", color=GREEN), chip("Danh: có", 0.26, 0.38, at="danh có rồi", color=GREEN),
            chip("Còn thiếu 1 thứ?", 0.40, 0.62, at="Còn đúng một thứ", color=GOLD, size=64)],
    ),

    # --- ĐOẠN 11 ---
    sc(
        "Thứ đó là quyền lực",
        "set_trump_rally_stage",
        [C("pudgy_v_trump_president", 0.66, 0.88, anim="up")],
        mg=[
            chip("QUYỀN LỰC", 0.26, 0.12, at="quyền lực", color=RED),
            stamp("2016", 0.20, 0.26, at="năm 2016", color=GREEN, size=90),
            chip("Tổng thống giàu nhất lịch sử Mỹ", 0.30, 0.44, at="giàu nhất", color=GOLD),
        ],
    ),
    sc(
        "Nhiều phát ngôn của ông gây tranh cãi",
        "set_trump_rally_stage",
        [C("pudgy_v_trump_president", 0.66, 0.88)],
        props=[P("prop_trump_tv_camera", 0.24, 0.66, 0.28, at="cắt sóng")],
        mg=[stamp("CẮT SÓNG", 0.26, 0.28, at="cắt sóng", color=RED, size=80)],
    ),
    bd(
        "Rồi năm 2021, gần như mọi mạng xã hội lớn",
        [C("pudgy_v_trump_stressed", 0.74, 0.86, anim="left")],
        props=[P("prop_trump_banned_phone", 0.30, 0.48, 0.40)],
        mg=[stamp("2021", 0.16, 0.18, size=80)],
        **grey("khóa tài khoản"),
    ),
    sc(
        "Người khác có thể bỏ cuộc",
        "set_trump_media_office",
        [C("pudgy_v_trump_tycoon", 0.70, 0.88, anim="right")],
        props=[P("prop_trump_truth_phone", 0.28, 0.56, 0.36, at="Truth Social")],
        mg=[chip("Truth Social", 0.26, 0.16, at="Truth Social", color=GOLD)],
    ),
    bd(
        "Công ty mẹ Trump Media lên sàn chứng khoán",
        [M("chart_up", x=0.86, h=0.46)],
        mg=[
            logo("NASDAQ", 0.22, 0.22, 0.12),
            num(7.8, 0.46, 0.46, at="7,8 tỷ đô", prefix="$", suffix="B", dec=1, size=130, color=GREEN, panel=True, kicker="TRUMP MEDIA CUỐI 2024"),
        ],
        bg="set_nasdaq_ipo_stage",
    ),
    sc(
        "Và năm 2024, Trump thắng cử lần thứ hai",
        "set_trump_white_house",
        [C("pudgy_v_trump_president", 0.66, 0.88, anim="up")],
        mg=[stamp("2024", 0.20, 0.20, color=GREEN, size=90), chip("Quay lại Nhà Trắng", 0.28, 0.44, at="quay lại Nhà Trắng", color=GOLD)],
    ),
    bd(
        "Nhưng câu chuyện cho thuê tên vẫn chưa dừng ở đó",
        [M("idea", x=0.86, h=0.46)],
        props=[P("prop_trump_name_sign", 0.36, 0.36, 0.24)],
        mg=[chip("Phiên bản táo bạo nhất", 0.36, 0.66, at="táo bạo nhất", color=GOLD, size=60)],
    ),

    # --- MEMECOIN: CÁI TÊN IN TIỀN TỪ KHÔNG KHÍ ---
    bd(
        "Trước đây, muốn kiếm tiền từ chữ Trump",
        [C("pudgy_v_trump_tycoon", 0.74, 0.86, anim="right")],
        props=[P("prop_trump_tower_model", 0.24, 0.56, 0.30), P("prop_trump_name_sign", 0.46, 0.34, 0.18)],
        mg=[chip("Phải xây một tòa nhà", 0.30, 0.14, at="xây một tòa nhà", color=INK)],
        bg="set_trump_fifth_avenue",
    ),
    sc(
        "Ngày 17 tháng 1 năm 2025",
        "set_trump_white_house",
        [C("pudgy_v_trump_president", 0.70, 0.88, anim="up")],
        mg=[stamp("17/01/2025", 0.24, 0.18, size=80),
            chip("3 ngày trước nhậm chức", 0.26, 0.34, at="lễ nhậm chức", color=INK),
            chip("Memecoin TRUMP", 0.26, 0.50, at="memecoin TRUMP", color=GOLD, size=64)],
    ),
    bd(
        "Không gạch, không bê tông",
        [M("shock", x=0.86, h=0.42)],
        props=[P("prop_trump_name_sign", 0.40, 0.58, 0.22, at="chỉ có cái tên")],
        mg=[chip("Không gạch", 0.18, 0.18, color=RED), chip("Không bê tông", 0.40, 0.18, at="không bê tông", color=RED),
            chip("Không sản phẩm", 0.62, 0.18, at="không sản phẩm", color=RED),
            stamp("CHỈ CÓ CÁI TÊN", 0.40, 0.36, at="chỉ có cái tên", color=GOLD, size=72)],
    ),
    bd(
        "Các công ty liên quan tới Trump giữ",
        [M("chart_up", x=0.86, h=0.46)],
        mg=[num(80, 0.28, 0.40, at="80%", suffix="%", size=120, color=GOLD, panel=True, kicker="TỔNG CUNG PHÍA TRUMP GIỮ"),
            num(14.5, 0.60, 0.40, at="14,5 tỷ đô", prefix="$", suffix="B", dec=1, size=120, color=GREEN, panel=True, kicker="VỐN HÓA SAU 2 NGÀY")],
    ),
    bd(
        "Chưa tới 2 tuần, phí giao dịch",
        [M("money", x=0.86, h=0.46)],
        props=[P("prop_trump_money_briefcase", 0.22, 0.62, 0.28)],
        mg=[num(100, 0.52, 0.40, at="100 triệu đô", prefix="$", suffix="M", size=130, color=GREEN, panel=True, kicker="PHÍ GIAO DỊCH, CHƯA TỚI 2 TUẦN")],
    ),
    bd(
        "Còn phía retail thì ngược lại",
        [M("sad", x=0.86, h=0.46)],
        props=[P("prop_trump_coin", 0.20, 0.50, 0.26)],
        mg=[chip("Chainalysis", 0.46, 0.14, at="Chainalysis", color=INK, light=True),
            num(800, 0.46, 0.40, at="800 nghìn ví", suffix="K+", size=110, color=RED, panel=True, kicker="VÍ RETAIL LỖ"),
            num(2, 0.68, 0.40, at="2 tỷ đô", prefix="-$", suffix="B", size=110, color=RED, panel=True, kicker="RETAIL LỖ")],
    ),
    bd(
        "Đó là in tiền từ không khí",
        [C("pudgy_v_trump_tycoon", 0.74, 0.86, anim="up")],
        props=[P("prop_trump_name_sign", 0.32, 0.56, 0.22, at="cỗ máy in")],
        mg=[stamp("IN TIỀN TỪ KHÔNG KHÍ", 0.34, 0.26, color=GOLD, size=72)],
    ),

    # --- HÔM NAY TRUMP GIÀU CỠ NÀO ---
    bd(
        "Vậy sau ngần ấy lần lên voi xuống chó",
        [M("think", x=0.86, h=0.46)],
        mg=[chip("Hôm nay Trump giàu cỡ nào?", 0.40, 0.40, at="giàu cỡ nào", color=GOLD, size=64)],
    ),

    # --- ĐOẠN 12 ---
    bd(
        "Theo Forbes tháng 9 năm 2026",
        [C("pudgy_v_trump_king", 0.76, 0.86, anim="up")],
        mg=[
            chip("FORBES", 0.20, 0.20, at="Forbes", color=INK, light=True),
            num(7, 0.40, 0.46, at="7 tỷ đô", prefix="$", suffix="B", size=150, color=GREEN, panel=True, kicker="TÀI SẢN 09/2026"),
            chip("Hạng 245 nước Mỹ", 0.40, 0.74, at="thứ 245", color=INK),
        ],
    ),
    bd(
        "Tiền đến từ đâu",
        [M("calculator", x=0.88, h=0.42)],
        props=[P("prop_trump_golf_flag", 0.12, 0.70, 0.18, at="sân golf"), P("prop_trump_mar_a_lago", 0.32, 0.72, 0.18, at="Mar-a-Lago")],
        mg=[
            chip("Tiền mặt, tài sản dễ bán: $1,9B", 0.36, 0.14, at="1,9 tỷ đô", color=GREEN),
            chip("Cổ phần Trump Media: $1B", 0.36, 0.24, at="cổ phần Trump Media", color=INK),
            chip("Sân golf ở Mỹ: $705M", 0.36, 0.34, at="sân golf", color=INK),
            chip("Mar-a-Lago: $620M", 0.36, 0.44, at="Mar-a-Lago", color=INK),
            chip("Cho thuê tên, quản lý: $655M", 0.58, 0.56, at="cho thuê tên", color=GOLD),
        ],
    ),
    bd(
        "Cái tên, sau mấy chục năm",
        [C("pudgy_v_trump_tycoon", 0.72, 0.86, anim="right")],
        props=[P("prop_trump_name_sign", 0.30, 0.40, 0.26)],
        mg=[chip("Vẫn đang tự kiếm tiền", 0.30, 0.70, at="tự kiếm tiền", color=GREEN)],
    ),

    # --- KẾT ---
    bd(
        "Có một câu rất hợp với câu chuyện này",
        [M("explain", x=0.86, h=0.46)],
        mg=[chip("Thua một trận, thắng cả cuộc chiến", 0.40, 0.40, at="thắng cả cuộc chiến", color=GOLD, size=60)],
    ),
    sc(
        "Trump lên rồi xuống",
        "set_trump_fifth_avenue",
        [C("pudgy_v_trump_tycoon", 0.68, 0.88, anim="up")],
        mg=[chip("Chưa bao giờ bỏ cuộc", 0.26, 0.20, at="chưa bao giờ bỏ cuộc", color=GREEN)],
    ),
    bd(
        "Dù bạn nghĩ gì về ông trên chính trường",
        [M("point", x=0.86, h=0.46)],
        props=[P("prop_trump_tower_model", 0.18, 0.58, 0.24), P("prop_trump_name_sign", 0.52, 0.44, 0.18, at="cái tên thì cứ thế")],
        mg=[chip("Tòa nhà có thể sập", 0.20, 0.14, at="tòa nhà có thể sập", color=RED),
            chip("Casino có thể phá sản", 0.30, 0.28, at="casino có thể phá sản", color=RED),
            stamp("CÁI TÊN CỨ THẾ ĐẺ RA TIỀN", 0.42, 0.74, at="đẻ ra tiền", color=GOLD, size=64)],
    ),
    bd(
        "Còn bạn, nếu được chọn",
        [M("think", x=0.86, h=0.46)],
        props=[P("prop_trump_tower_model", 0.22, 0.52, 0.28), P("prop_trump_name_sign", 0.56, 0.44, 0.20)],
        mg=[chip("Tòa nhà hay cái tên?", 0.40, 0.18, color=GOLD, size=64), chip("Bình luận cho mình biết nhé", 0.40, 0.80, at="Bình luận", color=INK)],
    ),
]
