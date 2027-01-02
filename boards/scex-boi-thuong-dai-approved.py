"""Bảng phân cảnh tay: "Điều khoản sàn crypto Việt không muốn bạn đọc" (Trọng chốt kịch bản 01/01/2027 VN).

Vibe bản thử 1 (QUY-TRINH-CHUNG Bước 2b): nhân vật vừa khung, ít nhãn, số trên thẻ giấy sạch, mỗi nhịp 1 thứ mới.
Ẩn dụ xuyên suốt: sàn = bãi giữ xe, tài sản = chiếc SH, bồi thường = tiền vé.
Phông, nhân vật, đồ vật mới vẽ bằng Google Flow 01/01 (src google_flow_0101, tiền tố scex_):
Minh (thân teal, 2 dáng), quản lý sàn (xám ấm), bảo vệ bãi xe (cam ấm), hợp đồng chữ nhỏ, vé xe, xe SH,
phòng máy chủ báo động, sảnh sàn, phòng trọng tài, bãi xe đêm.
Người dẫn chuyện: linh vật Smart Penguin (M). Thoại chen: Cánh cụt nhỏ (canh_cut_nho_peach) hỏi.
Chữ trên hình nằm ngang, không đè nhân vật (luật 01/01). Đoạn kết like + đăng ký và "Yêu quý các bạn." do board_long tự thêm.
"""
from board_kit import *

NHO = "canh_cut_nho_peach"
MINH = "scex_minh_piggy_teal"
MINH_LO = "scex_minh_phone_teal"
BOSS = "scex_manager_grey"
GUARD = "scex_guard_orange"
HACK = "hacker_mask"

HD = "prop_scex_contract_fine_print"
VE = "prop_scex_parking_ticket"
SH = "prop_scex_sh_scooter"
LICH = "calendar"
CAT = "hourglass"
LUP = "magnifier"
KHOA = "lock"
KHIEN = "shield"
VI = "prop_scex_ledger_nano"  # Trọng 02/01: ví crypto phải là ví thật (ví lạnh Ledger), không phải ví tiền
NIT = "prop_scex_rubber_band"
SEED = "prop_scex_seed_phrase_card"
CHIA = "key"
KET = "prop_empty_safe"
VI_RONG = "wallet_empty"
CAM = "prop_trump_banned_phone"
DT = "prop_vn_smartphone"
DT_DO = "phone_down"
PHI = "coin_fee_big"
HOI = "question"
CAU = "globe_with_flags"
TRON = "pie_chart"
SO = "prop_tu_passbook_flexible"
VN = "prop_vn_flag_vietnam"
BTC, ETH = "btc_coin", "eth_coin"

BAI = "scex_parking_lot_night"
MAY = "scex_server_room_alarm"
SAN = "scex_exchange_lobby"
TOA = "scex_arbitration_room"
PHONG = "set_vn_young_room_night"
NH = "set_50nt_bank_counter"


def ch(name, x=0.7, h=0.8, **kw):
    """Nhân vật đứng vừa khung (luật 28/12: thấy trọn chân, đầu cách mép trên)."""
    return C(name, x, min(h, 0.66), y=0.97, **kw)


def lg(tk="SCEX", x=0.27, y=0.11, h=0.075, **kw):
    """Logo thật (Trọng 02/01: sàn nào thì logo sàn đó, không vẽ bừa)."""
    return logo(tk, x, y, h, **kw)


def hoi(frm, text, set_=None):
    """Thoại chen: Cánh cụt nhỏ hỏi, câu hỏi hiện trong nhãn sáng bên trái nhân vật."""
    mg = [chip(text, 0.34, 0.2, light=True, size=48)]
    if set_:
        return sc(frm, set_, [ch(NHO, 0.74, 0.7)], mg=mg)
    return bd(frm, [ch(NHO, 0.74, 0.7)], mg=mg)


SHOTS = [
    # ===== HOOK + LỜI HỨA =====
    # Trọng 02/01: tăng nhịp đoạn gửi 1 tỷ, sàn đền 500 nghìn, mỗi hình khoảng 1 giây cho cà khịa vui hơn
    bd("Gửi sàn 1 tỷ", [ch(MINH_LO, 0.74, 0.72)],
       mg=[lg("SCEX", 0.32, 0.14, 0.08),
           num(1, 0.32, 0.44, suffix=" tỷ", label="gửi lên sàn", panel=True, size=130, color=INK, dur=0.6)]),
    bd("bỗng 1 ngày đẹp trời", [M("happy", x=0.78)],
       mg=[chip("Một ngày đẹp trời", 0.36, 0.38, size=60, color=GREEN)]),
    sc("mấy anh hacker ghé thăm", MAY, [ch(HACK, 0.7, 0.66)],
       mg=[stamp("HACK!", 0.27, 0.24, size=120, color=RED)]),
    sc("sàn đền bạn", SAN, [ch(BOSS, 0.74, 0.72)],
       mg=[lg("SCEX", 0.27, 0.12), chip("Sàn đền bạn...", 0.27, 0.3, size=56)]),
    bd("đúng 500 nghìn", [ch(BOSS, 0.8, 0.62)], props=[P(VE, 0.58, 0.62, 0.34)],
       mg=[num(500000, 0.3, 0.3, frm=1000000000, suffix=" đ", label="1 tỷ còn lại đúng chừng này", panel=True, size=96, color=RED, dur=0.8),
           stamp("CÒN 500K", 0.3, 0.62, size=90, color=RED)]),
    bd("Đây không phải truyện cười", [M("facepalm")],
       mg=[stamp("KHÔNG PHẢI TRUYỆN CƯỜI", 0.38, 0.38, size=70, color=RED)]),
    sc("Đây là công thức bồi thường mà SCEX", SAN, [ch(BOSS, 0.72, 0.74)],
       mg=[lg("SCEX", 0.27, 0.13, 0.09),
           chip("Sàn crypto hợp pháp đầu tiên", 0.27, 0.3, at="sàn crypto hợp pháp đầu tiên", size=44)]),
    bd("tự tay viết vào hợp đồng mở tài khoản", props=[P(HD, 0.34, 0.56, 0.66)],
       mg=[lg("SCEX", 0.72, 0.14),
           chip("Hợp đồng mở tài khoản", 0.72, 0.3, size=48),
           chip("Tháng 11", 0.72, 0.44, at="hồi tháng 11", size=48)]),
    bd("Và chỉ còn vài tháng nữa", props=[P(LICH, 0.3, 0.56, 0.5)],
       mg=[chip("Vài tháng nữa", 0.7, 0.28, size=52),
           chip("Gần như buộc gửi vào sàn như thế", 0.7, 0.44, at="gần như buộc phải", color=RED, size=40)]),
    bd("Hết video này", [M("point")],
       mg=[chip("Cơ chế bồi thường", 0.36, 0.28, at="cơ chế bồi thường", size=56),
           chip("của sàn crypto Việt Nam", 0.36, 0.42, at="sàn crypto Việt Nam", size=48)]),

    # ===== MỞ ĐẦU =====
    vid("Chào mừng mọi người", "assets/brand/intro-phu-thuy-B-16x9.mp4"),

    # ===== PHẦN 1: BÃI XE ĐỀN BẰNG GIÁ VÉ =====
    sc("Bạn mở một bãi giữ xe", BAI, [ch(GUARD, 0.74, 0.72)],
       mg=[num(5, 0.27, 0.22, suffix=" nghìn", label="một lượt gửi xe", panel=True, size=80, color=INK, at="thu 5 nghìn")]),
    sc("Một đêm, trộm dắt mất chiếc SH của khách", BAI, [ch(HACK, 0.72, 0.62)], props=[P(SH, 0.32, 0.64, 0.46)]),
    bd("Bạn đền khách đúng 5 nghìn", [ch(GUARD, 0.76, 0.7)], props=[P(VE, 0.32, 0.6, 0.5)],
       mg=[chip("Đền bằng tiền vé", 0.32, 0.16, at="bằng tiền vé", color=RED, size=50)]),
    sc("Khách chửi, bạn chỉ vào tấm vé", BAI, [ch(GUARD, 0.72, 0.74)],
       mg=[chip("Trong vé ghi rõ rồi mà", 0.27, 0.2, at="ghi rõ rồi mà", size=50)]),
    bd("Nghe vô lý đúng không", [M("shrug")], mg=[stamp("VÔ LÝ", 0.38, 0.38, size=110, color=RED)]),
    sc("Nhưng đó gần như chính là điều khoản bồi thường", SAN, [ch(BOSS, 0.72, 0.74)],
       mg=[lg("SCEX", 0.27, 0.11, at="hợp đồng SCEX"),
           chip("Hợp đồng SCEX", 0.27, 0.24, at="hợp đồng SCEX", size=50),
           chip("Sàn đầu tiên được cấp phép", 0.27, 0.36, at="sàn crypto đầu tiên", size=44)]),
    bd("Sàn chỉ đền tối đa bằng số thấp hơn giữa hai con số", props=[P(HD, 0.2, 0.62, 0.46)],
       mg=[lg("SCEX", 0.2, 0.14),
           chip("Số dư tài sản của bạn", 0.62, 0.26, at="số dư tài sản", size=46),
           chip("Phí trả cho sàn tháng trước", 0.62, 0.4, at="tổng phí bạn đã trả", size=46),
           stamp("LẤY SỐ THẤP HƠN", 0.62, 0.6, size=56, color=RED)]),
    bd("Ví dụ: Bạn có 1 tỷ trên sàn", [ch(MINH_LO, 0.78, 0.66)],
       mg=[lg("SCEX", 0.56, 0.12, 0.065),
           num(1, 0.32, 0.24, suffix=" tỷ", label="trên sàn", panel=True, size=90, color=INK),
           num(500, 0.32, 0.56, suffix=" nghìn", label="phí tháng trước", panel=True, size=80, color=INK, at="trả 500 nghìn")]),
    bd("Số thấp hơn là 500 nghìn", [M("point")],
       mg=[stamp("500 NGHÌN", 0.38, 0.38, size=100, color=RED)]),
    sc("Sàn làm mất 1 tỷ, đền tối đa 500 nghìn", MAY, [ch(MINH_LO, 0.74, 0.7)],
       mg=[lg("SCEX", 0.5, 0.1, 0.065),
           num(1, 0.27, 0.22, prefix="-", suffix=" tỷ", label="sàn làm mất", panel=True, size=80, color=RED),
           num(500, 0.27, 0.54, suffix=" nghìn", label="sàn đền", panel=True, size=70, color=INK, at="đền tối đa")]),
    bd("Đúng 0,05% số tiền của bạn", [M("shock")], mg=[stamp("0,05%", 0.38, 0.38, size=150, color=RED)]),
    hoi("Vậy là mất nguyên chiếc xe SH", "Mất chiếc SH, được trả mấy đồng lẻ?", BAI),
    sc("Đúng rồi, mà em bắt buộc chỉ được gửi xe ở đấy", BAI, [ch(GUARD, 0.74, 0.72)],
       mg=[chip("Bắt buộc gửi ở đây", 0.27, 0.18, size=50),
           chip("Gửi chỗ khác là bị sờ gáy", 0.27, 0.32, at="sờ gáy", color=RED, size=46)]),
    bd("Còn tệ hơn nữa", [M("warn")], mg=[stamp("TỆ HƠN NỮA", 0.38, 0.38, size=100, color=RED)]),
    bd("Công thức này phạt nặng nhất", [ch(MINH, 0.76, 0.7)],
       mg=[chip("Người hiền lành nhất", 0.32, 0.26, at="hiền lành nhất", size=50),
           chip("Holders", 0.32, 0.42, at="các holders", color=RED, size=64)]),
    bd("Tháng trước bạn không đặt lệnh nào", props=[P(LICH, 0.28, 0.56, 0.5)],
       mg=[chip("Không đặt lệnh nào", 0.7, 0.28, size=50),
           num(0, 0.7, 0.52, suffix=" đồng", label="phí tháng trước", panel=True, size=80, color=RED, at="phí bạn trả bằng 0")]),
    bd("Số thấp hơn giữa 1 tỷ và 0 là bao nhiêu", [M("think")],
       mg=[chip("1 tỷ hay 0?", 0.36, 0.24, size=60),
           stamp("0", 0.36, 0.5, size=170, color=RED, at="Là 0")]),
    bd("Giữ coin càng lâu", props=[P(CAT, 0.28, 0.56, 0.56)],
       mg=[chip("Giữ càng lâu, ít giao dịch", 0.7, 0.28, at="ít giao dịch", size=44),
           chip("Bị hack: đền càng ít", 0.7, 0.44, at="được đền ít", color=RED, size=48)]),
    bd("Chưa hết", [M("point")], mg=[stamp("CHƯA HẾT", 0.38, 0.38, size=110)]),
    bd("Bản tháng 11 chỉ nhận đền khi", props=[P(HD, 0.2, 0.58, 0.5)],
       mg=[chip("Bất cẩn nghiêm trọng", 0.62, 0.2, at="bất cẩn nghiêm trọng", size=44),
           chip("Cố ý làm sai", 0.62, 0.32, at="cố ý làm sai", size=44),
           chip("Gian lận", 0.62, 0.44, at="gian lận", size=44),
           chip("Vi phạm nghiêm trọng, kéo dài", 0.62, 0.56, at="vi phạm nghiêm trọng", size=42)]),
    bd("Sàn chỉ sơ suất bình thường thôi", props=[P(NIT, 0.3, 0.56, 0.44)],
       mg=[chip("Sơ suất bình thường", 0.7, 0.28, size=48),
           stamp("ĐÚNG CÁI NỊT", 0.7, 0.5, size=64, color=RED, at="đúng cái nịt")]),
    bd("Bạn có thể nghĩ", [M("think")],
       mg=[chip("Sàn nào chẳng viết có lợi cho mình", 0.36, 0.26, size=42),
           chip("Tránh ra là xong?", 0.36, 0.4, at="tránh ra là xong", size=52)]),
    sc("Nhưng lần này, bạn sẽ khó mà tránh ra được", BAI, [ch(MINH_LO, 0.72, 0.72)],
       mg=[stamp("KHÓ MÀ TRÁNH", 0.28, 0.24, size=64, color=RED)]),

    # ===== PHẦN 2: BÃI XE BẮT BUỘC PHẢI GỬI =====
    bd("Ngày 24/6/2027 là hạn chót", props=[P(LICH, 0.28, 0.56, 0.5)],
       mg=[stamp("24/6/2027", 0.7, 0.3, size=90, color=RED), chip("Hạn chót", 0.7, 0.5, size=56)]),
    bd("Từ ngày đó, người Việt mua bán crypto ngoài sàn", props=[P(CAM, 0.28, 0.56, 0.5)],
       mg=[chip("Ngoài sàn Bộ Tài chính cấp phép", 0.7, 0.28, at="Bộ Tài chính", size=40),
           chip("Có thể bị phạt", 0.7, 0.44, at="có thể bị phạt", color=RED, size=52)]),
    sc("Sàn được cấp phép đầu tiên chính là SCEX", SAN, [ch(BOSS, 0.74, 0.72)],
       mg=[lg("SCEX", 0.27, 0.11),
           chip("Giấy phép số 01, ngày 24/12", 0.27, 0.24, at="giấy phép số 01", size=42),
           num(10000, 0.27, 0.48, suffix=" tỷ đồng", label="vốn điều lệ", panel=True, size=66, color=INK, at="vốn điều lệ")]),
    sc("Nói theo kiểu bãi xe", BAI, [ch(GUARD, 0.74, 0.72)],
       mg=[chip("Cả thành phố cấm đậu ngoài đường", 0.28, 0.16, at="cấm đậu xe", size=40),
           chip("Bãi đầu tiên: mất xe đền 5 nghìn", 0.28, 0.3, at="mất xe đền 5 nghìn", color=RED, size=40)]),
    sc("Minh là một ví dụ", PHONG, [ch(MINH, 0.72, 0.74)],
       mg=[chip("Minh, 28 tuổi", 0.27, 0.16, at="28 tuổi", size=50),
           chip("Nhân viên văn phòng, Hà Nội", 0.28, 0.29, at="Hà Nội", size=42),
           chip("Lương 15 triệu", 0.27, 0.42, at="lương 15 triệu", size=50)]),
    bd("4 năm nay, mỗi tháng Minh trích 3 đến 5 triệu", props=[P(BTC, 0.2, 0.4, 0.26), P(ETH, 0.2, 0.72, 0.26)],
       mg=[chip("3 đến 5 triệu mỗi tháng", 0.6, 0.24, size=48),
           num(300, 0.6, 0.52, suffix=" triệu", label="sau 4 năm", panel=True, size=90, color=GREEN, at="khoảng 300 triệu")]),
    bd("đang nằm trên sàn nước ngoài", [ch(MINH_LO, 0.76, 0.7)],
       mg=[chip("Đang trên sàn nước ngoài", 0.32, 0.3, size=50)]),
    bd("Tháng 6, Minh phải quyết định", [ch(MINH_LO, 0.76, 0.7)],
       mg=[chip("Tháng 6", 0.32, 0.24, size=56), chip("Chuyển về đâu?", 0.32, 0.4, at="chuyển về đâu", color=RED, size=60)]),
    bd("Điều trớ trêu là chính luật chơi", props=[P(VN, 0.2, 0.34, 0.22)],
       mg=[chip("Luật: sàn phải bồi thường", 0.62, 0.2, at="bồi thường thiệt hại", color=GREEN, size=46),
           chip("Bảo mật mất an toàn", 0.62, 0.34, at="bảo mật mất an toàn", size=44),
           chip("Bị xâm nhập", 0.62, 0.46, at="bị xâm nhập", size=44),
           chip("Bị lừa đảo", 0.62, 0.58, at="bị lừa đảo", size=44)]),
    bd("Luật bảo phải đền", props=[P(VN, 0.2, 0.3, 0.2), P(HD, 0.2, 0.7, 0.36)],
       mg=[chip("Luật: phải đền", 0.6, 0.3, color=GREEN, size=54),
           chip("Hợp đồng: đền bằng tiền phí", 0.6, 0.48, at="hợp đồng của sàn", color=RED, size=46)]),
    bd("Rồi ngày 30/12, SCEX sửa hợp đồng", props=[P(HD, 0.3, 0.56, 0.6)],
       mg=[lg("SCEX", 0.72, 0.14), stamp("30/12", 0.72, 0.34, size=100), chip("Sửa tới đâu?", 0.72, 0.56, at="sửa tới đâu", size=56)]),

    # ===== PHẦN 3: BỎ TRẦN, KHÔNG SỐ THAY =====
    sc("SCEX bỏ trần bồi thường ngày 30/12", SAN, [ch(BOSS, 0.74, 0.72)],
       mg=[lg("SCEX", 0.27, 0.11),
           stamp("BỎ TRẦN", 0.27, 0.3, size=80, color=GREEN),
           chip("Tin tốt thật", 0.27, 0.48, at="tin tốt thật", color=GREEN, size=50)]),
    bd("Công thức", props=[P(HD, 0.2, 0.58, 0.5)],
       mg=[chip("Xoá: đền bằng phí tháng trước", 0.62, 0.3, size=44),
           chip("Xoá: chỉ đền khi bất cẩn nặng", 0.62, 0.46, at="Giới hạn", size=44)]),
    bd("Bản mới ghi", props=[P(HD, 0.2, 0.58, 0.5)],
       mg=[chip("Thiệt hại trực tiếp, thực tế", 0.62, 0.24, at="thiệt hại trực tiếp", size=44),
           chip("Chứng minh được", 0.62, 0.38, at="chứng minh được", size=46),
           chip("Theo pháp luật hoặc thoả thuận", 0.62, 0.52, at="theo quy định pháp luật", size=42)]),
    bd("Hồ sơ hợp lệ thì tối đa 30 ngày làm việc phải trả", props=[P(CAT, 0.3, 0.56, 0.56)],
       mg=[num(30, 0.7, 0.38, suffix=" ngày", label="ngày làm việc", panel=True, size=100, color=INK)]),
    bd("Nghe đẹp", [M("happy")], mg=[chip("Nghe đẹp", 0.38, 0.36, color=GREEN, size=70)]),
    bd("Nhưng đọc kỹ thì cái trần 500 nghìn bị gỡ đi", props=[P(LUP, 0.26, 0.54, 0.5)],
       mg=[chip("Trần 500 nghìn: gỡ", 0.66, 0.28, size=50),
           stamp("KHÔNG CÓ SỐ THAY", 0.66, 0.48, size=60, color=RED, at="không có con số nào")]),
    bd("Không có quỹ dự phòng", props=[P(KET, 0.26, 0.56, 0.5)],
       mg=[chip("Không quỹ dự phòng", 0.66, 0.24, size=48),
           chip("Không cam kết đền 100%", 0.66, 0.38, at="cam kết đền 100%", size=46),
           chip("Không mức tối thiểu", 0.66, 0.52, at="mức tối thiểu", size=48)]),
    bd("Chỉ có một câu", [M("shrug")],
       mg=[chip("Theo pháp luật hoặc theo thoả thuận", 0.36, 0.34, at="theo pháp luật", size=44)]),
    bd("Bản mới còn loại trừ hẳn một nhóm thiệt hại", props=[P(HD, 0.2, 0.58, 0.5)],
       mg=[chip("Mất tiền lời", 0.62, 0.26, at="mất lợi nhuận", color=RED, size=50),
           chip("Mất cơ hội đầu tư", 0.62, 0.4, at="mất cơ hội", color=RED, size=50),
           chip("Thiệt hại gián tiếp", 0.62, 0.54, at="gián tiếp", color=RED, size=50)]),
    bd("Ví dụ đời thường: Bitcoin đang chạy", props=[P(BTC, 0.3, 0.5, 0.4)],
       mg=[chip("Bitcoin đang chạy", 0.7, 0.36, color=GREEN, size=54)]),
    bd("Minh muốn chốt lời thì app đứng hình 2 tiếng", [ch(MINH_LO, 0.76, 0.7)],
       mg=[chip("Muốn chốt lời", 0.32, 0.2, size=50),
           num(2, 0.32, 0.44, suffix=" tiếng", label="app đứng hình", panel=True, size=90, color=RED, at="đứng hình 2 tiếng")]),
    bd("lúc vào lại được thì giá đã rơi 10%", props=[P(DT_DO, 0.3, 0.56, 0.6)],
       mg=[num(10, 0.7, 0.38, prefix="-", suffix="%", label="giá đã rơi", panel=True, size=110, color=RED)]),
    bd("Khoản lời bốc hơi đó là mất cơ hội", [M("sad")],
       mg=[chip("Mất cơ hội", 0.38, 0.26, size=56),
           stamp("SÀN KHÔNG ĐỀN", 0.38, 0.46, size=70, color=RED, at="Sàn không đền")]),
    hoi("Vậy bỏ trần rồi thì mất bao nhiêu", "Mất bao nhiêu được đền bấy nhiêu?", SAN),
    bd("Không. Bỏ trần chỉ có nghĩa là", props=[P(VE, 0.3, 0.58, 0.5)],
       mg=[stamp("KHÔNG", 0.7, 0.26, size=80, color=RED),
           chip("Vé không in sẵn 5 nghìn nữa", 0.7, 0.46, at="không còn in sẵn", size=44)]),
    bd("Còn được đền bao nhiêu thì vẫn là ẩn số", props=[P(HOI, 0.3, 0.56, 0.5)],
       mg=[stamp("ẨN SỐ", 0.7, 0.38, size=110, color=RED)]),

    # ===== PHẦN 4: TỰ LÀM THÁM TỬ =====
    bd("Muốn được đền, bạn phải tự chứng minh thiệt hại", [ch(MINH_LO, 0.76, 0.7)],
       mg=[chip("Tự chứng minh thiệt hại", 0.32, 0.26, size=48),
           chip("Tự chứng minh sàn có lỗi", 0.32, 0.4, at="sàn có lỗi", color=RED, size=48)]),
    bd("Bản mới bắt khách khiếu nại", props=[P(CAT, 0.28, 0.56, 0.56)],
       mg=[chip("Khiếu nại, nộp chứng cứ", 0.7, 0.28, size=48),
           chip("Trong thời hạn hợp lý", 0.7, 0.42, at="thời hạn hợp lý", size=48)]),
    bd("Hợp lý là 7 ngày hay 30 ngày", props=[P(LICH, 0.28, 0.56, 0.5)],
       mg=[chip("7 ngày?", 0.62, 0.26, size=56), chip("30 ngày?", 0.8, 0.26, at="hay 30 ngày", size=56),
           stamp("KHÔNG GHI SỐ", 0.7, 0.48, size=66, color=RED, at="không ghi con số")]),
    sc("Sàn thì được quyền tự điều tra", SAN, [ch(BOSS, 0.74, 0.72)],
       mg=[lg("SCEX", 0.27, 0.11),
           chip("Tự điều tra", 0.27, 0.25, size=50),
           chip("Tự đòi giấy tờ", 0.27, 0.37, at="tự yêu cầu giấy tờ", size=50),
           chip("Đủ căn cứ mới đền", 0.27, 0.49, at="đủ căn cứ", color=RED, size=50)]),
    sc("Thử nghĩ tới lúc Minh mất tiền", PHONG, [ch(MINH_LO, 0.72, 0.74)]),
    sc("Nhật ký hệ thống, lịch sử đăng nhập", MAY,
       mg=[chip("Nhật ký hệ thống", 0.24, 0.2, size=48),
           chip("Lịch sử đăng nhập", 0.24, 0.32, at="lịch sử đăng nhập", size=48),
           chip("Dấu vết kẻ gian", 0.24, 0.44, at="dấu vết kẻ gian", size=48),
           chip("Nằm trong máy chủ của sàn", 0.26, 0.58, at="máy chủ của sàn", color=RED, size=44)]),
    bd("Người giữ bằng chứng là sàn", [ch(BOSS, 0.22, 0.54), ch(MINH_LO, 0.8, 0.54)],
       mg=[lg("SCEX", 0.22, 0.2, 0.065),
           chip("Giữ bằng chứng: sàn", 0.51, 0.12, size=40),
           chip("Chấm bằng chứng: sàn", 0.51, 0.22, at="người chấm", size=40),
           chip("Phải chứng minh: Minh", 0.51, 0.32, at="người phải chứng minh", color=RED, size=40)]),
    bd("Lúc thu phí, sàn thu tự động từng lệnh", props=[P(PHI, 0.3, 0.56, 0.66)],
       mg=[chip("Thu phí: tự động từng lệnh", 0.7, 0.36, color=GREEN, size=44)]),
    bd("Lúc mất tiền, khách phải tự đi làm thám tử", [ch(MINH_LO, 0.76, 0.7)], props=[P(LUP, 0.5, 0.6, 0.36)],
       mg=[stamp("TỰ LÀM THÁM TỬ", 0.3, 0.26, size=60, color=RED)]),
    bd("Nhưng tự chứng minh còn là may", [M("warn")],
       mg=[chip("Tự chứng minh còn là may", 0.36, 0.26, size=48),
           chip("Kiểu mất tiền đáng sợ nhất", 0.36, 0.42, at="đáng sợ nhất", color=RED, size=48)]),

    # ===== PHẦN 5: HACK LÀ NGOÀI KIỂM SOÁT =====
    sc("Với sàn crypto, nỗi sợ số một là bị hack", MAY, [ch(HACK, 0.72, 0.66)],
       mg=[stamp("NỖI SỢ SỐ 1", 0.27, 0.22, size=70, color=RED)]),
    bd("Vậy mà trong danh sách điều khoản", props=[P(HD, 0.2, 0.58, 0.5)],
       mg=[chip("Miễn trách nhiệm", 0.62, 0.24, at="miễn trách nhiệm", size=48),
           chip("Ngoài khả năng kiểm soát", 0.62, 0.38, at="ngoài khả năng kiểm soát", size=46),
           chip("Có cả tấn công mạng", 0.62, 0.52, at="tấn công mạng", color=RED, size=48)]),
    sc("Trộm cạy khoá vào bãi xe", BAI, [ch(GUARD, 0.74, 0.72)],
       mg=[chip("Trộm cạy khoá vào bãi", 0.27, 0.16, size=46),
           chip("Bảo vệ: ngoài khả năng kiểm soát", 0.29, 0.3, at="bảo vệ thì bảo", color=RED, size=40)]),
    sc("Chính phần cảnh báo rủi ro của SCEX", MAY,
       mg=[lg("SCEX", 0.26, 0.11),
           chip("Có bảo mật, ví nóng ví lạnh", 0.26, 0.25, at="ví nóng ví lạnh", size=44),
           chip("Không loại trừ hoàn toàn", 0.26, 0.38, at="không loại trừ", color=RED, size=46)]),
    bd("Giao dịch phát sinh do lỗi hệ thống", props=[P(DT, 0.26, 0.56, 0.56)],
       mg=[chip("Lệnh có thể bị huỷ, điều chỉnh", 0.66, 0.28, at="bị huỷ hoặc điều chỉnh", color=RED, size=42),
           chip("Dù màn hình đã báo khớp", 0.66, 0.44, at="đã báo khớp lệnh", size=44)]),
    bd("So với một vụ có thật", [M("explain")],
       mg=[lg("BYBIT", 0.36, 0.13, 0.08),
           chip("Tháng 2/2025", 0.36, 0.29, at="tháng 2/2025", size=52),
           stamp("BỊ HACK 1,5 TỶ ĐÔ", 0.36, 0.46, size=66, color=RED, at="1,5 tỷ đô"),
           chip("Vụ hack crypto lớn nhất lịch sử", 0.36, 0.62, at="lớn nhất lịch sử", size=42)]),
    bd("Chưa tới 3 ngày sau", props=[P(KHIEN, 0.28, 0.54, 0.5)],
       mg=[lg("BYBIT", 0.7, 0.12, 0.07),
           num(3, 0.7, 0.34, suffix=" ngày", label="bù lại cho khách", panel=True, size=80),
           stamp("100%", 0.7, 0.62, size=90, color=GREEN, at="100%")]),
    bd("Không ai bắt Bybit làm vậy", [M("point")],
       mg=[lg("BYBIT", 0.36, 0.13, 0.07),
           chip("Không ai bắt", 0.36, 0.3, size=54),
           chip("Không làm thì sàn chết", 0.36, 0.44, at="sàn chết", color=RED, size=52)]),
    sc("Còn hợp đồng của sàn hợp pháp đầu tiên", SAN, [ch(BOSS, 0.74, 0.72)],
       mg=[lg("SCEX", 0.27, 0.11),
           chip("Cửa thoát cho sàn", 0.27, 0.25, at="cửa thoát", size=50),
           chip("Nhà đầu tư tự bơi", 0.27, 0.38, at="tự bơi", color=RED, size=50)]),

    # ===== PHẦN 6: KHÔNG BẢO HIỂM NÀO ĐỠ =====
    sc("Gửi tiết kiệm ngân hàng", NH, props=[P(SO, 0.24, 0.62, 0.4)],
       mg=[num(125, 0.7, 0.24, suffix=" triệu", label="bảo hiểm tiền gửi", panel=True, size=80, color=GREEN, at="125 triệu")]),
    bd("Còn coin trên sàn thì hợp đồng ghi rõ", props=[P(BTC, 0.26, 0.56, 0.36)],
       mg=[lg("SCEX", 0.26, 0.18),
           stamp("KHÔNG BẢO HIỂM", 0.68, 0.38, size=70, color=RED, at="không thuộc phạm vi")]),
    bd("Điều khoản còn nói thêm", props=[P(KET, 0.26, 0.56, 0.5)],
       mg=[chip("Sàn mua bảo hiểm an ninh mạng", 0.66, 0.28, at="bảo hiểm an ninh mạng", size=42),
           chip("Bạn vẫn không được đền tự động", 0.66, 0.44, at="đền tự động", color=RED, size=42)]),
    sc("Bãi xe có mua bảo hiểm", BAI, [ch(GUARD, 0.74, 0.72)],
       mg=[chip("Tiền bảo hiểm là của bãi", 0.27, 0.2, at="tiền bảo hiểm là của bãi", color=RED, size=46)]),
    bd("Và chính SCEX cũng dặn khách một câu", [M("warn")],
       mg=[lg("SCEX", 0.36, 0.12),
           chip("Chỉ giao dịch bằng số tiền", 0.36, 0.28, at="chỉ nên giao dịch", size=48),
           chip("có thể chấp nhận mất", 0.36, 0.42, at="chấp nhận mất", color=RED, size=52)]),

    # ===== PHẦN 7: GỬI RỒI CHƯA CHẮC LẤY LẠI ĐƯỢC =====
    sc("Ở bãi xe bình thường", BAI, [ch(GUARD, 0.76, 0.66)], props=[P(SH, 0.5, 0.66, 0.38)],
       mg=[chip("Lấy xe lúc nào cũng được", 0.26, 0.18, at="lúc nào thì lấy", color=GREEN, size=44)]),
    sc("Nhưng bãi này thì khác", BAI,
       mg=[stamp("BÃI NÀY KHÁC", 0.3, 0.22, size=70, color=RED)]),
    bd("Tuỳ loại coin", props=[P(VI, 0.22, 0.6, 0.4)],
       mg=[lg("LEDGER", 0.22, 0.2, 0.1),
           chip("Có thể không rút ra ví cá nhân", 0.62, 0.28, at="ví cá nhân", color=RED, size=42),
           chip("Có thể không chuyển ra nước ngoài", 0.62, 0.44, at="sàn nước ngoài", color=RED, size=42)]),
    bd("Giá trên sàn xấu", props=[P(DT_DO, 0.26, 0.56, 0.56)],
       mg=[chip("Tạm ngừng giao dịch", 0.66, 0.22, at="tạm ngừng", size=46),
           chip("Huỷ niêm yết", 0.66, 0.36, at="huỷ niêm yết", size=46),
           stamp("BỊ KẸT", 0.66, 0.56, size=80, color=RED, at="bị kẹt lại")]),
    hoi("Huỷ niêm yết là sao anh", "Huỷ niêm yết là sao?"),
    bd("Là coin bị gỡ khỏi sàn", props=[P(BTC, 0.28, 0.5, 0.36)],
       mg=[chip("Coin bị gỡ khỏi sàn", 0.68, 0.28, size=50),
           chip("Không mua bán được nữa", 0.68, 0.42, at="không mua bán được", color=RED, size=48)]),
    bd("6 tháng không phát sinh giao dịch", props=[P(LICH, 0.26, 0.56, 0.5)],
       mg=[num(6, 0.68, 0.26, suffix=" tháng", label="không giao dịch", panel=True, size=80, color=INK),
           chip("Tài khoản có thể bị khoá", 0.68, 0.54, at="bị khoá", color=RED, size=44)]),
    bd("Có dấu hiệu bất thường", props=[P(KHOA, 0.26, 0.54, 0.5)],
       mg=[chip("Hạn chế hoặc phong toả", 0.68, 0.36, at="hạn chế", color=RED, size=48)]),
    sc("Và sàn có quyền bán tài sản của bạn", SAN, [ch(BOSS, 0.74, 0.72)],
       mg=[lg("SCEX", 0.27, 0.11),
           chip("Sàn được bán tài sản của bạn", 0.28, 0.25, size=42),
           chip("Để trừ phí, thuế", 0.27, 0.38, at="trừ các nghĩa vụ", color=RED, size=48)]),
    sc("Tức là Minh gửi tiền DCA 4 năm vào đây", PHONG, [ch(MINH_LO, 0.72, 0.74)],
       mg=[lg("SCEX", 0.27, 0.11), chip("DCA 4 năm", 0.27, 0.25, size=56), chip("Để yên như thói quen cũ", 0.27, 0.38, at="thói quen cũ", size=44)]),
    bd("6 tháng sau quay lại", [ch(MINH_LO, 0.76, 0.7)],
       mg=[lg("SCEX", 0.32, 0.12),
           stamp("TÀI KHOẢN BỊ KHOÁ", 0.32, 0.32, size=58, color=RED, at="bị khoá"),
           chip("Tài sản bị bán để trừ phí, thuế", 0.32, 0.5, at="bán tháo", color=RED, size=40)]),

    # ===== PHẦN 8: CÃI NHAU KHÔNG RA TOÀ =====
    bd("Đòi mà sàn không chịu", props=[P(HD, 0.26, 0.56, 0.56)],
       mg=[lg("SCEX", 0.68, 0.2),
           chip("Không kiện ra toà được", 0.68, 0.36, at="không kiện ra toà", color=RED, size=48)]),
    sc("Hợp đồng ghi: thương lượng không thành", TOA,
       mg=[chip("Trung tâm Trọng tài Quốc tế Việt Nam", 0.5, 0.12, at="Trung tâm Trọng tài", size=44)]),
    sc("Trọng tài xử nhanh hơn toà", TOA,
       mg=[chip("Nhanh hơn toà", 0.5, 0.1, color=GREEN, size=44),
           chip("Tốn phí, tốn luật sư", 0.5, 0.2, at="tốn phí", color=RED, size=44),
           chip("Gần như không kháng cáo", 0.5, 0.3, at="không kháng cáo", color=RED, size=44)]),
    bd("Một bên là Minh, lương 15 triệu", [ch(MINH_LO, 0.18, 0.56), ch(BOSS, 0.82, 0.56)],
       mg=[lg("SCEX", 0.82, 0.14, 0.065),
           num(15, 0.5, 0.2, suffix=" triệu", label="lương Minh", panel=True, size=70, color=INK),
           num(10000, 0.5, 0.52, suffix=" tỷ", label="vốn sàn, có phòng pháp chế", panel=True, size=64, color=RED, at="10.000 tỷ")]),
    bd("Ai chịu được lâu hơn thì bạn tự hiểu", [M("shrug")],
       mg=[chip("Ai chịu được lâu hơn?", 0.36, 0.34, size=56)]),
    hoi("Vậy là mình ký vào tờ giấy", "Ai thắng đã biết trước rồi hả anh?", TOA),
    bd("Gần như vậy, nếu mình ký mà không đọc", props=[P(HD, 0.3, 0.56, 0.6)],
       mg=[stamp("ĐỌC TRƯỚC KHI KÝ", 0.7, 0.38, size=60, color=RED)]),

    # ===== PHẦN 9: MINH NÊN LÀM GÌ =====
    bd("Không có sàn crypto nào hoàn hảo", [M("think")],
       mg=[stamp("KHÔNG SÀN NÀO HOÀN HẢO", 0.38, 0.36, size=60)]),
    bd("Sàn nước ngoài cũng có thể sập", props=[P(KHIEN, 0.22, 0.56, 0.46)],
       mg=[chip("Sàn nước ngoài cũng có thể sập", 0.66, 0.2, size=42),
           lg("BINANCE", 0.52, 0.38, 0.075, at="Binance"), lg("BYBIT", 0.82, 0.38, 0.075, at="Bybit"),
           chip("Đã từng đền 100% cho user", 0.66, 0.56, at="bồi thường 100%", color=GREEN, size=42)]),
    bd("Nhưng từ tháng 6 này", props=[P(CAM, 0.26, 0.56, 0.5)],
       mg=[chip("Dùng sàn không phép", 0.68, 0.28, size=48),
           chip("Có thể bị phạt", 0.68, 0.42, at="bị phạt", color=RED, size=52)]),
    bd("Nên câu hỏi không phải là có dùng sàn hợp pháp hay không", [M("explain")],
       mg=[chip("Gửi vào đó bao nhiêu?", 0.36, 0.26, at="gửi vào đó bao nhiêu", size=52),
           chip("Giữ mình an toàn thế nào?", 0.36, 0.42, at="an toàn thế nào", color=GREEN, size=50)]),
    sc("Việc Minh làm là chỉ để trên sàn số tiền cần giao dịch", PHONG, [ch(MINH_LO, 0.72, 0.74)],
       mg=[lg("SCEX", 0.28, 0.12), chip("Trên sàn: tiền cần giao dịch", 0.28, 0.27, size=44)]),
    bd("Phần giữ dài hạn thì tự giữ trong ví cá nhân", props=[P(VI, 0.24, 0.6, 0.42)],
       mg=[lg("LEDGER", 0.24, 0.2, 0.1),
           chip("Dài hạn: tự giữ trong ví cá nhân", 0.66, 0.26, color=GREEN, size=42),
           chip("Chỉ giữ thì không bắt chuyển về sàn", 0.66, 0.42, at="không bắt phải chuyển", size=40)]),
    hoi("Ví cá nhân là gì anh", "Ví cá nhân là gì?"),
    bd("Là ví chỉ mình bạn giữ chìa khoá", props=[P(VI, 0.2, 0.27, 0.22), P(SEED, 0.24, 0.69, 0.4, at="chép chìa ra giấy")],
       mg=[chip("Chỉ bạn giữ chìa", 0.64, 0.2, size=48),
           chip("Sàn không đụng vào được", 0.64, 0.32, at="sàn không đụng vào", color=GREEN, size=46),
           chip("Mất chìa là mất luôn", 0.64, 0.44, at="mất chìa là mất luôn", color=RED, size=46),
           chip("Chép 12 từ khôi phục ra giấy, cất kỹ", 0.64, 0.56, at="chép chìa ra giấy", size=42)]),
    bd("Từ 300 triệu, Minh chuyển về sàn khoảng 30 triệu", [ch(MINH_LO, 0.78, 0.66)],
       mg=[num(300, 0.32, 0.22, suffix=" triệu", label="tổng tài sản", panel=True, size=80, color=INK),
           num(30, 0.32, 0.54, suffix=" triệu", label="để trên sàn SCEX", panel=True, size=80, color=INK, at="khoảng 30 triệu")]),
    bd("270 triệu còn lại Minh tự giữ", props=[P(VI, 0.26, 0.6, 0.42)],
       mg=[lg("LEDGER", 0.26, 0.2, 0.1),
           num(270, 0.68, 0.38, suffix=" triệu", label="tự giữ trong ví cá nhân", panel=True, size=90, color=GREEN)]),
    sc("Nếu bãi có chuyện", BAI, [ch(MINH_LO, 0.72, 0.72)],
       mg=[stamp("MẤT CÙNG LẮM 10%", 0.28, 0.2, size=56, color=RED, at="một phần mười"),
           chip("Không mất cả chì lẫn chài", 0.27, 0.38, at="cả chì lẫn chài", color=GREEN, size=44)]),
    bd("Tầm này sướng nhất chắc là anh em có người thân ở nước ngoài", props=[P(CAU, 0.3, 0.55, 0.56)],
       mg=[chip("Có người thân ở nước ngoài", 0.7, 0.28, size=44),
           chip("Uỷ quyền ví cho người thân", 0.7, 0.44, at="uỷ quyền ví", size=44)]),
    bd("Mình thì không có nên chỉ biết ước hihi", [M("sweat")]),

    # ===== KẾT =====
    bd("Quay lại câu hỏi đầu video", [ch(MINH_LO, 0.78, 0.66)],
       mg=[lg("SCEX", 0.32, 0.12, 0.08),
           num(1, 0.32, 0.34, suffix=" tỷ", label="gửi vào sàn SCEX", panel=True, size=90, color=INK),
           chip("Mất sạch, đền bao nhiêu?", 0.32, 0.6, at="được đền bao nhiêu", color=RED, size=48)]),
    bd("Tháng 11, câu trả lời là 500 nghìn", props=[P(VE, 0.28, 0.58, 0.5)],
       mg=[lg("SCEX", 0.7, 0.14),
           num(500, 0.7, 0.42, suffix=" nghìn", label="tháng 11", panel=True, size=90, color=RED)]),
    bd("Từ 30/12, câu trả lời là", props=[P(LUP, 0.26, 0.54, 0.5)],
       mg=[chip("Chứng minh được bao nhiêu", 0.66, 0.3, size=46),
           chip("thì đền bấy nhiêu", 0.66, 0.44, at="được đền bấy nhiêu", size=46)]),
    sc("Bỏ trần là một bước đúng", SAN, [ch(BOSS, 0.74, 0.72)],
       mg=[lg("SCEX", 0.27, 0.11),
           chip("Bỏ trần: bước đúng", 0.27, 0.25, color=GREEN, size=48),
           chip("Cần viết ra con số dám đền", 0.28, 0.38, at="con số mình dám đền", size=44)]),
    bd("Còn bạn, với hợp đồng này", props=[P(TRON, 0.28, 0.56, 0.5)],
       mg=[chip("Bạn để bao nhiêu % trên sàn?", 0.68, 0.28, size=46),
           chip("Viết con số vào bình luận", 0.68, 0.44, at="Viết con số", color=GREEN, size=46)]),
]
