#!/bin/bash
{ set +x; } 2>/dev/null # before anything: the PEM, the JWT and the token are never traced
# Approve the runs a bot's own push left `action_required`, as the Actions-only
# App `hpo-runs` (CI-1, #1276, #1283). The one copy of what tests.yml's three
# autofix jobs and merge-main.yml each carried inline (#5394).
#
#   tools/pr/approve_bot_runs.sh <approved-file>    stdin: `<branch> <sha>` per pushed head
#   tools/pr/approve_bot_runs.sh --self-test
#
# The environment: REPO, RUNS_PEM and RUNS_APPID (the App's secrets), and the
# runner's GITHUB_STEP_SUMMARY. For each head it waits up to 60 s for a held run
# AT THAT SHA -- GitHub creates them after the push -- and approves those alone.
# `<branch> <sha>` is appended to <approved-file> when one of them is the
# umbrella, `CI`: only a head missing there is owed a dispatch.
#
# FAIL-SOFT, ALWAYS EXIT 0: the push has already happened, and a red job says
# "no bot commit" (#523). Each thing that did not happen is a ::warning::, and
# the head then stays out of the file, so the caller dispatches.
#
# The callers run the copy of their base commit, never the pull request's. The
# App's mint and its revocation are app_mint.sh's.
set -uo pipefail

ACCEPT='Accept: application/vnd.github+json'
API=https://api.github.com
MINT_NAME=approve_bot_runs
die() { echo "::warning::$*; nothing approved (fail-soft)"; exit 0; }

held_at() { # <branch> <sha> -> `<id> <workflow name>` of each held run at that sha
  curl -fsS -G -H @"$PRIV/token.h" -H "$ACCEPT" "$API/repos/$REPO/actions/runs" \
    --data-urlencode "branch=$1" -d status=action_required -d per_page=100 \
    | python3 -I -c 'import sys,json
for r in json.load(sys.stdin).get("workflow_runs", []):
    if r["head_sha"] == sys.argv[1]:
        print(r["id"], r["name"])' "$2"
}

main() { # <approved-file>
  local branch sha held id name waited approved=0 listed into=$1
  case $into in /*) ;; *) into=$PWD/$into ;; esac
  [ -n "${RUNS_PEM:-}" ] && [ -n "${RUNS_APPID:-}" ] || {
    echo "::notice::HPO_RUNS_PEM or HPO_RUNS_APPID is not set; leaving action_required runs for a human (fail-soft)"; exit 0; }
  umask 077
  HPO_IDENTITY_DIR=$(mktemp -d) || die "no private directory"
  # the mint's own trap would leave the key file: this one removes both
  MINT_TRAP=caller MINT_ID=hpo-runs
  trap 'mint_cleanup; rm -rf "$HPO_IDENTITY_DIR"' EXIT
  trap 'exit 130' INT TERM HUP
  cd "${HPO_IDENTITY_DIR:?}" || die "no private directory"
  printf '%s\n' "$RUNS_PEM" > "${HPO_IDENTITY_DIR:?}/hpo-runs.pem"
  printf '%s\n' "$RUNS_APPID" > "${HPO_IDENTITY_DIR:?}/hpo-runs.appid.txt"
  mint_identity
  mint_token "$REPO"
  while read -r branch sha _; do
    [ -n "$sha" ] || continue
    waited=0
    while :; do
      listed=1; held=$(held_at "$branch" "$sha") || listed=0
      [ -z "$held" ] && [ "$waited" -lt "${APPROVE_WAIT_S:-60}" ] || break
      sleep 5; waited=$((waited + 5))
    done
    [ "$listed" = 1 ] || echo "::warning::listing the held runs on $branch failed (fail-soft)"
    [ -n "$held" ] || { echo "::notice::no action_required run at $sha on $branch within ${waited}s of the push"; continue; }
    while read -r id name; do
      if curl -fsS -X POST -H @"$PRIV/token.h" -H "$ACCEPT" "$API/repos/$REPO/actions/runs/$id/approve" > /dev/null; then
        approved=$((approved + 1)); echo "approved run $id ($name) on $branch"
        [ "$name" != CI ] || echo "$branch $sha" >> "$into"
      else
        echo "::warning::approving run $id ($name) on $branch was refused; it stays action_required (fail-soft)"
      fi
    done <<< "$held"
  done
  echo "$approved held run(s) approved by the Actions-only App" | tee -a "$GITHUB_STEP_SUMMARY"
}

self_test() {
  local w n=0 bad=0 self
  self=$(cd "$(dirname "$0")" && pwd)/$(basename "$0"); w=$(mktemp -d); mkdir "$w/bin" "$w/tmp"
  ck() { n=$((n + 1)); if [ "$2" = "$3" ]; then echo "  ok   $1"; else bad=$((bad + 1)); echo "  FAIL $1: got '$2', want '$3'"; fi; }
  openssl genrsa -out "$w/key.pem" 2048 2> /dev/null
  # GitHub, as far as this tool meets it: each call is logged, and an address, a method or a query it does not know is a 404
  cat > "$w/bin/curl" <<'STUB'
#!/usr/bin/env -S python3 -I
import base64, json, os, sys, time
w, a = os.environ["STUB"], sys.argv[1:]
url = next(x for x in a if x.startswith("https://"))
method = a[a.index("-X") + 1] if "-X" in a else "GET"
head = open(a[a.index("-H") + 1][1:]).read().split()
q = sorted(a[i + 1] for i, x in enumerate(a) if x in ("-d", "--data-urlencode"))
open(w + "/calls", "a").write(f"{method} {url} {' '.join(q)}\n")
open(w + "/dirs", "a").write(os.getcwd() + "\n")
api, token = "https://api.github.com", head[2]
def jwt_ok():
    c = json.loads(base64.urlsafe_b64decode(token.split(".")[1] + "=="))
    return c["iss"] == "77" and 0 < c["exp"] - time.time() <= 600 and c["iat"] <= time.time()
if (method, url) == ("GET", f"{api}/repos/o/r/installation") and jwt_ok(): print('{"id": 5}')
elif (method, url) == ("POST", f"{api}/app/installations/5/access_tokens") and jwt_ok() and "nomint" not in os.environ["ARM"]:
    print('{"token": "tok"}')
elif token != "tok": sys.exit(22)
elif (method, url) == ("DELETE", f"{api}/installation/token"): pass
elif (method, url) == ("GET", f"{api}/repos/o/r/actions/runs") and q[1:] == ["per_page=100", "status=action_required"]:
    if "nolist" in os.environ["ARM"]: sys.exit(22)
    seen = open(w + "/calls").read().count(f"GET {url}")
    runs = [dict(id=1, name="CI", head_sha="new"), dict(id=2, name="PR contract", head_sha="new"), dict(id=3, name="CI", head_sha="old")]
    late = "late" in os.environ["ARM"] and seen == 1
    print(json.dumps({"workflow_runs": [] if late or q[0] != "branch=fix/a&b" else runs}))
elif method == "POST" and url in (f"{api}/repos/o/r/actions/runs/1/approve", f"{api}/repos/o/r/actions/runs/2/approve"):
    sys.exit(22 if "refused" in os.environ["ARM"] and "/1/" in url else 0)
else: sys.exit(22)
STUB
  printf '#!/bin/sh\n' > "$w/bin/sleep"; chmod +x "$w"/bin/*
  run() { # <arm> <pushed line>... -> out, rc; the files approved and calls
    local arm=$1; shift
    : > "$w/approved"; : > "$w/calls"; : > "$w/dirs"; rc=0
    out=$(printf '%s\n' "$@" | env STUB="$w" ARM="$arm" PATH="$w/bin:$PATH" TMPDIR="$w/${TMP-tmp}" REPO=o/r RUNS_APPID="${APPID-77}" \
      RUNS_PEM="${PEM-$(cat "$w/key.pem")}" GITHUB_STEP_SUMMARY="$w/summary" APPROVE_WAIT_S=10 bash "$self" "${INTO-$w/approved}" 2>&1) || rc=$?
  }
  posts() { grep -oE 'runs/[0-9]+/approve' "$w/calls" | tr -dc '0-9\n' | paste -sd, -; }
  run plain 'fix/a&b new 7 main'
  ck "the held runs at the pushed head are approved, and no other head's" "$rc $(posts)" "0 1,2"
  ck "an approved CI run puts the head in the file" "$(cat "$w/approved")" "fix/a&b new"
  ck "the token is revoked" "$(grep -c '^DELETE ' "$w/calls")" 1
  ck "no key, JWT or token file is left" "$(find "$w/tmp" -type f | wc -l | tr -d ' ')" 0
  ck "and none of them is printed" "$(grep -cE 'tok|PRIVATE|eyJ' <<< "$out")" 0
  ck "the count is on the summary" "$(tail -1 "$w/summary")" "2 held run(s) approved by the Actions-only App"
  mkdir "$w/start"; printf 'raise SystemExit(3)\n' > "$w/start/json.py"
  : > "$w/dirs"
  out=$(cd "$w/start" && export PYTHONPATH="$w/start" && run plain 'fix/a&b new'; echo "$rc $(posts)")
  ck "helper starts isolated" "$out $(grep -cF "$w/start" "$w/dirs") $(grep -c . "$w/dirs")" "0 1,2 0 6"
  : > "$w/start/list"
  (cd "$w/start" && INTO=list run plain 'fix/a&b new')
  ck "a file named from the start directory is written there" "$(cat "$w/start/list")" "fix/a&b new"
  run late 'fix/a&b new'; ck "a run GitHub lists late is waited for" "$rc $(posts)" "0 1,2"
  run plain 'fix/a&b gone' 'fix/a&b new'
  ck "a head with no held run is noticed, and the next head still served" "$(grep -c 'no action_required run at gone' <<< "$out") $(posts)" "1 1,2"
  run refused 'fix/a&b new'
  ck "a refused approval warns, and the head stays out of the file" "$rc $(grep -c 'approving run 1 (CI)' <<< "$out") $(wc -l < "$w/approved" | tr -d ' ')" "0 1 0"
  run nolist 'fix/a&b new'; ck "a listing that fails warns and approves nothing" "$rc $(grep -c '^::warning::listing' <<< "$out") $(posts)" "0 1 "
  run nomint 'fix/a&b new'; ck "a refused mint warns and approves nothing" "$rc $(grep -c '^::warning::minting' <<< "$out") $(posts)" "0 1 "
  PEM=nokey run plain 'fix/a&b new'; ck "a key that cannot sign warns and approves nothing" "$rc $(grep -c '^::warning::signing' <<< "$out") $(posts)" "0 1 "
  APPID='' run plain 'fix/a&b new'; ck "no secret is a notice and no call" "$rc $(grep -c '^::notice::HPO_RUNS' <<< "$out") $(wc -l < "$w/calls" | tr -d ' ')" "0 1 0"
  TMP=none run plain 'fix/a&b new'; ck "no private directory for the key warns and makes no call" "$rc $(grep -c '^::warning::no private directory' <<< "$out") $(wc -l < "$w/calls" | tr -d ' ')" "0 1 0"
  cp "$self" "$w/alone.sh"; self=$w/alone.sh run plain 'fix/a&b new'
  ck "without the mint beside it, it warns and makes no call" "$rc $(grep -c '^::warning::app_mint.sh' <<< "$out") $(wc -l < "$w/calls" | tr -d ' ')" "0 1 0"
  rc=0; bash "$self" --aprove > /dev/null 2>&1 || rc=$?
  ck "a mistyped flag is refused, not taken for a file" "$rc" 2
  rm -rf "${w:?}"
  echo "approve_bot_runs self-test: $n checks, $bad failed"
  [ "$bad" = 0 ]
}

case ${1:-} in
  --self-test) self_test ;;
  '' | -*) echo "usage: approve_bot_runs.sh <approved-file> | --self-test" >&2; exit 2 ;;
  *) # shellcheck source=tools/pr/app_mint.sh
    . "$(dirname "$0")/app_mint.sh" || die "app_mint.sh is not beside this script"
    main "$1" ;;
esac
