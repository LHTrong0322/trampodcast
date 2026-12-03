"""Thử nghiệm: Codex vẽ bản miệng mở và mắt nhắm cho 3 tư thế penguin."""
import os, sys, json, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "/Users/panda/Desktop/trampodcast-mascot")
import draw_cast as DC

OUT = Path(sys.argv[1])
KEEP = ("Edit the attached image. Keep EVERYTHING else pixel-identical: same character, same pose, same arms, same "
        "outfit, same colors, same line style, same position, same size and framing in the canvas, plain flat white "
        "background. ")
WHAT = {"mouth": "ONLY change: the beak/mouth is wide open as if talking mid-word (you can see inside the mouth). Eyes unchanged.",
        "blink": "ONLY change: both eyes are closed in a relaxed blink (curved closed eyelid lines). If the character wears "
                 "sunglasses, keep the sunglasses and show the eyes closed behind them is not needed: instead lower the "
                 "sunglasses slightly is NOT allowed; just keep glasses and make the visible eye area show closed lids."}
jobs = []
for pose in sys.argv[2:]:
    # Smart Penguin đeo kính tráng gương: mắt nhắm không thấy, nên mặc định chỉ vẽ miệng mở (BLINK=1 để vẽ cả mắt nhắm)
    for kind, how in WHAT.items():
        if kind == "blink" and not os.environ.get("BLINK"):
            continue
        jobs.append({"id": f"penguin/{pose}_{kind}", "ref": Path(f"/Users/panda/Desktop/trampodcast-mascot/assets/mascot/{pose}.png"),
                     "dst": OUT / f"{pose}_{kind}.png", "size": "1024x1024", "prompt": KEEP + how})
logd = OUT / "logs"; logd.mkdir(parents=True, exist_ok=True)
t0 = time.time()
def run(j):
    ok = DC.codex_draw(j, logd)
    print(("OK " if ok else "LỖI ") + j["id"], f"{time.time()-t0:.0f}s", flush=True)
with ThreadPoolExecutor(3) as ex:
    list(ex.map(run, jobs))
