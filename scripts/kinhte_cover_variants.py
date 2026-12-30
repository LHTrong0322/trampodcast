"""3 bản bìa video dài "Mặt tối của kinh tế Việt Nam" (Trọng duyệt video 30/12, làm hậu kì). Luật bìa video dài (25/12, 26/12):
1 đến 4 chữ nổi, nổi nhất là 1 con số, nhân vật to nhìn thẳng người xem, chữ vàng hoặc trắng viền đen, vật biểu tượng, bìa nói
kết quả, tiêu đề hé ý khác, không lặp chữ. Không handle @Trong0322. Chạy: python scripts/kinhte_cover_variants.py <thư mục ra>
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from genz_cover_variants import (W, H, ANTON, BVP, INK, YEL, RED, WHITE, F, prop, bg, shadow, text, pill, brand)


def v1_bon_tren_nam(out):
    """Cảng container: 5 ĐÔ trắng, 4 ĐÔ vàng to, nhãn đỏ CỦA NƯỚC NGOÀI, công nhân nhà máy cầm điện thoại."""
    im = bg("set_vn_container_port", blur=5, dark=0.55)
    d = ImageDraw.Draw(im)
    text(d, (560, 130), "5 ĐÔ XUẤT KHẨU", F(BVP, 96), WHITE, stroke=10)
    text(d, (560, 545), "4 ĐÔ", F(ANTON, 380), YEL, stroke=14)
    pill(d, 560, 850, "CỦA NƯỚC NGOÀI", F(BVP, 78), RED, WHITE, pad=(40, 20), r=24)
    ch = prop("pudgy_vn_factory_worker_sky", 820)
    shadow(im, ch, (W - ch.width - 70, H - ch.height + 20))
    brand(ImageDraw.Draw(im))
    im.convert("RGB").save(out / "1-bon-tren-nam-do.jpg", quality=92)


def v2_soi_guong(out):
    """2 nửa: Mỹ +140 TỶ xanh, Trung Quốc -135 TỶ đỏ, cờ to, cánh cụt đứng giữa kẹt hai bên."""
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W // 2, H), fill=(18, 92, 70))
    d.rectangle((W // 2, 0, W, H), fill=(150, 24, 20))
    for flag, cx in (("prop_vn_flag_usa", 480), ("prop_vn_flag_china", W - 480)):
        f = prop(flag, 190)
        shadow(im, f, (cx - f.width // 2, 90))
    d = ImageDraw.Draw(im)
    text(d, (480, 520), "+140 TỶ", F(ANTON, 250), (120, 255, 170), stroke=12)
    text(d, (W - 480, 520), "-135 TỶ", F(ANTON, 250), YEL, stroke=12)
    pill(d, W // 2, 760, "KIẾM TỪ MỸ, TRẢ CHO TRUNG QUỐC", F(BVP, 58), WHITE, INK, pad=(36, 18), r=24)
    ch = prop("pudgy_vn_young_learner_lavender", 250)
    shadow(im, ch, (W // 2 - ch.width // 2, H - ch.height - 4))
    brand(ImageDraw.Draw(im))
    im.convert("RGB").save(out / "2-soi-guong.jpg", quality=92)


def v3_vet_nut(out):
    """Mũi tên tăng trưởng mọc trên nền đá nứt: TĂNG 8% vàng, nhãn đỏ 5 VẾT NỨT, nhà khoa học cầm kính lúp nhìn người xem."""
    im = bg("set_vn_highway_construction", blur=6, dark=0.5)
    d = ImageDraw.Draw(im)
    gr = prop("prop_vn_cracked_growth", 500)
    shadow(im, gr, (70, H - gr.height - 110))
    d = ImageDraw.Draw(im)
    text(d, (1060, 330), "TĂNG 8%", F(ANTON, 300), YEL, stroke=14, anchor="mm")
    pill(d, 860, 620, "5 VẾT NỨT", F(BVP, 96), RED, WHITE, pad=(44, 22), r=26)
    ch = prop("pudgy_vn_tightrope_banker_grey", 540)
    shadow(im, ch, (W - ch.width - 150, H - ch.height - 30))
    brand(ImageDraw.Draw(im))
    im.convert("RGB").save(out / "3-tang-8-vet-nut.jpg", quality=92)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "out/kinhte-covers")
    out.mkdir(parents=True, exist_ok=True)
    for fn in (v1_bon_tren_nam, v2_soi_guong, v3_vet_nut):
        fn(out)
    print("xong", out)
