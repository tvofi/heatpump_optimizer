#!/bin/bash
# r11_fold_refusal_domain.sh [--base] — R11-CARRY-FOLD-REFUSAL carry 1's input domain: a generated corpus of
# BLOCKED.md refusal lines (8 prefixes x 5 suffixes x 3 kinds x 4 leads = 480). Each is read with no kept body by
# `cloud_relay.sh stop-kinds`, the carry-fold arm's reader. Prints `corpus N, read CARRY-LANDED alone: M` and the lines
# read. The widened reader accepts leading whitespace and nothing else, so M counts 5 whitespace prefixes x 3 whitespace
# suffixes. --base reads the same corpus with the column-0 sed the arm ran before (the null control).
set -uo pipefail
ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel) || exit 2; R=$ROOT/tools/audit/seat/cloud_relay.sh
# shellcheck source=../../../tests/throwaway_git.sh
. "$ROOT/tests/throwaway_git.sh"
W=$(mktemp -d) || exit 2; trap 'rm -rf "$W"' EXIT
throwaway_git_init "$W/o.git" -q --bare; cd "$W/o.git" || exit 2
mk() { printf '%s\n' "$1" | git hash-object -w --stdin | { read -r b; printf '100644 blob %s\tBLOCKED.md\n' "$b"; } | git mktree \
  | xargs git -c user.name=t -c user.email=t@t commit-tree -m x; }
n=0; m=0; read_lines=""
for pre in "" " " "    " $'\t' $'  \t' "> " "- " "x "; do for suf in "" " " $'\t' "." " (exit 4)"; do
  for kind in CARRY-LANDED carry-landed "CARRY-LANDED BODY-LINT"; do
    for lead in "body_push: REFUSED " "body_push:  REFUSED " "body_push REFUSED " "cloud_relay: REFUSED "; do
      line="$pre$lead$kind$suf"; n=$((n + 1))
      if [ "${1:-}" = --base ]; then
        k=$(printf '%s\n' "$line" | sed -n 's/^body_push: REFUSED \([A-Z-]*\)[[:space:]]*$/\1/p' | sort -u | tr '\n' ' ')
      else
        k=$(bash "$R" stop-kinds "$(mk "$(printf 'Question: none\n%s' "$line")")" "" 2>/dev/null)
      fi
      [ "$k" != "CARRY-LANDED " ] || { m=$((m + 1)); read_lines+="$(printf '%q' "$line")"$'\n'; }
    done; done; done; done
echo "corpus $n, read CARRY-LANDED alone: $m"; printf '%s' "$read_lines"
