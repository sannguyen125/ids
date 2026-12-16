#!/usr/bin/env bash
# Chạy một lệnh dài trong phiên tmux riêng, ghi log vào logs/<tên>.log.
# Dùng:  scripts/run_tmux.sh <tên-phiên> <lệnh...>
# Ví dụ: scripts/run_tmux.sh baseline .venv/bin/python src/03_baseline.py
# Xem:   tmux attach -t <tên-phiên>   (thoát xem: Ctrl-b rồi d)   ·   tail -f logs/<tên>.log
set -euo pipefail
cd "$(dirname "$0")/.."

name="${1:?Thiếu tên phiên}"; shift
[[ $# -gt 0 ]] || { echo "Thiếu lệnh cần chạy" >&2; exit 1; }
if tmux has-session -t "$name" 2>/dev/null; then
  echo "Phiên tmux '$name' đang tồn tại. Xem: tmux attach -t $name" >&2; exit 1
fi

mkdir -p logs
log="logs/$name.log"
# Cảnh báo nếu code chưa commit (kết quả sẽ không truy được về commit)
if [[ -n "$(git status --porcelain -- src scripts)" ]]; then
  echo "CẢNH BÁO: src/ hoặc scripts/ có thay đổi chưa commit → meta sẽ ghi dirty=true" >&2
fi

cmd=$(printf '%q ' "$@")
{
  echo "=== $(date '+%F %T') | commit $(git rev-parse --short HEAD) | lệnh: $cmd"
  nvidia-smi --query-gpu=name,memory.used,memory.total,utilization.gpu --format=csv,noheader
} > "$log"

# PYTHONUNBUFFERED để log hiện ngay; ghi mã thoát ở cuối log
tmux new-session -d -s "$name" \
  "export PYTHONUNBUFFERED=1; ( time $cmd ) >> '$log' 2>&1; echo \"=== KẾT THÚC \$(date '+%F %T') | mã thoát \$?\" >> '$log'"
echo "Đã chạy trong tmux '$name'. Log: $log"
