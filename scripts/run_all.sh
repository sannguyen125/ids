#!/usr/bin/env bash
# Chạy lại toàn bộ 01 → 07 từ đầu (≈ 2,5 giờ), dừng ngay khi một bước lỗi.
# Dùng trong tmux:  scripts/run_tmux.sh all scripts/run_all.sh   → log ở logs/all.log
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python

for s in 01_prepare 02_shift 03_baseline 03b_baseline_report 04_errors \
         05_improve 05b_improve_report 06_adapt 07_overview; do
  echo "=== BƯỚC $s | $(date '+%F %T')"
  $PY "src/$s.py"
done
$PY scripts/results_md.py --write
echo "=== XONG TOÀN BỘ | $(date '+%F %T')"
