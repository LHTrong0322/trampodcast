import board_long as BL


def test_voice_lines_give_dialogue_its_own_voice():
    plan = {"hook": "Mở đầu.", "sections": [{"heading": "a", "narration": "Câu dẫn. 98 người tranh 1 ghế á? Câu sau."}],
            "outro": "Kết.", "voice_lines": {"98 người tranh 1 ghế á?": "gemini:Puck"}}
    lines = BL.spoken_lines(plan)
    voiced = [ln for ln in lines if ln.get("voice")]
    assert len(voiced) == 1 and voiced[0]["voice"] == "gemini:Puck"
    assert all("voice" not in ln for ln in lines if ln is not voiced[0])


def test_no_voice_lines_keeps_old_behaviour():
    plan = {"hook": "A.", "sections": [{"heading": "a", "narration": "B. C."}], "outro": "D."}
    assert all("voice" not in ln for ln in BL.spoken_lines(plan))
