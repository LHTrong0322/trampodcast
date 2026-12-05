#!/usr/bin/env bash
# Trọng 04/12 (05/12 thêm phông mới + nhật ký phông đã dùng): món mới máy vẽ trong lúc dựng (draw_kit.draw_new) và logo mới tải được lưu về nhánh main,
# để video sau dùng lại, không vẽ lại. Gộp vào bản main MỚI NHẤT (không ghi đè món người khác vừa thêm).
# Không có món mới thì không làm gì. Lỗi ở đây không làm hỏng video (workflow gọi với "|| true").
set -u
if git diff --quiet -- assets/kit/kit.json assets/kit/usage.json && [ -z "$(git ls-files --others --exclude-standard assets/kit/props assets/kit/sets assets/kit/sets_wide assets/kit/usage.json assets/logos)" ]; then
  echo "Không có món mới vẽ thêm"
  exit 0
fi
W="${RUNNER_TEMP:-/tmp}/kitmain"
rm -rf "$W"
git fetch -q origin main && git worktree add -q --detach "$W" origin/main || exit 0
python draw_kit.py --sync "$W"
cd "$W"
git add assets/kit assets/logos
if git diff --cached --quiet; then echo "Bản main đã đủ món"; exit 0; fi
git -c user.name="tram-podcast-bot" -c user.email="bot@users.noreply.github.com" \
  commit -q -m "Bộ đồ nghề: thêm món máy vẽ khi dựng video"
for i in 1 2 3; do
  git push -q origin HEAD:main && { echo "Đã lưu món mới vào main"; exit 0; }
  git fetch -q origin main && git rebase -q origin/main || exit 0
done
