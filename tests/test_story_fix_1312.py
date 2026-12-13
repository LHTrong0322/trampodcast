"""Trọng 13/12: NVIDIA bản chính bị cổng chặn vì máy thay món thiếu bằng phông studio trống, chèn bảng trắng chỉ có số
vào đoạn mở đầu, thiếu logo NVDA, câu nhắc Jensen mà hình là mascot. Các test này chặn lỗi quay lại."""
import os

import story as S
import story_bot as SB
import story_review as RV


def test_phong_thieu_khong_ve_studio(monkeypatch):
    monkeypatch.setenv("KIT_ART_STYLE", "vector")
    kit = S.load_kit()
    got = [SB._fallback_set(kit, n) for n in ("set_dennys_diner", "office_v", "zzz_khong_co", "zzz_khong_co_2")]
    assert "studio" not in got
    assert got[0] == "set_dennys_diner" or "diner" in got[0] or "dennys" in got[0]
    assert got[2] != got[3]   # xoay vòng, không dồn về 1 phông


def test_phong_thay_the_khong_lay_canh_sap(monkeypatch):
    monkeypatch.setenv("KIT_ART_STYLE", "vector")
    kit = S.load_kit()
    for n in ("set_exchange_red", "set_exchange_modern", "zzz"):
        assert not SB._toks(SB._fallback_set(kit, n)) & SB._FB_GLOOM


def test_mo_dau_so_thieu_thanh_nhan_khong_phai_bang_trang():
    st = {"lines": [{"text": "Đây là 33 năm của Nvidia trong 10 phút.",
                     "shots": [{"kind": "scene", "set": "set_dennys_diner", "things": [{"id": "pudgy_v_jensen_jacket"}]}]}]}
    SB.ensure_numbers(st, as_label=True)
    shots = st["lines"][0]["shots"]
    assert len(shots) == 1 and shots[0]["kind"] == "scene"
    assert "33" in " ".join(lb["text"] for lb in shots[0]["labels"])
    st2 = {"lines": [{"text": "Đây là 33 năm của Nvidia trong 10 phút.",
                      "shots": [{"kind": "scene", "set": "set_dennys_diner", "things": [{"id": "pudgy_v_jensen_jacket"}]}]}]}
    SB.ensure_numbers(st2)   # ngoài đoạn mở đầu vẫn chèn bảng số như cũ
    assert any(sh["kind"] == "board" for sh in st2["lines"][0]["shots"])


def test_cau_nhac_nvidia_co_logo():
    st = {"lines": [{"text": "Nvidia là công ty đứng sau phần lớn chip AI.",
                     "shots": [{"kind": "scene", "set": "set_dennys_diner", "things": [{"id": "pudgy_v_jensen_jacket"}]}]}]}
    assert SB.ensure_logos(st) == 1
    assert any(t["id"] == "logo/NVDA" for t in st["lines"][0]["shots"][0]["things"])
    assert SB.ensure_logos(st) == 0   # đã có thì không gắn thêm


def test_cau_nhac_jensen_thay_mascot():
    st = {"lines": [{"text": "Tên ông là Jensen Huang.",
                     "shots": [{"kind": "scene", "set": "set_dennys_diner", "things": [{"id": "penguin/wave", "x": 0.5}]}]}]}
    assert SB.ensure_people(st) == 1
    sc = st["lines"][0]["shots"][0]
    assert sc["things"][0]["id"].startswith("pudgy_v_jensen")
    assert any("Jensen Huang" in lb["text"] for lb in sc["labels"])
    st2 = {"lines": [{"text": "Tên ông là Jensen Huang.",
                      "shots": [{"kind": "scene", "things": [{"id": "pudgy_v_nv_ceo_stage"}]}]}]}
    assert SB.ensure_people(st2) == 0   # đã có Jensen (dáng khác) thì giữ nguyên


def test_cu_intro_che_khong_cham():
    assert RV._fixed({"kind": "scene", "_intro": True})
    assert not RV._fixed({"kind": "scene"})
