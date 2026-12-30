"""Short cắt sẵn lấy từ Artifacts (plan có "artifact" + "file") phải ra đúng file của Short đó, không phải file mp4 đầu tiên."""
from pathlib import Path

import social_post as SP


def test_artifact_with_file_picks_named_short(tmp_path, monkeypatch):
    monkeypatch.setenv("GITHUB_REPOSITORY", "x/y")

    def fake_run(cmd, check):
        d = Path(cmd[cmd.index("-D") + 1])
        for n in ("a-01-x-9x16.mp4", "a-02-y-9x16.mp4"):
            (d / n).write_bytes(b"0")

    monkeypatch.setattr(SP.subprocess, "run", fake_run)
    rel = SP.fetch_release("t", tmp_path, {"run_id": 1, "name": "short-cut-t"}, None, "a-02-y-9x16.mp4")
    assert rel["long"] is None and rel["short1"].name == "a-02-y-9x16.mp4"
