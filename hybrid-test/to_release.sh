#!/usr/bin/env bash
# Tải video thử lên bản phát hành thử (prerelease) $TEST_TAG, kèm ảnh tổng hợp khung hình để xem nhanh.
# Không đụng bản phát hành video thật nào.
set -euo pipefail
tag="${TEST_TAG:-style-test-1412}"
gh release view "$tag" > /dev/null 2>&1 || gh release create "$tag" --prerelease --title "Thử phong cách dựng 60 giây NVDA" \
  --notes "Video thử nội bộ, không đăng. So sánh lượt 9, bản thử 1 (con rối 2D), bản thử 2 (Blender 2.5D + Manim)."
for f in "$@"; do
  base="$(basename "$f" .mp4)"
  sheet="$(dirname "$f")/${base}-sheet.jpg"
  ffmpeg -y -loglevel error -i "$f" -vf "fps=${SHEET_FPS:-1/3},scale=480:-1,tile=${SHEET_TILE:-4x5}" -frames:v 1 "$sheet" || true
  gh release upload "$tag" "$f" --clobber
  [ -f "$sheet" ] && gh release upload "$tag" "$sheet" --clobber || true
done
