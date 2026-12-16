#!/usr/bin/env bash
# Hook PreToolUse (Bash) của Claude Code cho dự án IDS.
#  1. Chặn `git push` trừ khi lệnh có tiền tố IDS_PUSH_APPROVED=1 (chỉ dùng sau khi người dùng đồng ý trong chat).
#  2. Khi `git commit`: nhắc nếu STATUS.md chưa được stage, và nếu RESULTS.md lệch CSV gốc.
# Đọc JSON từ stdin, trả JSON theo định dạng hook của Claude Code.
set -uo pipefail

raw=$(jq -r '.tool_input.command // ""')
proj="${CLAUDE_PROJECT_DIR:-$(pwd)}"
# Bỏ phần chữ không phải lệnh trước khi so khớp: thân heredoc (<<'EOF' ... EOF) và chuỗi trong ngoặc,
# để thông điệp commit có chữ "git push" không bị chặn nhầm.
cmd=$(perl -0pe 's/<<-?\s*([\x27"]?)(\w+)\1[^\n]*\n.*?^\2[ \t]*$//gsm; s/"(?:\\.|[^"\\])*"//g; s/\x27[^\x27]*\x27//g' <<<"$raw")

if grep -Eq '(^|[;&|(]|[[:space:]])git([[:space:]]+-C[[:space:]]+[^[:space:]]+)?[[:space:]]+push([[:space:]]|$)' <<<"$cmd"; then
  if grep -Eq '(^|[;&|[:space:]])IDS_PUSH_APPROVED=1[[:space:]]+git' <<<"$cmd"; then
    exit 0
  fi
  jq -n '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny",
    permissionDecisionReason: "Dự án quy định phải HỎI người dùng trước khi push. Hãy hỏi; chỉ khi người dùng đồng ý rõ ràng mới chạy lại với tiền tố IDS_PUSH_APPROVED=1 git push ..."}}'
  exit 0
fi

if grep -Eq '(^|[;&|(]|[[:space:]])git([[:space:]]+-C[[:space:]]+[^[:space:]]+)?[[:space:]]+commit([[:space:]]|$)' <<<"$cmd"; then
  msgs=()
  staged=$(git -C "$proj" diff --cached --name-only 2>/dev/null)
  # Bỏ qua nếu: đã stage, hoặc cùng lệnh có `git add ... STATUS.md` / `git add -A|.`, hoặc `git commit -a`
  if ! grep -qx 'STATUS.md' <<<"$staged" \
     && ! grep -Eq 'git[[:space:]]+add[^|;&]*([[:space:]]STATUS\.md|[[:space:]]-A|--all|[[:space:]]\.([[:space:]]|$))' <<<"$cmd" \
     && ! grep -Eq 'commit[^|;&]*[[:space:]]-[a-zA-Z]*a' <<<"$cmd"; then
    msgs+=("STATUS.md chưa được stage trong commit này. Nếu vừa xong một bước, hãy cập nhật STATUS.md (đang làm / tiếp theo / vướng mắc) rồi git add STATUS.md.")
  fi
  if grep -qx 'RESULTS.md' <<<"$staged" && [[ -x "$proj/.venv/bin/python" ]]; then
    if ! out=$("$proj/.venv/bin/python" "$proj/scripts/results_md.py" --check 2>&1); then
      msgs+=("RESULTS.md chưa khớp CSV gốc: $out")
    fi
  fi
  if ((${#msgs[@]})); then
    printf '%s\n' "${msgs[@]}" | jq -Rs '{hookSpecificOutput: {hookEventName: "PreToolUse", additionalContext: ("Nhắc từ hook dự án:\n" + .)}}'
  fi
fi
exit 0
