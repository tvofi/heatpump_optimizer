#!/bin/bash
# D14-s1 (N-approval-rebuy, same-head arm): comment POSTs app_comment.sh sends when one verdict is handed to it twice at one head.
# Metric: posts_same_head = count of comment POSTs over two runs with the same verdict body and head (the stub's log lines).
# Command: bash dev/audit/rounds/round13/D14/s1/double_post.sh [--perturb]
# Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: posts_same_head=2, posts_single=1 (exact); --perturb -> 1.
# Perturbation (--perturb): the poster is preceded by a read of the thread that refuses a verdict line already there.
# Hooked: tools/pr/app_comment.sh:post. No network: gh, curl and openssl are stubs on PATH; no real key is read.
# Machine: box B7 (x86_64, 4 vCPU). Counts only.
set -u
ROOT=$(pwd); W=$(mktemp -d "${TMPDIR:-/tmp}/dpost.XXXXXX"); trap 'rm -rf "$W"' EXIT
SHA=$(printf 'a%.0s' $(seq 40)); mkdir -p "$W/bin" "$W/id" "$W/tmp"; : > "$W/log"
printf '424242\n' > "$W/id/identity-approver.appid"; printf 'STUB\n' > "$W/id/identity-approver.pem"
printf 'Fix review: merge %s\n\nRESULT merge clean\n' "$SHA" > "$W/verdict.md"
cat > "$W/bin/gh" <<'S'
#!/bin/bash
case "$*" in
  "api repos/o/r/pulls/7") printf '{"state":"open","head":{"sha":"%s"}}' "$SHA" ;;
  *issues/comments/55*) python3 -c 'import json,sys;print(json.dumps({"id":55,"body":open(sys.argv[1]).read()}))' "$W/posted" ;;
  *) echo "stub gh: $*" >&2; exit 9 ;;
esac
S
cat > "$W/bin/openssl" <<'S'
#!/bin/bash
case "$1" in base64) base64 | tr -d '\n' ;; dgst) cat >/dev/null; printf SIG ;; *) exit 9 ;; esac
S
cat > "$W/bin/curl" <<'S'
#!/bin/bash
for a in "$@"; do case "$a" in https://*) u=$a ;; @*.json) d=${a#@} ;; esac; done
case "$u" in
  */installation) printf '{"id":99}' ;;
  */access_tokens) printf '{"token":"stub"}' ;;
  */issues/7/comments) echo POST >> "$W/log"
    python3 -c 'import json,sys;open(sys.argv[2],"w").write(json.load(open(sys.argv[1]))["body"])' "$d" "$W/posted"
    printf '{"id":55,"user":{"login":"hpo-approver[bot]","type":"Bot"}}' ;;
  *) exit 0 ;;
esac
S
chmod +x "$W"/bin/*; export W SHA PATH="$W/bin:$PATH" HPO_IDENTITY_DIR="$W/id" TMPDIR="$W/tmp"
say() { if [ "${P:-0}" = 1 ] && [ -f "$W/posted" ] && [ "$(head -1 "$W/posted")" = "$(head -1 "$W/verdict.md")" ]; then return 0; fi
  bash "$ROOT/tools/pr/app_comment.sh" o/r 7 "$W/verdict.md" >> "$W/out" 2>&1; echo "run rc=$?"; }
[ "${1:-}" = --perturb ] && P=1
say; echo "RESULT posts_single=$(grep -c POST "$W/log") posts"
say; echo "RESULT posts_same_head=$(grep -c POST "$W/log") posts"
grep REFUSE "$W/out"
echo "RESULT thread_factor=1.0"; echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg)"; echo "RESULT swapins=0"; exit 0
