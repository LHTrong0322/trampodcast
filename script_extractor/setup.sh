#!/bin/bash
# Cài môi trường riêng cho Script Extractor (không đụng Python của máy).
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
UV="$(command -v uv || echo "$HOME/Library/Python/3.9/bin/uv")"
if [ ! -x "$UV" ]; then python3 -m pip install --user -q uv; UV="$HOME/Library/Python/3.9/bin/uv"; fi
"$UV" python install 3.12
[ -x "$DIR/.venv/bin/python" ] || "$UV" venv --python 3.12 "$DIR/.venv"
"$UV" pip install --python "$DIR/.venv/bin/python" -r "$DIR/requirements.txt"
mkdir -p "$DIR"/{cache,temp,logs,models,analysis,rewritten_scripts} "$DIR"/transcripts/{youtube,tiktok,instagram,facebook,local,other}
echo "Xong. Thử: $DIR/se get https://www.youtube.com/watch?v=jNQXAC9IVRw"
