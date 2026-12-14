"""Bảng phân cảnh TAY cho bản dựng full video NVDA theo cách của bản thử 1 (Trọng 15/12: "dựng lại full video NVDA bằng
code/quy trình của bản thử 1"). 58,3 giây đầu lấy nguyên từ hybrid-test/rig-nvda60.json (đã duyệt). Phần còn lại viết ở đây.

Luật bố cục rút ra từ bản thử 1 (Trọng khen "hình ảnh + bối cảnh đẹp hơn hẳn"):
1. Đọc cả đoạn rồi chọn cảnh, đúng nhân vật từng câu (Jensen trẻ: jensen_boy hoặc student_penguin_backpack; Jensen lớn: tóc bạc, áo da).
2. Nhân vật to, cao từ 0,6 khung trở lên, được cắt mép.
3. Mỗi cảnh tối đa 1 nhãn nhỏ, ghim vào chỗ hoặc sát mép; không chồng nhãn to giữa khung.
4. Con số đặt trên bảng giấy sạch (kind board), không đè lên cảnh nhiều chi tiết.
5. Mỗi nhịp thêm 1 thứ mới; giữ 1 bối cảnh vài câu, máy quay đẩy vào.

Mỗi cảnh neo vào CÂU NÓI bằng cụm chữ (from, at), không ghi giây: build_full_spec.py khớp cụm chữ với giọng thật (Whisper)
để ra giây chính xác.
"""
from __future__ import annotations

K = "assets/kit/props/"
S = "assets/kit/sets_wide/"
GREEN, RED, INK = "#2E9D5B", "#D64545", "#1C1A2E"
TALK = {"explain", "point", "point_right", "think", "shrug", "sad", "neutral", "money", "facepalm", "cool", "chart_down"}


def C(name, x=0.62, h=0.86, y=1.03, at=None, **kw):
    """Nhân vật trong kho (có mặt): đầu nghiêng, mắt chớp."""
    return {"src": K + name + ".png", "x": x, "y": y, "h": h, "rig": True, "anim": kw.pop("anim", "up"), "at": at, **kw}


def M(pose, x=0.87, h=0.56, at=None, **kw):
    """Linh vật dẫn chuyện, mở mỏ theo giọng."""
    d = {"src": f"assets/mascot/{pose}.png", "x": x, "y": 1.04, "h": h, "anim": kw.pop("anim", "right" if x > 0.5 else "left"),
         "z": 5, "tilt": 0, "at": at, **kw}
    if pose in TALK:
        d["talk"] = f"assets/mascot/talk/{pose}_mouth.png"
    return d


def P(name, x=0.45, y=0.55, h=0.4, at=None, **kw):
    return {"src": K + name + ".png", "x": x, "y": y, "h": h, "at": at, **kw}


def chip(text, x=0.26, y=0.16, at=None, **kw):
    return {"type": "chip", "text": text, "x": x, "y": y, "at": at, **kw}


def num(to, x=0.42, y=0.5, at=None, **kw):
    return {"type": "counter", "from": kw.pop("frm", 0), "to": to, "x": x, "y": y, "at": at, "dur": kw.pop("dur", 1.2), **kw}


def stamp(text, x=0.16, y=0.2, at=None, **kw):
    return {"type": "stamp", "text": text, "x": x, "y": y, "at": at, "size": kw.pop("size", 110), "color": kw.pop("color", INK), **kw}


def pin(title, x, y, at=None, sub=None, **kw):
    d = {"type": "pin", "title": title, "x": x, "y": y, "at": at, **kw}
    if sub:
        d["sub"] = sub
    return d


def logo(tk, x=0.2, y=0.2, h=0.14, at=None, **kw):
    return {"type": "logo", "src": f"assets/logos/{tk}.png", "x": x, "y": y, "h": h, "at": at, **kw}


def arrow(a, b, at=None, **kw):
    return {"type": "arrow", "a": a, "b": b, "at": at, "dur": kw.pop("dur", 0.8), **kw}


def cards(n, label, x=0.42, y=0.5, at=None, **kw):
    return {"type": "cards", "n": n, "label": label, "x": x, "y": y, "at": at, **kw}


def lower(name, role, at=None):
    return {"type": "lower", "name": name, "role": role, "at": at}


def tl(years, at=None, **kw):
    return {"type": "timeline", "x0": 0.08, "x1": 0.72, "y": 0.12, "years": years, "at": at, "dur": 1.6, **kw}


def chapter(part, title, frm):
    return {"from": frm, "kind": "board", "chapter": True,
            "mg": [{"type": "chapter", "kicker": f"PHẦN {part}/5", "title": title, "part": part, "total": 5, "d": 0.15}]}


def sc(frm, set_, chars=(), props=(), mg=(), push=None, **kw):
    return {"from": frm, "kind": "scene", "set": S + set_ + ".jpg", "chars": list(chars), "props": list(props), "mg": list(mg),
            "push": push, **kw}


def bd(frm, chars=(), props=(), mg=(), bg=None, push=None, **kw):
    d = {"from": frm, "kind": "board", "chars": list(chars), "props": list(props), "mg": list(mg), "push": push, **kw}
    if bg:
        d["bg"] = S + bg + ".jpg"
    return d


def grey(at):
    """Màu nhạt dần sang xám khi tin xấu (như "Không hề" ở bản thử 1)."""
    return {"grey_at": at}


SHOTS = [
    # ===== PHẦN 1 (tiếp sau 58,3 giây đầu) =====
    sc("Ông vượt qua", "set_oregon_campus", [C("student_penguin_backpack", 0.62, 0.86)],
       mg=[pin("Oregon State", 0.22, 0.34, at="Đại học Oregon State", sub="học kỹ sư điện")]),
    sc("rồi làm cho hãng chip LSI Logic", "set_lsi_logic_office", [C("pudgy_v_jensen_formal", 0.66, 0.86)],
       props=[P("prop_lsi_logo_sign", 0.24, 0.3, 0.26, at="LSI Logic")], mg=[logo("AMD", 0.24, 0.62, 0.12, at="sau đó là AMD")]),
    sc("Trên đường đi, ông quen", "set_sun_microsystems_office",
       [C("chris_malachowsky", 0.3, 0.82, at="Chris Malachowsky"), C("curtis_priem", 0.72, 0.82, at="Curtis Priem", flip=True)],
       mg=[logo("SUN", 0.5, 0.13, 0.1, at="Sun Microsystems"), chip("Chris Malachowsky", 0.3, 0.3, at="Chris Malachowsky", size=38),
           chip("Curtis Priem", 0.72, 0.3, at="Curtis Priem", size=38)]),
    sc("Cả 3 cùng bị ám ảnh", "set_first_graphics_workshop", [C("founders_graphics_prototype", 0.55, 0.88)],
       mg=[chip("Hình ảnh máy tính: quá nhàm chán", 0.5, 0.12, at="quá nhàm chán")], push={"x": 0.55, "y": 0.6, "z": 0.1}),
    bd("Game, đồ hoạ 3D, video sắp bùng nổ", [M("think", at="bộ xử lý thường")],
       props=[P("game_controller", 0.16, 0.5, 0.3, label="game"), P("prop_chips_triangles_board", 0.4, 0.5, 0.32, at="đồ hoạ 3D", label="đồ hoạ 3D"),
              P("video_player", 0.64, 0.5, 0.3, at="video", label="video")],
       mg=[stamp("KHÔNG THEO KỊP", 0.42, 0.82, at="không theo kịp", color=RED, size=80)]),
    bd("Họ cần một con chip chỉ chuyên vẽ hình", [M("idea")],
       props=[P("prop_chip_napkin_sketch", 0.42, 0.55, 0.58)], mg=[chip("Một con chip chỉ chuyên vẽ hình", 0.42, 0.12, d=0.6, color=GREEN)]),
    sc("Thế là ở cái quán Denny's", "set_dennys_window_booth", [C("pudgy_v_three_founders", 0.55, 0.86)],
       mg=[pin("Denny's", 0.82, 0.32, at="San Jose", sub="San Jose")], push={"x": 0.55, "y": 0.6, "z": 0.1}),
    bd("Với một hãng chip, 40 nghìn đô", [M("money")],
       props=[P("founders_seed_cash", 0.22, 0.62, 0.34), P("prop_rocket_lunchbox", 0.6, 0.6, 0.38, at="tiền ăn trưa", label="tiền ăn trưa làm tên lửa")],
       mg=[num(40000, 0.22, 0.24, at="40 nghìn đô", prefix="$", size=110, panel=True)]),
    bd("Còn tên công ty thì sao?", [M("think")],
       props=[P("prop_name_whiteboard_question", 0.42, 0.5, 0.5)],
       mg=[chip("NV = next version", 0.42, 0.86, at="viết tắt của next version", color=GREEN, size=54)]),
    sc("Họ tìm một từ chứa 2 chữ đó", "set_latin_dictionary_desk", props=[P("latin_dictionary_nv", 0.5, 0.62, 0.55)],
       mg=[chip("invidia: tiếng Latin, nghĩa là ghen tị", 0.5, 0.14, at="tiếng Latin")], push={"x": 0.5, "y": 0.6, "z": 0.12}),
    sc("Mục tiêu từ ngày đầu", "set_marble_envy_hall", [C("pudgy_v_invidia_statue", 0.6, 0.9)],
       mg=[chip("Khiến cả ngành phải ghen tị", 0.26, 0.2, at="khiến cả ngành")]),
    sc("Nhưng chỉ 2 năm sau", "set_startup_cash_crisis", [C("pudgy_v_jensen_anxious", 0.6, 0.88)],
       mg=[chip("Chỉ 2 năm sau", 0.24, 0.18, d=0.4)], **grey("suýt mất tất cả")),

    # ===== PHẦN 2 =====
    chapter(2, "Nước đi số 1, giết thật nhanh con chip tồi", "Nước đi số 1"),
    sc("Năm 1995, Nvidia ra con chip đầu tiên", "graphics_card_archive_bench",
       props=[P("prop_nv1_card", 0.55, 0.6, 0.5)], mg=[stamp("1995", 0.16, 0.18, d=0.2), chip("NV1", 0.55, 0.88, at="NV1", color=GREEN, size=60)]),
    bd("Cả ngành vẽ đồ hoạ bằng hình tam giác", [M("point")],
       props=[P("prop_chips_triangles_board", 0.24, 0.52, 0.4, label="cả ngành: tam giác")],
       mg=[chip("Nvidia: mặt cong", 0.6, 0.5, at="mặt cong", size=56)]),
    bd("Nó thông minh hơn thật", [M("facepalm", at="không tương thích")],
       props=[P("prop_plug_mismatch", 0.42, 0.55, 0.5, at="không tương thích")],
       mg=[chip("Thông minh hơn thật", 0.42, 0.14, d=0.2, color=GREEN)]),
    bd("Rồi Microsoft tung chuẩn đồ hoạ DirectX", [M("explain")],
       props=[P("prop_chips_triangles_board", 0.6, 0.55, 0.42, at="tam giác")],
       mg=[logo("MSFT", 0.22, 0.4, 0.16, d=0.2), chip("DirectX: nền tam giác", 0.22, 0.66, at="DirectX")]),
    sc("NV1 thành một con chip giỏi", "set_game_store_shelves", props=[P("prop_nv1_unsold_pile", 0.55, 0.66, 0.6)],
       mg=[chip("Doanh số lao dốc", 0.24, 0.16, at="Doanh số lao dốc", color=RED)]),
    bd("Tệ hơn, Nvidia đang làm chip cho máy chơi game", [M("facepalm", at="hướng đó cũng sai")],
       props=[P("logo_sega", 0.42, 0.45, 0.2, at="Sega")], mg=[chip("Chip cho máy game đời mới của Sega", 0.42, 0.7, at="máy chơi game đời mới")]),
    sc("Jensen bay sang gặp Sega", "set_sega_hq_meeting",
       [C("pudgy_v_jensen_formal", 0.28, 0.84), C("pudgy_v_sega_exec", 0.74, 0.84, flip=True)],
       mg=[chip("“Thứ chúng tôi hứa sẽ không chạy được”", 0.5, 0.12, at="thứ chúng tôi hứa", size=44)]),
    bd("Ở một thế giới bình thường", [C("pudgy_v_judge", 0.68, 0.78)],
       mg=[chip("Gặp nhau ở toà?", 0.3, 0.45, at="gặp nhau ở toà", size=64)]),
    sc("Đằng này, họ tin Jensen", "set_sega_hq_meeting", [C("pudgy_v_sega_exec", 0.68, 0.9)],
       mg=[num(5, 0.26, 0.4, at="5 triệu đô", prefix="$", suffix=" triệu", size=130, panel=True, label="Sega vẫn rót vào Nvidia")],
       push={"x": 0.6, "y": 0.5, "z": 0.1}),
    bd("Theo lời Jensen, lúc đó công ty", [C("pudgy_v_jensen_anxious", 0.76, 0.8)],
       props=[P("prop_hourglass_30days", 0.18, 0.6, 0.46, at="30 ngày")],
       mg=[num(30, 0.44, 0.4, at="30 ngày", suffix=" ngày", size=150, color=RED, label="là phá sản"),
           num(35, 0.44, 0.78, at="35 người", suffix=" người", size=90, color=INK, label="còn lại")]),
    bd("Họ làm gì tiếp?", [M("think")],
       props=[P("bad_idea_paper_pile", 0.42, 0.62, 0.44, at="Bỏ mặt cong")],
       mg=[chip("Thừa nhận mình sai", 0.42, 0.16, at="Thừa nhận mình sai", color=GREEN, size=56)]),
    sc("Năm 1997, RIVA 128 ra đời", "set_game_store_shelves", props=[P("prop_riva128_box", 0.58, 0.62, 0.56)],
       mg=[stamp("1997", 0.16, 0.18, d=0.2), chip("tam giác, DirectX, nhanh", 0.58, 0.9, at="tam giác", color=GREEN)]),
    bd("Hơn 1 triệu chiếc bay khỏi kệ", [M("cool")],
       props=[P("riva_128_card", 0.2, 0.66, 0.3)],
       mg=[num(1000000, 0.46, 0.45, d=0.3, prefix="hơn ", size=140, label="chiếc, chỉ trong vài tháng")]),
    sc("Jensen từng nói công ty sống sót", "set_ceo_office", [C("pudgy_v_jensen_jacket", 0.64, 0.9)],
       mg=[chip("Giết thật nhanh ý tưởng tồi", 0.26, 0.2, at="giết thật nhanh", color=RED)]),
    sc("Năm 1999, Nvidia lên sàn", "ipo_brokerage_counter_1999", props=[P("ipo_opening_bell", 0.24, 0.6, 0.46)],
       mg=[num(12, 0.66, 0.42, at="12 đô", prefix="$", size=170, panel=True, label="một cổ phiếu khi lên sàn")]),
    sc("Cuối năm đó là GeForce 256", "graphics_card_archive_bench", props=[P("geforce256_box", 0.56, 0.6, 0.56)],
       mg=[chip("“GPU đầu tiên thế giới”", 0.56, 0.12, at="GPU đầu tiên", color=GREEN, size=52)]),
    bd("Về kỹ thuật, nó có phải", [M("shrug")],
       props=[P("geforce256_box", 0.38, 0.55, 0.42)], mg=[stamp("KHÔNG HẲN", 0.4, 0.3, at="Không hẳn", color=RED, size=100)]),
    bd("Nhưng Nvidia nghĩ ra cái tên", [M("point_right")],
       props=[P("geforce256_box", 0.24, 0.58, 0.4, label="in lên vỏ hộp")],
       mg=[chip("Nvidia đặt tên cho cả một ngành: GPU", 0.58, 0.5, at="gần như đặt tên", size=48)]),
    sc("Đối thủ lớn nhất thời đó là 3dfx", "set_gamer_den_neon",
       props=[P("logo_3dfx", 0.26, 0.32, 0.22), P("prop_voodoo_card", 0.62, 0.6, 0.5, at="Voodoo", label="Voodoo")],
       mg=[chip("game thủ nào cũng thèm", 0.62, 0.14, at="game thủ nào cũng thèm", light=True)]),
    bd("Nvidia ra chip mới đều đặn", [M("point")],
       mg=[cards(3, "6 tháng một chip mới", 0.42, 0.48, d=0.3)]),
    bd("3dfx theo không kịp", [M("cool")],
       props=[P("logo_3dfx", 0.3, 0.42, 0.22)],
       mg=[stamp("2000: GỤC", 0.32, 0.66, at="năm 2000", color=RED, size=90),
           chip("Nvidia mua lại phần lớn tài sản", 0.6, 0.3, at="mua lại", color=GREEN)]),
    bd("Đối thủ còn lại là ATI", [M("explain")],
       mg=[chip("ATI", 0.22, 0.46, d=0.2, size=80), arrow([0.3, 0.5], [0.52, 0.5], at="về tay AMD"),
           logo("AMD", 0.62, 0.48, 0.16, at="về tay AMD"), stamp("2006", 0.42, 0.22, at="năm 2006", size=80)]),
    bd("Từ đó, thế giới GPU", [],
       mg=[logo("NVDA", 0.28, 0.48, 0.2, d=0.2), chip("VS", 0.5, 0.48, at="cuộc đấu 2 người", size=80, color=RED),
           logo("AMD", 0.72, 0.48, 0.17, at="Nvidia và AMD")]),
    sc("Cũng năm 2000, Nvidia thắng hợp đồng", "set_gamer_den_neon",
       [C("pudgy_v_gamer", 0.74, 0.84, at="game thủ khắp nơi")], props=[P("prop_xbox_console", 0.32, 0.66, 0.36, label="Xbox đầu tiên")]),
    bd("Bài học đầu tiên", [M("explain")],
       mg=[chip("Cứng đầu với tầm nhìn: tốt", 0.42, 0.38, d=0.6, color=GREEN, size=54),
           chip("Cứng đầu với sản phẩm thất bại: sĩ diện", 0.42, 0.62, at="cứng đầu với một sản phẩm", color=RED, size=54)]),

    # ===== PHẦN 3 =====
    chapter(3, "Nước đi số 2, cược 10 năm vào thứ Phố Wall ghét", "Nước đi số 2"),
    sc("Tới giữa những năm 2000", "set_nvidia_glass_campus_day", [C("pudgy_v_nv_ceo_gpu", 0.64, 0.86)],
       mg=[chip("Hãng chip game thành công", 0.26, 0.2, at="hãng chip game")]),
    sc("Doanh thu tốt, sản phẩm tốt", "set_green_exchange_gallery", [C("crowd_cheer", 0.5, 0.66, y=1.02)]),
    sc("Nhưng Jensen nhìn thấy một thứ khác", "set_design_lab", [C("pudgy_v_jensen_jacket", 0.28, 0.88)],
       props=[P("prop_gpu_cores_grid", 0.7, 0.55, 0.46, at="hàng nghìn lõi nhỏ", label="hàng nghìn lõi nhỏ")]),
    bd("Thứ đó không chỉ hợp để vẽ game", [M("explain", at="khoa học")],
       props=[P("game_controller", 0.12, 0.45, 0.22, label="game"), P("prop_lab_bench", 0.3, 0.45, 0.24, at="khoa học", label="khoa học"),
              P("prop_medical_scan", 0.48, 0.45, 0.24, at="y học", label="y học"), P("laptop_chart", 0.3, 0.78, 0.22, at="tài chính", label="tài chính"),
              P("prop_storm", 0.48, 0.78, 0.22, at="dự báo thời tiết", label="thời tiết")]),
    sc("Vấn đề là muốn dùng GPU", "set_programmer_office_night", [C("coding_penguin", 0.3, 0.7)],
       props=[P("prop_math_disguised_as_drawing", 0.7, 0.55, 0.48, at="nguỵ trang")],
       mg=[chip("Khổ sở vô cùng", 0.3, 0.16, at="Khổ sở vô cùng", color=RED)]),
    sc("Năm 2007, Nvidia ra CUDA", "set_code_room", [C("pudgy_v_coder", 0.3, 0.8)],
       props=[P("label_cuda", 0.68, 0.42, 0.34, at="CUDA")], mg=[stamp("2007", 0.16, 0.16, d=0.2, size=90)]),
    bd("Con chip chơi game bỗng thành", [],
       props=[P("rtx_card_glowing", 0.24, 0.55, 0.36, label="chip chơi game"),
              P("server_rack_data_center", 0.74, 0.55, 0.52, at="siêu máy tính", label="siêu máy tính")],
       mg=[arrow([0.38, 0.55], [0.6, 0.55], at="bỗng thành", dur=0.7)]),
    sc("Phố Wall thì ghét", "set_wall_street", [C("wall_street_critic", 0.62, 0.9)],
       mg=[chip("Chi phí đội lên, margin mỏng đi", 0.26, 0.2, at="chi phí đội lên", color=RED)]),
    sc("Rồi khủng hoảng 2008 ập tới", "set_exchange_crash_hall", props=[P("crashing_candlestick_screen", 0.5, 0.6, 0.5)],
       mg=[stamp("2008", 0.16, 0.18, d=0.2, color=RED), chip("Cổ phiếu mất phần lớn giá trị", 0.5, 0.9, at="cổ phiếu mất", color=RED)],
       **grey("mất phần lớn giá trị")),
    sc("Giới phân tích bảo Jensen", "set_red_trading_terminal", props=[P("burning_research_budget", 0.5, 0.62, 0.52)],
       mg=[chip("“Phí tiền vào dự án sở thích”", 0.5, 0.12, at="phí tiền", size=48)]),
    sc("Ông vẫn đổ tiền vào CUDA", "set_ceo_office", [C("pudgy_v_jensen_formal", 0.66, 0.88)],
       props=[P("label_cuda", 0.26, 0.36, 0.24, d=0.4)], mg=[chip("Suốt nhiều năm", 0.26, 0.6, at="suốt nhiều năm")]),
    sc("Vì sao? Vì ông đang đào một con hào", "set_castle_moat", props=[P("label_cuda", 0.5, 0.3, 0.2, at="con hào")],
       mg=[chip("Con hào", 0.5, 0.9, at="con hào", color=GREEN, size=60)], push={"x": 0.5, "y": 0.5, "z": 0.12}),
    bd("Mọi lập trình viên học CUDA", [],
       props=[P("coding_penguin", 0.18, 0.5, 0.34, label="lập trình viên"), P("prop_university_hall", 0.5, 0.5, 0.34, at="trường đại học", label="trường đại học"),
              P("research_team", 0.82, 0.5, 0.34, at="phòng thí nghiệm", label="phòng thí nghiệm")],
       mg=[chip("gắn chặt vào Nvidia", 0.5, 0.86, at="gắn chặt", color=GREEN, size=56)]),
    sc("Đối thủ làm chip nhanh hơn", "set_fortress_moat_dusk", [C("pudgy_rivals_green_eyes", 0.3, 0.8)],
       mg=[chip("Muốn đổi: viết lại mọi thứ", 0.7, 0.2, at="viết lại mọi thứ", color=RED)]),
    bd("Nvidia không chỉ bán chip", [M("point")],
       props=[P("nvidia_castle", 0.42, 0.55, 0.6)], mg=[chip("Cả một hệ sinh thái", 0.42, 0.12, at="hệ sinh thái", color=GREEN)]),
    bd("Rồi năm 2012, phần thưởng tới", [M("idea")],
       props=[P("trophy", 0.42, 0.58, 0.46, at="phần thưởng")], mg=[stamp("2012", 0.42, 0.2, d=0.2)]),
    bd("Có một cuộc thi hằng năm tên ImageNet", [M("explain")],
       props=[P("prop_imagenet_board", 0.42, 0.55, 0.6)], mg=[chip("ImageNet", 0.42, 0.12, at="ImageNet", color=GREEN, size=56)]),
    bd("Nhiều năm liền, tiến bộ rất chậm", [M("sad")],
       props=[P("flat_return_chart", 0.42, 0.55, 0.5)], mg=[chip("Tiến bộ rất chậm", 0.42, 0.14, d=0.3)]),
    sc("Rồi một nhóm ở Đại học Toronto", "set_toronto_university_lab", [C("pudgy_v_toronto_trio", 0.58, 0.86)],
       mg=[pin("Toronto", 0.2, 0.32, at="Đại học Toronto"), chip("AlexNet", 0.2, 0.62, at="tên AlexNet", color=GREEN, size=56)]),
    sc("Họ huấn luyện nó trên đúng 2 card", "set_bedroom_gpu_desk", props=[P("prop_two_gaming_cards", 0.5, 0.62, 0.42)],
       mg=[chip("2 card chơi game", 0.5, 0.14, at="2 card chơi game"), stamp("CỠ PHÒNG NGỦ", 0.5, 0.36, at="cỡ phòng ngủ", size=70)],
       push={"x": 0.5, "y": 0.6, "z": 0.12}),
    bd("AlexNet thắng áp đảo", [C("pudgy_v_toronto_trio", 0.7, 0.72)],
       props=[P("trophy", 0.28, 0.55, 0.44)], mg=[chip("Bỏ xa đội về nhì", 0.28, 0.14, at="bỏ xa", color=GREEN)]),
    sc("Cả giới AI nhận ra", "set_ai_inference_hall", props=[P("prop_gpu_cores_grid", 0.5, 0.58, 0.46)],
       mg=[chip("Tính toán song song: thứ GPU giỏi nhất", 0.5, 0.12, at="song song", size=46)]),
    sc("Game thủ đã vô tình", "set_gamer_den_neon", [C("pudgy_v_gamer", 0.6, 0.9)],
       mg=[chip("Game thủ nuôi lớn phần cứng cho AI", 0.3, 0.16, at="nuôi lớn", size=44)]),
    sc("Jensen nhận ra ngay", "set_nvidia_hq", [C("pudgy_v_nv_ceo_gpu", 0.62, 0.88)],
       mg=[chip("Xoay trục mạnh sang AI", 0.26, 0.2, at="xoay trục", color=GREEN)]),
    sc("Năm 2016, ông tự tay", "set_openai_startup_office", [C("pudgy_v_jensen_jacket", 0.3, 0.86)],
       props=[P("prop_dgx1", 0.62, 0.7, 0.26, at="DGX-1", label="DGX-1")],
       mg=[stamp("2016", 0.16, 0.16, d=0.2, size=90), logo("OPENAI", 0.78, 0.26, 0.13, at="tên OpenAI")]),
    bd("Nhớ chi tiết này nhé", [M("point", x=0.5, h=0.7)]),
    bd("Bài học thứ 2", [M("explain")],
       props=[P("prop_burning_money", 0.2, 0.55, 0.34, label="bị chê đốt tiền"),
              P("prop_castle_moat_graphic", 0.64, 0.55, 0.42, at="con hào của 10 năm sau", label="con hào 10 năm sau")],
       mg=[arrow([0.32, 0.55], [0.5, 0.55], at="con hào của 10 năm sau")]),

    # ===== PHẦN 4 =====
    chapter(4, "Nước đi số 3, sống đủ lâu để may mắn tìm tới", "Nước đi số 3"),
    sc("Nhưng con hào không giúp", "set_stormy_ocean", props=[P("nvidia_castle", 0.5, 0.7, 0.44)],
       mg=[chip("Những cú ngã", 0.5, 0.14, at="những cú ngã", color=RED)]),
    sc("Năm 2017 và 2018, dân đào coin", "set_gpu_mining_farm", [C("ethereum_gpu_miner", 0.6, 0.86)],
       mg=[stamp("2017, 2018", 0.22, 0.16, d=0.2, size=80), chip("Vét sạch card đồ hoạ", 0.24, 0.4, at="vét sạch")]),
    sc("Game thủ không mua nổi card", "set_empty_gpu_aisle", [C("pudgy_v_gamer", 0.6, 0.86)],
       mg=[chip("Giá loạn hết cả lên", 0.26, 0.2, at="giá loạn", color=RED)]),
    bd("Nvidia bán bộn tiền", [M("money")], props=[P("dollar_stack", 0.42, 0.55, 0.5)]),
    bd("Rồi crypto sập", [M("chart_down")],
       props=[P("prop_dusty_gpu_stack", 0.22, 0.58, 0.5, at="kho card tồn", label="card tồn kho")],
       mg=[num(50, 0.56, 0.45, at="mất hơn một nửa", prefix="-", suffix="%", size=170, color=RED, label="cổ phiếu, hơn một nửa")],
       **grey("crypto sập")),
    sc("Cũng năm 2018, Nvidia ra card RTX", "set_gamer_den_neon", props=[P("rtx_card_glowing", 0.55, 0.6, 0.5)],
       mg=[chip("Ray tracing: ánh sáng như thật", 0.55, 0.12, at="ray tracing", size=48)]),
    bd("Người ta chê đắt", [M("shrug")],
       mg=[chip("Chê đắt", 0.32, 0.4, d=0.2, color=RED, size=60), chip("cũng bảo là tương lai", 0.5, 0.62, at="tương lai", color=GREEN, size=60)]),
    sc("Năm 2020, Nvidia muốn mua Arm", "set_deal_signing_room", [C("pudgy_v_jensen_formal", 0.28, 0.86)],
       props=[P("logo_arm", 0.7, 0.3, 0.16, at="mua Arm")],
       mg=[num(40, 0.7, 0.6, at="40 tỷ đô", prefix="$", suffix=" tỷ", size=130, panel=True, label="giá thương vụ")]),
    sc("Các nhà quản lý khắp thế giới", "set_deal_signing_room", [C("pudgy_v_regulator_stamp", 0.62, 0.9)],
       mg=[stamp("ĐỔ BỂ", 0.24, 0.36, at="đổ bể", color=RED), stamp("2022", 0.24, 0.62, at="năm 2022", size=70)]),
    bd("Cùng năm đó, cổ phiếu Nvidia lại sập", [M("chart_down")],
       props=[P("prop_broken_chart", 0.24, 0.58, 0.4)],
       mg=[num(50, 0.58, 0.45, at="hơn một nửa", prefix="-", suffix="%", size=170, color=RED, label="lần nữa")], **grey("lại sập")),
    sc("Tới đây, Nvidia vẫn chủ yếu", "set_game_store_shelves", [C("pudgy_v_gamer", 0.64, 0.84)],
       mg=[chip("Vẫn là “hãng game”", 0.26, 0.2, at="hãng game")]),
    sc("Rồi tháng 11 năm 2022, OpenAI", "set_openai_startup_office", props=[P("chatgpt_chat_window", 0.56, 0.58, 0.56, at="ChatGPT")],
       mg=[stamp("11/2022", 0.18, 0.16, d=0.2, size=80), logo("OPENAI", 0.2, 0.46, 0.13, at="OpenAI")], push={"x": 0.56, "y": 0.55, "z": 0.12}),
    bd("Chỉ vài ngày", [], props=[P("penguin_crowd_phones", 0.72, 0.6, 0.6, d=0.2)],
       mg=[num(100, 0.32, 0.45, at="100 triệu", suffix=" triệu", size=170, label="người dùng sau 2 tháng")]),
    sc("Mà chatbot AI chạy trên GPU", "set_ai_inference_hall", props=[P("prop_h100_cluster", 0.5, 0.64, 0.5)],
       mg=[chip("Mỗi câu hỏi đều chạy trên GPU", 0.5, 0.12, at="mỗi lần", size=48)]),
    sc("Chip trung tâm dữ liệu H100", "set_data_center", props=[P("prop_h100_gpu", 0.5, 0.6, 0.5)],
       mg=[chip("H100: món hàng săn lùng nhất hành tinh", 0.5, 0.12, at="săn lùng", size=46)], push={"x": 0.5, "y": 0.6, "z": 0.12}),
    sc("Các ông lớn công nghệ xếp hàng", "set_chip_shop_front", props=[P("prop_h100_sold_out_counter", 0.6, 0.66, 0.56)],
       mg=[chip("Xếp hàng chờ mua", 0.24, 0.2, at="xếp hàng")]),
    sc("Startup đem chip đi thế chấp", "set_bank_loan_counter", props=[P("chip_pledge_loan", 0.5, 0.66, 0.5)],
       mg=[chip("Chip làm tài sản thế chấp", 0.5, 0.12, at="thế chấp")]),
    bd("Cả các quốc gia cũng muốn có", [M("point")], props=[P("globe_with_flags", 0.42, 0.55, 0.56)]),
    sc("Giống như cả hành tinh", "set_chip_shop_front", props=[P("penguin_queue_line", 0.5, 0.86, 0.3)],
       mg=[chip("Cả hành tinh, một cửa hàng", 0.5, 0.12, at="đúng một cửa hàng")]),
    bd("Tháng 5 năm 2023", [M("cool")], props=[P("ipo_opening_bell", 0.2, 0.6, 0.36)],
       mg=[num(24, 0.52, 0.42, at="khoảng 24%", prefix="+", suffix="%", size=180, label="trong 1 ngày")]),
    bd("và cuối tháng chạm 1 nghìn tỷ đô", [M("point")],
       props=[P("prop_elevator_trillion", 0.18, 0.58, 0.6)],
       mg=[num(1, 0.5, 0.3, d=0.1, prefix="$", suffix=" nghìn tỷ", size=110, dur=0.6, label="5/2023"),
           num(2, 0.5, 0.52, at="Đầu 2024", prefix="$", suffix=" nghìn tỷ", size=110, dur=0.6, label="đầu 2024"),
           num(3, 0.5, 0.74, at="Giữa 2024", prefix="$", suffix=" nghìn tỷ", size=110, dur=0.6, label="giữa 2024")]),
    bd("có lúc còn lớn hơn cả Microsoft và Apple", [],
       mg=[logo("NVDA", 0.5, 0.25, 0.18, d=0.1), logo("MSFT", 0.3, 0.62, 0.13, at="Microsoft"),
           logo("AAPL", 0.7, 0.62, 0.13, at="Apple"), chip("lớn hơn", 0.5, 0.45, d=0.4, color=GREEN)]),
    sc("Tháng 10 năm 2025", "set_trillion_plaza", props=[P("prop_giant_5t_monument", 0.68, 0.66, 0.66)],
       mg=[num(5, 0.28, 0.42, at="5 nghìn tỷ", prefix="$", suffix=" nghìn tỷ", size=120, panel=True, label="công ty đầu tiên, 10/2025")]),
    bd("Và tháng 10 năm nay", [M("cool")],
       mg=[num(5.8, 0.42, 0.45, frm=5, at="5,8 nghìn tỷ", dec=1, prefix="$", suffix=" nghìn tỷ", size=160, label="tháng 10 năm nay")]),
    sc("Nhớ lại nhé, 40 nghìn đô", "set_dennys_founders_corner", [C("founders_diner_meeting", 0.5, 0.86)],
       mg=[num(40000, 0.82, 0.24, at="40 nghìn đô", prefix="$", size=100, panel=True, label="trên cái bàn ở Denny's")]),
    sc("Còn Jensen, vẫn chiếc áo khoác da", "set_rock_concert_crowd", [C("jensen_leather_mobbed", 0.5, 0.92)],
       mg=[chip("Như ngôi sao nhạc rock", 0.5, 0.1, at="ngôi sao nhạc rock")]),
    bd("Ngày nay mảng trung tâm dữ liệu", [M("explain")],
       props=[P("pie_chart_ai_share", 0.42, 0.55, 0.56)], mg=[chip("Phần lớn revenue: trung tâm dữ liệu (AI)", 0.42, 0.12, at="phần lớn revenue", size=46)]),
    sc("Game thủ dựng nên công ty", "set_chip_empire_skyline", [C("pudgy_v_jensen_king", 0.6, 0.9)],
       mg=[chip("AI biến nó thành người khổng lồ", 0.26, 0.2, at="người khổng lồ")]),
    sc("Bài học thứ 3", "set_ocean_surf_wave", [C("pudgy_v_surfer", 0.56, 0.86)],
       mg=[chip("Đứng sẵn đúng chỗ khi cơn sóng tới", 0.5, 0.12, at="đứng sẵn", color=GREEN, size=46)]),

    # ===== PHẦN 5 =====
    chapter(5, "Cú sập 2026 và 3 rủi ro thật", "Cú sập 2026"),
    sc("Vậy cú sập lần này là gì?", "set_exchange_crash_hall", [C("pudgy_v_jensen_sad", 0.62, 0.88)], **grey("lần này là gì")),
    sc("Ngày 11 tháng 11", "set_executive_office", [C("pudgy_v_jensen_box", 0.68, 0.86)],
       props=[P("prop_resignation_letter", 0.26, 0.6, 0.4, at="từ chức")], mg=[stamp("11/11", 0.2, 0.18, d=0.2, size=90)]),
    sc("12 ngày sau", "set_nvidia_hq", [C("jensen_enter_boardroom", 0.6, 0.88)],
       mg=[chip("12 ngày sau: mời quay lại", 0.26, 0.2, d=0.3, color=GREEN)]),
    bd("Nhưng vốn hoá đã trượt", [M("chart_down")],
       props=[P("market_cap_collapse", 0.2, 0.6, 0.48)],
       mg=[num(3.1, 0.55, 0.45, frm=5.8, at="khoảng 3,1 nghìn tỷ", dec=1, prefix="$", suffix=" nghìn tỷ", size=150, color=RED, dur=1.6,
               label="phiên 11 tháng 12")]),
    bd("Nhìn lại lịch sử", [M("explain")],
       mg=[tl([1999, 2008, 2018, 2022, 2026], d=0.2), chip("Sập hơn một nửa: không phải chuyện lạ", 0.42, 0.5, at="không phải chuyện lạ", size=50)]),
    sc("Cái cần hỏi là con hào", "set_castle_moat", props=[P("label_cuda", 0.5, 0.3, 0.2)],
       mg=[cards(3, "3 rủi ro đáng để ý", 0.5, 0.62, at="3 rủi ro")]),
    sc("Thứ nhất, Nvidia không tự sản xuất chip", "set_island_factory", [C("pudgy_v_tsmc_technician", 0.66, 0.86, at="TSMC")],
       mg=[chip("1. Không tự sản xuất chip", 0.26, 0.16, d=0.2), logo("TSM", 0.24, 0.44, 0.13, at="TSMC")]),
    sc("Công ty từng đắt nhất hành tinh", "set_factory_island", props=[P("taiwan_map", 0.74, 0.5, 0.5)],
       mg=[chip("Vài nhà máy trên một hòn đảo", 0.3, 0.16, at="vài nhà máy")]),
    sc("Thứ hai, luật xuất khẩu", "set_china_border", props=[P("chip_crate_at_customs_barrier", 0.55, 0.66, 0.52)],
       mg=[chip("2. Giới hạn bán sang Trung Quốc", 0.5, 0.12, d=0.2)]),
    bd("Thứ ba, đối thủ như AMD", [M("think")],
       mg=[chip("3. Ai cũng tự làm chip AI", 0.42, 0.14, d=0.2),
           logo("AMD", 0.2, 0.5, 0.12, at="AMD"), logo("GOOGL", 0.42, 0.5, 0.13, at="Google"), logo("AMZN", 0.64, 0.5, 0.12, at="Amazon")]),
    sc("Ở chiều ngược lại", "set_summit_stage", [C("pudgy_v_nv_ceo_stage", 0.66, 0.9)],
       mg=[num(1, 0.26, 0.42, at="1 nghìn tỷ đô", prefix="$", suffix=" nghìn tỷ", size=110, panel=True, label="doanh số kỳ vọng 2026, 2027")]),
    sc("Con hào CUDA vẫn ở đó", "set_fortress_moat_dusk", props=[P("label_cuda", 0.5, 0.36, 0.24)],
       mg=[chip("Vẫn ở đó", 0.5, 0.12, d=0.3, color=GREEN)]),
    bd("Vậy người đang cầm cổ phiếu", [M("think", x=0.5, h=0.66)],
       mg=[chip("Nên theo dõi gì?", 0.5, 0.16, at="theo dõi gì", size=60)]),
    sc("Một, mảng trung tâm dữ liệu", "set_data_center", props=[P("pie_chart_ai_share", 0.7, 0.6, 0.44)],
       mg=[chip("1. Trung tâm dữ liệu còn tăng?", 0.28, 0.2, d=0.2, size=48)]),
    sc("Hai, lập trình viên có bắt đầu rời CUDA", "set_code_room", [C("pudgy_v_coder", 0.62, 0.84)],
       mg=[chip("2. Lập trình viên rời CUDA?", 0.28, 0.2, d=0.2, size=48)]),
    sc("Ba, bộ máy lãnh đạo", "set_boardroom", [C("pudgy_v_leader_group", 0.56, 0.84)],
       mg=[chip("3. Lãnh đạo ổn định lại?", 0.28, 0.16, d=0.2, size=48)]),
    bd("Đây không phải chuyện đoán giá ngày mai", [M("explain")],
       props=[P("crossed_out_dice", 0.42, 0.52, 0.46)], mg=[chip("Câu hỏi để tự trả lời", 0.42, 0.86, at="tự trả lời", color=GREEN)]),
    sc("Ở mỗi lần sập trước", "set_castle_moat", props=[P("nvidia_castle", 0.5, 0.62, 0.5)],
       mg=[chip("Con hào còn đó không?", 0.5, 0.12, at="con hào còn đó", size=56)]),

    # ===== TÓM LẠI =====
    sc("Đó là 33 năm của Nvidia trong 10 phút", "set_time_tunnel", [M("explain", x=0.84, h=0.6)],
       mg=[tl([1993, 1999, 2007, 2012, 2022, 2026], d=0.3)]),
    bd("Nhìn cả hành trình", [M("point")], props=[P("chess_board_three_moves", 0.42, 0.58, 0.48)],
       mg=[cards(3, "3 nước đi", 0.42, 0.5, at="3 nước đi", out_at="Giết thật nhanh")]),
    bd("Giết thật nhanh ý tưởng sai", [],
       props=[P("bad_idea_paper_pile", 0.2, 0.55, 0.36, label="1. giết nhanh ý tưởng sai"),
              P("prop_castle_moat_graphic", 0.5, 0.55, 0.36, at="Cược dài", label="2. cược dài, kể cả bị chê"),
              P("pudgy_v_surfer", 0.8, 0.55, 0.36, at="sống đủ lâu", label="3. sống đủ lâu")]),
    bd("Với người cầm cổ phiếu cũng vậy", [M("chart_down")],
       props=[P("prop_nvda_stock", 0.3, 0.55, 0.44)], mg=[chip("Từng sập hơn một nửa, nhiều lần", 0.42, 0.14, at="sập hơn một nửa", color=RED)]),
    sc("Phần thưởng chỉ đến", "set_long_term_investor_study", [C("smart_investor_reading", 0.6, 0.82)],
       mg=[chip("Hiểu vì sao mình cầm", 0.26, 0.2, at="hiểu vì sao", color=GREEN)]),
    sc("Công ty mang tên sự ghen tị", "set_marble_envy_hall", [C("pudgy_v_invidia_statue", 0.6, 0.9)],
       mg=[chip("Cả thế giới phải ghen tị", 0.26, 0.2, at="cả thế giới")]),
    bd("Còn bạn, Nvidia lúc này", [M("point", x=0.5, h=0.6)],
       props=[P("prop_trap", 0.78, 0.4, 0.3, at="hay bẫy")],
       mg=[chip("Đáy hay bẫy?", 0.5, 0.14, d=0.2, size=70),
           chip("Comment 1: đáy", 0.22, 0.42, at="Comment 1", color=GREEN, size=56),
           chip("Comment 2: bẫy", 0.22, 0.6, at="2 là bẫy", color=RED, size=56)]),
]
