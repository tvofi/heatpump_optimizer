#!/bin/bash
{ set +x; } 2>/dev/null # before anything: a caller's `bash -x` would trace the JWT
# Post one fix-review verdict on a pull request as the App `hpo-approver`, and
# read it back byte-identical -- the verdict identity of decision 0013, which
# amends 0011's "verdicts are `tvofi`".
#
#   tools/pr/app_comment.sh [--dry-run] <owner/repo> <pr> <verdict.md>
#   tools/pr/app_comment.sh --self-test
#
# WHY THIS EXISTS. The owner ruled on 2026-09-24 that verdicts come from the
# approver identity, not from `tvofi`. Seats hold no App credential (0011), so
# the reviewer seat hands its verdict text to the orchestrator, who runs this.
# `tools/pr/app_approve.sh` then accepts only a verdict whose author is the
# approver App, so a verdict posted any other way is not one it will act on.
# A verdict never posts as the AUTHOR App (#1233's defect): this reads only the
# approver's key files, and refuses a post that reads back as anyone else.
#
# IT REFUSES, AND POSTS NOTHING, UNLESS ALL OF THESE HOLD:
#   - the App id file holds digits only and the private key file exists
#     (fail closed, before any call);
#   - `tools/pr/gh_comment.py post --dry-run` accepts the body file:
#     not absent, empty, over GitHub's cap, a bare path (`-f body=@FILE`), or
#     directly in a root other seats write to (`comment-readback.md`);
#   - the body's first line is a verdict in `fix-review.md`'s grammar:
#     exactly `Fix review: merge <40-hex>`, or `Fix review: blocked <40-hex>
#     <class>: <why>`. This is a verdict poster, not a general App voice;
#   - a `blocked` verdict's class is a word the wave script teaches
#     (`policy_lint.mjs --verdict-class`; an alias is refused, naming its taught
#     word), unless HPO_VERDICT_RELAYED=1: bus.sh posts after the seat has gone;
#   - the pull request is open, and for a `merge` verdict its live head is
#     the verdict's SHA or a head the verdict carries to -- read before the
#     mint and again just before the POST (`fix-review.md` step 12). A carry is
#     `app_approve.sh --carry <verdict sha> <live head>` answering `CARRY: yes`
#     against `origin`'s main and the pull request's head fetched into this
#     checkout, the one carry rule `app_approve.sh` and `merge_train.py` read
#     (P264); the posted body then gains one last line, `carry: <verdict sha>
#     -> <live head>, app_approve.sh --carry: yes`, printed here too. A
#     `blocked` verdict may name a head that moved (`head-moved: measured
#     <sha>, head is <other>`), so it is not held to the live head.
#
# AFTER THE POST it refuses (exit non-zero) unless the created comment's user
# is `hpo-approver[bot]` of type `Bot`, and unless `gh_comment.py verify`
# reads the comment back off the API byte-identical to the file. A post whose
# read-back fails is left on the record and the refusal names its id; nothing
# here deletes a comment.
#
# THE SECRETS are `app_approve.sh`'s: `$HPO_IDENTITY_DIR/identity-approver.appid`
# and `identity-approver.pem` (default directory `~/.zcode`). The JWT and the
# installation token live only as curl header files in a mode-700 mktemp
# directory, never on a command line and never printed; an EXIT trap revokes
# the token and removes the directory on every path. Reads go through `gh` as
# whatever GH_TOKEN the caller set; only the App calls carry the JWT or token.
#
# --dry-run runs every refusal, then stops before signing or minting anything.
set -uo pipefail

API=https://api.github.com
ACCEPT='Accept: application/vnd.github+json'
APP_LOGIN='hpo-approver[bot]'
_root="$(cd "$(dirname -- "$0")/../.." && pwd)"
if [ -f "$_root/.claude/workflows/gh_comment.py" ]; then
  GH_COMMENT="$_root/.claude/workflows/gh_comment.py"
else
  GH_COMMENT="$_root/tools/pr/gh_comment.py"
fi
die() { printf 'app_comment: REFUSE: %s\n' "$*" >&2; exit 1; }

check_pr() { # repo pr [sha] -> refuses unless open (and, given a sha, at it or a head it carries to); sets CARRIED
  local js info state head why
  CARRIED=""
  js=$(gh api "repos/$1/pulls/$2") || die "could not read pull request #$2 on $1"
  info=$(printf '%s' "$js" | python3 -c 'import sys,json
d=json.load(sys.stdin); print(d["state"], d["head"]["sha"])') \
    || die "pull request #$2's JSON has no state or head"
  read -r state head <<<"$info"
  [ "$state" = "open" ] || die "pull request #$2 is $state; a verdict posts only on an open one"
  [ -z "${3:-}" ] || [ "$head" = "$3" ] && return 0
  [[ $head =~ ^[0-9a-f]{40}$ ]] || die "head moved: the merge verdict names $3, and the live head of #$2 reads as '$head'"
  git fetch -q --no-tags origin "+refs/heads/main:refs/hpo-comment-carry/main" "+refs/pull/$2/head:refs/hpo-comment-carry/head" 2>/dev/null \
    || die "head moved: the merge verdict names $3, the live head of #$2 is $head, and fetching main and the head to test a carry failed"
  [ "$(git rev-parse refs/hpo-comment-carry/head)" = "$head" ] \
    || die "head moved: the merge verdict names $3, the live head of #$2 is $head, and the fetched head is not it"
  why=$(bash "$_root/tools/pr/app_approve.sh" --carry "$3" "$head" refs/hpo-comment-carry/main 2>&1) \
    && [[ $why == "CARRY: yes "* ]] \
    || die "head moved: the merge verdict names $3, the live head of #$2 is $head, and it does not carry: ${why#CARRY: no }"
  CARRIED=$head
}

cleanup() {
  if [ -s "$PRIV/token.h" ]; then
    curl -fsS -X DELETE -H @"$PRIV/token.h" -H "$ACCEPT" "$API/installation/token" >/dev/null 2>&1 \
      || printf 'app_comment: warning: revoking the installation token failed; it expires within the hour\n' >&2
  fi
  rm -rf "$PRIV"
}

post() {
  local dry=0
  [ "${1:-}" = "--dry-run" ] && { dry=1; shift; }
  [ $# -eq 3 ] || die "usage: app_comment.sh [--dry-run] <owner/repo> <pr> <verdict.md>"
  local repo=$1 pr=$2 body=$3
  [[ $repo =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || die "repo '$repo' is not owner/repo"
  [[ $pr =~ ^[0-9]+$ ]] || die "pull request '$pr' is not a number"
  local idir="${HPO_IDENTITY_DIR:-$HOME/.zcode}"
  local appid_f="$idir/identity-approver.appid" key="$idir/identity-approver.pem"
  [ -s "$appid_f" ] || die "App id file missing or empty: $appid_f (fail closed)"
  [ -s "$key" ] || die "App private key missing or empty: $key (fail closed)"
  local appid; appid=$(cat "$appid_f")
  [[ $appid =~ ^[0-9]+$ ]] || die "App id file must hold digits only: $appid_f (fail closed)"

  python3 "$GH_COMMENT" post --dry-run --repo "$repo" --issue "$pr" --body-file "$body" >/dev/null \
    || die "gh_comment.py refused the body file $body (its REFUSED line above says why)"
  local first sha kind
  first=$(head -n 1 -- "$body")
  if [[ $first =~ ^Fix\ review:\ merge\ ([0-9a-f]{40})$ ]]; then kind=merge; sha=${BASH_REMATCH[1]}
  elif [[ $first =~ ^Fix\ review:\ blocked\ ([0-9a-f]{40})\ [a-z-]+:\ .+$ ]]; then kind=blocked; sha=${BASH_REMATCH[1]}
  else die "the first line is not a verdict ('Fix review: merge <40-hex>' or 'Fix review: blocked <40-hex> <class>: <why>'): '$first'"
  fi
  if [ "$kind" = blocked ] && [ "${HPO_VERDICT_RELAYED:-}" != 1 ]; then
    local cls why rc
    read -r _ _ _ _ cls _ <<<"$first"
    why=$(node "$_root/tools/policy/policy_lint.mjs" --verdict-class "${cls%:}" 2>&1); rc=$?
    case $rc in
      0) ;;
      1) die "${why##*$'\n'}" ;;
      *) die "policy_lint.mjs --verdict-class failed (rc $rc), so the class word '${cls%:}' is unchecked: ${why##*$'\n'}" ;;
    esac
  fi
  local want=""; [ "$kind" = merge ] && want=$sha
  check_pr "$repo" "$pr" "$want"

  if [ "$dry" = 1 ]; then
    printf 'app_comment: DRY-RUN: every refusal passed; would post the %s verdict for %s on #%s as %s; signed, minted and posted nothing\n' "$kind" "$sha" "$pr" "$APP_LOGIN"
    exit 0
  fi

  umask 077
  PRIV=$(mktemp -d "${TMPDIR:-/tmp}/app_comment.XXXXXX") || die "could not create a private directory"
  trap cleanup EXIT
  trap 'exit 130' INT TERM HUP
  chmod 700 "$PRIV"
  b64() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }
  local now h p s inst
  now=$(date +%s)
  h=$(printf '{"alg":"RS256","typ":"JWT"}' | b64)
  p=$(printf '{"iat":%d,"exp":%d,"iss":"%s"}' $((now - 60)) $((now + 540)) "$appid" | b64)
  s=$(printf '%s.%s' "$h" "$p" | openssl dgst -sha256 -sign "$key" -binary | b64) && [ -n "$s" ] \
    || die "signing the App JWT with $key failed"
  printf 'Authorization: Bearer %s.%s.%s\n' "$h" "$p" "$s" > "$PRIV/jwt.h"
  inst=$(curl -fsS -H @"$PRIV/jwt.h" -H "$ACCEPT" "$API/repos/$repo/installation" \
    | python3 -c 'import sys,json; print(int(json.load(sys.stdin)["id"]))') \
    || die "the App has no installation on $repo, or its JWT was refused"
  curl -fsS -X POST -H @"$PRIV/jwt.h" -H "$ACCEPT" "$API/app/installations/$inst/access_tokens" \
    | python3 -c 'import sys,json
t = json.load(sys.stdin)["token"]
open(sys.argv[1], "w").write("Authorization: Bearer %s\n" % t)' "$PRIV/token.h" && [ -s "$PRIV/token.h" ] \
    || die "minting the installation token failed"
  chmod 600 "$PRIV/token.h"

  check_pr "$repo" "$pr" "$want"
  if [ -n "$CARRIED" ]; then
    { cat -- "$body"; [ -z "$(tail -c 1 -- "$body")" ] || echo
      printf 'carry: %s -> %s, app_approve.sh --carry: yes\n' "$sha" "$CARRIED"; } > "$PRIV/body.md" \
      || die "could not write the carried body"
    body=$PRIV/body.md
    printf 'app_comment: CARRY %s -> %s: carry: %s -> %s, app_approve.sh --carry: yes\n' "$sha" "$CARRIED" "$sha" "$CARRIED"
  fi
  python3 -c 'import sys,json
json.dump({"body": open(sys.argv[1], encoding="utf-8").read()}, open(sys.argv[2], "w"))' "$body" "$PRIV/comment.json" \
    || die "could not write the comment payload"
  local resp cid
  resp=$(curl -fsS -X POST -H @"$PRIV/token.h" -H "$ACCEPT" "$API/repos/$repo/issues/$pr/comments" \
    --data-binary @"$PRIV/comment.json") || die "the comment POST was refused; nothing posted"
  cid=$(printf '%s' "$resp" | python3 -c 'import sys,json
d = json.load(sys.stdin); u = d.get("user") or {}
if u.get("login") != sys.argv[1] or u.get("type") != "Bot":
    sys.exit("app_comment: REFUSE: comment %s posted as %s (%s), not %s" % (d.get("id"), u.get("login"), u.get("type"), sys.argv[1]))
print(int(d["id"]))' "$APP_LOGIN") || exit 1
  printf 'app_comment: POSTED id=%s as %s on #%s\n' "$cid" "$APP_LOGIN" "$pr"
  python3 "$GH_COMMENT" verify --repo "$repo" --comment "$cid" --body-file "$body" \
    || die "comment $cid is on the record but did not read back byte-identical; it was not deleted"
}

if [ "${1:-}" != "--self-test" ]; then
  post "$@"
  exit $?
fi

# ---------------------------------------------------------------------------
# --self-test: `gh`, `curl` and `openssl` are stubs on PATH; no network, no key.
# `gh_comment.py` is the real one, so its refusals and its read-back run here.
SELF="$(cd "$(dirname -- "$0")" && pwd)/$(basename -- "$0")"
W=$(mktemp -d) || exit 2
trap 'rm -rf "$W"' EXIT
FAILS=0; N=0
st() { N=$((N + 1)); if [ "$1" = "$2" ]; then echo "ok   $3"; else echo "FAIL $3 (got '$1', want '$2')"; FAILS=$((FAILS + 1)); fi; }
SHA=1111111111111111111111111111111111111111
OTHER=2222222222222222222222222222222222222222
TOKEN=ghs_STUBTOKEN_must_never_print
JWTHEAD=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9
mkdir -p "$W/bin" "$W/id" "$W/authoronly"
printf '424242\n' > "$W/id/identity-approver.appid"
printf -- '-----BEGIN STUB KEY-----\nSTUBKEYMATERIAL\n-----END STUB KEY-----\n' > "$W/id/identity-approver.pem"
printf '424242\n' > "$W/authoronly/hpo-author.appid.txt"; cp "$W/id/identity-approver.pem" "$W/authoronly/hpo-author.pem"

cat > "$W/bin/gh" <<'STUB'
#!/bin/bash
printf 'gh %s\n' "$*" >> "$STUB/log"
case "$*" in
  "api repos/o/r/pulls/7")
    [ -f "$STUB/noread" ] && exit 1
    n=$(grep -c '^gh api repos/o/r/pulls/7$' "$STUB/log")
    if [ "$n" -gt 1 ] && [ -f "$STUB/pr2.json" ]; then cat "$STUB/pr2.json"; else cat "$STUB/pr.json"; fi ;;
  "api /repos/o/r/issues/comments/55")
    [ -f "$STUB/readback-off" ] && { python3 -c 'import sys,json; print(json.dumps({"id": 55, "body": open(sys.argv[1]).read() + "x"}))' "$STUB/posted.body"; exit 0; }
    python3 -c 'import sys,json; print(json.dumps({"id": 55, "body": open(sys.argv[1]).read()}))' "$STUB/posted.body" ;;
  *) exit 9 ;;
esac
STUB
cat > "$W/bin/openssl" <<'STUB'
#!/bin/bash
printf 'openssl %s\n' "$*" >> "$STUB/log"
case "$1" in
  base64) base64 | tr -d '\n' ;;
  dgst) [ -f "$STUB/nosign" ] && exit 1; [ -s "$4" ] || exit 1; cat >/dev/null; printf 'STUBSIGNATURE' ;;
  *) exit 9 ;;
esac
STUB
cat > "$W/bin/curl" <<'STUB'
#!/bin/bash
url=""; data=""; hdr=""
for a in "$@"; do
  case "$a" in https://*) url="$a" ;; @*.json) data="${a#@}" ;; @*.h) hdr="${a#@}" ;; esac
done
printf 'curl %s\n' "${url#https://api.github.com/}" >> "$STUB/log"
[ -f "$STUB/nomint" ] && [[ $url == */access_tokens ]] && exit 22
case "$url" in
  */repos/o/r/installation) [ -f "$STUB/noinstall" ] && exit 22; cp "$hdr" "$STUB/jwtcopy"; printf '{"id": 99}' ;;
  */app/installations/99/access_tokens) printf '{"token": "ghs_STUBTOKEN_must_never_print"}' ;;
  */installation/token) grep -q 'ghs_STUBTOKEN' "$hdr" || exit 22 ;;
  */repos/o/r/issues/7/comments)
    ls -l "$hdr" | cut -c1-10 > "$STUB/tokenmode"; cp "$hdr" "$STUB/tokencopy"
    python3 -c 'import sys,json; open(sys.argv[2], "w").write(json.load(open(sys.argv[1]))["body"])' "$data" "$STUB/posted.body"
    if [ -f "$STUB/refuse-post" ]; then echo "curl: (22) The requested URL returned error: 403" >&2; exit 22; fi
    login='hpo-approver[bot]'; [ -f "$STUB/as-author" ] && login='hpo-author[bot]'
    printf '{"id": 55, "user": {"login": "%s", "type": "Bot"}}' "$login" ;;
  *) exit 9 ;;
esac
STUB
cat > "$W/bin/mktemp" <<'STUB'
#!/bin/bash
d=$("$REAL_MKTEMP" "$@") || exit
case "$*" in *app_comment.*) [ -z "${BLOCK:-}" ] || mkdir "$d/$BLOCK" ;; esac # a directory where a file must go
echo "$d"
STUB
REAL_MKTEMP=$(command -v mktemp); export REAL_MKTEMP
chmod +x "$W/bin/gh" "$W/bin/openssl" "$W/bin/curl" "$W/bin/mktemp"
# Every run is from a throwaway repository whose `origin` is a local bare one,
# so a moved head's carry test (P264: app_approve.sh --carry, real) fetches
# and reads git for real and no case reaches the network.
. "$(dirname -- "$SELF")/../../tests/throwaway_git.sh" && throwaway_git_env
R="$W/repo"; throwaway_git_init "$W/origin.git" -q --bare && throwaway_git_init "$R" -q -b main
gr() { git -C "$R" "$@"; }
gr remote add origin "$W/origin.git"; seq 1 9 > "$R/a.txt"; gr add a.txt; gr commit -qm m0; gr push -q origin main
gr checkout -qb fix; sed -i.bak 's/^5$/five/' "$R/a.txt"; rm "$R/a.txt.bak"; gr commit -qam "fix: own"; CV=$(gr rev-parse HEAD)
mkdir -p "$R/tests/mutation_ledger/killed_by"; echo '{}' > "$R/tests/mutation_ledger/killed_by/a.json"; gr add -A
GIT_AUTHOR_EMAIL="41898282+github-actions[bot]@users.noreply.github.com" gr commit -qm "ci: pin killed mutants"; CPIN=$(gr rev-parse HEAD)
gr checkout -q --detach "$CV"; echo 10 >> "$R/a.txt"; gr commit -qam "fix: one more code line"; CCODE=$(gr rev-parse HEAD)

MERGE="Fix review: merge $SHA"
BLOCKED="Fix review: blocked $SHA head-moved: measured $SHA, head is $OTHER"
mkcase() { # name head first-line
  local d="$W/$1"; mkdir -p "$d/tmp" "$d/seat"; : > "$d/log"
  printf '{"state": "open", "head": {"sha": "%s"}}' "$2" > "$d/pr.json"
  printf '%s\nevidence: /private/tmp/x/review-%s\nRESULT merge clean\n' "$3" "$1" > "$d/seat/verdict.md"
}
run() { # name args... ; the last arg defaults to the case's own verdict file
  local d="$W/$1"; shift
  ( export STUB="$d" PATH="$W/bin:$PATH" TMPDIR="$d/tmp" HPO_IDENTITY_DIR="${IDDIR:-$W/id}"
    cd "$R" || exit 2
    if [ "${BASHX:-}" = 1 ]; then bash -x "$SELF" "$@"; else bash "$SELF" "$@"; fi > "$d/out" 2> "$d/err" )
  local rc=$?; echo "$rc" > "$d/rc"; return "$rc"
}
calls() { grep -c "^$2" "$W/$1/log"; }
leftover() { find "$W/$1/tmp" -mindepth 1 | wc -l | tr -d ' '; }
leaks() { cat "$W/$1/out" "$W/$1/err" | grep -c -e "$TOKEN" -e STUBKEYMATERIAL -e STUBSIGNATURE -e "$JWTHEAD"; }
refused() { # case substring [comment POSTs sent before the refusal]
  local d="$W/$1" got
  got="rc=$(cat "$d/rc") said=$(grep '^app_comment: REFUSE: ' "$d/err" | grep -cF -- "$2")"
  got="$got wrote=$(grep -cE -e '^curl .*/comments$|-X (POST|PATCH)' "$d/log")"
  st "$got" "rc=1 said=1 wrote=${3:-0}" "REFUSE ($1): $2"
}

mkcase ok "$SHA" "$MERGE"
run ok o/r 7 "$W/ok/seat/verdict.md"; st $? 0 "a merge verdict at the live head of an open pull request is posted"
st "$(calls ok 'curl repos/o/r/issues/7/comments')" 1 "with exactly one comment POST"
st "$(cmp -s "$W/ok/posted.body" "$W/ok/seat/verdict.md" && echo same)" same "whose body is the file, byte for byte"
st "$(grep -c "Bearer $TOKEN" "$W/ok/tokencopy")" 1 "the POST carried the installation token, from a header file"
st "$(cat "$W/ok/tokenmode")" "-rw-------" "and that header file was mode 600 while it existed"
st "$(calls ok 'gh api repos/o/r/pulls/7$')" 2 "the head was read twice: before the mint and again before the POST"
st "$(calls ok 'gh api /repos/o/r/issues/comments/55')" 1 "the comment was read back off the API"
st "$(grep -c '^READBACK id=55 .* identical=True' "$W/ok/out")" 1 "and gh_comment.py printed an identical read-back"
st "$(grep -c '^app_comment: POSTED id=55 as hpo-approver\[bot\]' "$W/ok/out")" 1 "naming the App it posted as"
st "$(calls ok 'curl installation/token')" 1 "the installation token is revoked on exit"
st "$(leftover ok)" 0 "the private directory is gone after a success"
st "$(leaks ok)" 0 "no token, JWT, key or signature text in stdout or stderr"
st "$(grep -c "$TOKEN" "$W/ok/tokencopy")" 1 "(null control: the leak grep does find the token where it really is)"

mkcase xtrace "$SHA" "$MERGE"
BASHX=1 run xtrace o/r 7 "$W/xtrace/seat/verdict.md"; st $? 0 "under bash -x the post still runs"
st "$(leaks xtrace)" 0 "and no token, JWT, key or signature text reaches the trace"
st "$(grep -c "$JWTHEAD" "$W/xtrace/jwtcopy")" 1 "(null control: a JWT was signed on that run)"

mkcase blocked "$OTHER" "$BLOCKED"
run blocked o/r 7 "$W/blocked/seat/verdict.md"; st $? 0 "a blocked head-moved verdict posts although its SHA is not the live head"
mkcase moved "$OTHER" "$MERGE"
run moved o/r 7 "$W/moved/seat/verdict.md"; refused moved "head moved: the merge verdict names $SHA, the live head of #7 is $OTHER, and fetching main and the head to test a carry failed"
st "$(calls moved curl)" 0 "and nothing was minted or posted"
mkcase late "$SHA" "$MERGE"; printf '{"state": "open", "head": {"sha": "%s"}}' "$OTHER" > "$W/late/pr2.json"
run late o/r 7 "$W/late/seat/verdict.md"; refused late "head moved: the merge verdict names $SHA, the live head of #7 is $OTHER, and fetching main and the head to test a carry failed"
st "$(calls late 'curl installation/token')" 1 "the minted token is revoked after that refusal"
st "$(leftover late)" 0 "and the private directory is gone, token and all"
mkcase closed "$SHA" "$MERGE"; printf '{"state": "closed", "head": {"sha": "%s"}}' "$SHA" > "$W/closed/pr.json"
run closed o/r 7 "$W/closed/seat/verdict.md"; refused closed 'is closed; a verdict posts only on an open one'
mkcase noread "$SHA" "$MERGE"; : > "$W/noread/noread"
run noread o/r 7 "$W/noread/seat/verdict.md"; refused noread 'could not read pull request #7 on o/r'
mkcase nostate "$SHA" "$MERGE"; echo '{}' > "$W/nostate/pr.json"
run nostate o/r 7 "$W/nostate/seat/verdict.md"; refused nostate "pull request #7's JSON has no state or head"
mkcase badhead not-a-sha "$MERGE"
run badhead o/r 7 "$W/badhead/seat/verdict.md"; refused badhead "the live head of #7 reads as 'not-a-sha'"

mkcase usage "$SHA" "$MERGE"
run usage o/r 7; refused usage 'usage: app_comment.sh [--dry-run]'
mkcase badrepo "$SHA" "$MERGE"
run badrepo not-a-repo 7 "$W/badrepo/seat/verdict.md"; refused badrepo "repo 'not-a-repo' is not owner/repo"
mkcase badpr "$SHA" "$MERGE"
run badpr o/r x7 "$W/badpr/seat/verdict.md"; refused badpr "pull request 'x7' is not a number"
mkdir "$W/noappid" "$W/nokey" "$W/baddigits"
cp "$W/id/identity-approver.pem" "$W/noappid/"; cp "$W/id/identity-approver.appid" "$W/nokey/"
cp "$W/id/identity-approver.pem" "$W/baddigits/"; echo 42x > "$W/baddigits/identity-approver.appid"
for c in "noappid:App id file missing or empty" "nokey:App private key missing or empty" \
         "baddigits:App id file must hold digits only"; do
  mkcase "${c%%:*}" "$SHA" "$MERGE"
  IDDIR="$W/${c%%:*}" run "${c%%:*}" o/r 7 "$W/${c%%:*}/seat/verdict.md"; refused "${c%%:*}" "${c#*:}"
done
mkcase nopriv "$SHA" "$MERGE"; rmdir "$W/nopriv/tmp"
run nopriv o/r 7 "$W/nopriv/seat/verdict.md"; refused nopriv 'could not create a private directory'
mkcase nopayload "$SHA" "$MERGE"
BLOCK=comment.json run nopayload o/r 7 "$W/nopayload/seat/verdict.md"; refused nopayload 'could not write the comment payload'
mkcase nosign "$SHA" "$MERGE"; : > "$W/nosign/nosign"
run nosign o/r 7 "$W/nosign/seat/verdict.md"; refused nosign 'signing the App JWT with'
mkcase noinstall "$SHA" "$MERGE"; : > "$W/noinstall/noinstall"
run noinstall o/r 7 "$W/noinstall/seat/verdict.md"; refused noinstall 'the App has no installation on o/r'
mkcase nomint "$SHA" "$MERGE"; : > "$W/nomint/nomint"
run nomint o/r 7 "$W/nomint/seat/verdict.md"; refused nomint 'minting the installation token failed'

for bad in "LGTM" "Fix review: merge ${SHA:0:7}" "Fix review: merge $SHA extra" "fix review: merge $SHA" \
           "Fix review: blocked $SHA" "Fix review: approve $SHA"; do
  mkcase notverdict "$SHA" "$bad"
  run notverdict o/r 7 "$W/notverdict/seat/verdict.md"; refused notverdict "the first line is not a verdict"
  st "$(calls notverdict curl)" 0 "  and nothing was minted or posted"
done
mkcase shared "$SHA" "$MERGE"; mkdir -p "$W/shared/scratchpad"; cp "$W/shared/seat/verdict.md" "$W/shared/scratchpad/v.md"
run shared o/r 7 "$W/shared/scratchpad/v.md"; refused shared 'gh_comment.py refused the body file'
st "$(calls shared curl)" 0 "  refused before the mint: nothing minted or posted"
mkcase absent "$SHA" "$MERGE"
run absent o/r 7 "$W/absent/seat/none.md"; refused absent 'gh_comment.py refused the body file'
st "$(wc -l < "$W/absent/log" | tr -d ' ')" 0 "  before any gh, openssl or curl call"

mkcase asauthor "$SHA" "$MERGE"; : > "$W/asauthor/as-author"
run asauthor o/r 7 "$W/asauthor/seat/verdict.md"; refused asauthor 'comment 55 posted as hpo-author[bot]' 1
st "$(calls asauthor 'gh api /repos/o/r/issues/comments')" 0 "  and it is not reported as verified"
st "$(calls asauthor 'curl installation/token')" 1 "  and the token is still revoked"
mkcase authoronly "$SHA" "$MERGE"
IDDIR="$W/authoronly" run authoronly o/r 7 "$W/authoronly/seat/verdict.md"; refused authoronly 'App id file missing or empty'
st "$(wc -l < "$W/authoronly/log" | tr -d ' ')" 0 "  before any gh, openssl or curl call"
mkcase readoff "$SHA" "$MERGE"; : > "$W/readoff/readback-off"
run readoff o/r 7 "$W/readoff/seat/verdict.md"; refused readoff 'comment 55 is on the record but did not read back byte-identical' 1
mkcase postfail "$SHA" "$MERGE"; : > "$W/postfail/refuse-post"
run postfail o/r 7 "$W/postfail/seat/verdict.md"; refused postfail 'the comment POST was refused; nothing posted' 1
st "$(calls postfail 'curl installation/token')" 1 "the token is revoked after the failed POST"
st "$(leftover postfail)" 0 "the private directory is gone after the failed POST"
st "$(leaks postfail)" 0 "and no secret text reached stdout or stderr"

mkcase dry "$SHA" "$MERGE"
run dry --dry-run o/r 7 "$W/dry/seat/verdict.md"; st $? 0 "--dry-run passes every refusal"
st "$(calls dry curl)" 0 "and makes no curl call: nothing minted, nothing posted"
st "$(calls dry openssl)" 0 "and signs nothing"
mkcase drymoved "$OTHER" "$MERGE"
run drymoved --dry-run o/r 7 "$W/drymoved/seat/verdict.md"; refused drymoved "head moved: the merge verdict names $SHA, the live head of #7 is $OTHER, and fetching main and the head to test a carry failed"

crun() { # name live-head [fork] -> app_comment run from the repository, the PR's head ref at live-head
  # A pull request of ours has its head on a branch of origin too; a fork's is
  # the pull ref alone, and `--carry` asks origin which (decision 0017).
  gr push -q -f origin "$2:refs/pull/7/head" "${3:+:refs/heads/pr7}${3:-$2:refs/heads/pr7}" 2>/dev/null
  mkcase "$1" "$2" "Fix review: merge $CV"
  run "$1" o/r 7 "$W/$1/seat/verdict.md"; }
gr push -q -f origin "$CPIN:refs/pull/7/head"
mkcase otherhead "$OTHER" "Fix review: merge $CV"
run otherhead o/r 7 "$W/otherhead/seat/verdict.md"; refused otherhead 'and the fetched head is not it'
# A pin-only head the verdict carries to (P264).
crun pin "$CPIN"; st $? 0 "a merge verdict posts at a pin-only head it carries to (P264)"
st "$(tail -n 1 "$W/pin/posted.body")" "carry: $CV -> $CPIN, app_approve.sh --carry: yes" "with the carry as the body's last line"
st "$(head -n 3 "$W/pin/posted.body" | cmp -s - "$W/pin/seat/verdict.md" && echo same)" same "under the verdict file, byte for byte"
st "$(grep -c "^app_comment: CARRY $CV -> $CPIN: carry: $CV -> $CPIN, app_approve.sh --carry: yes$" "$W/pin/out")" 1 "printing the carry line"
st "$(grep -c '^READBACK id=55 .* identical=True' "$W/pin/out")" 1 "and the carried body reads back identical"
crun code "$CCODE"; refused code "and it does not carry: "
st "$(grep -c "head moved: .*does not carry: .*${CCODE:0:9} change its content" "$W/code/err")" 1 "refused 'head moved', with the carry's reason"
st "$(calls code curl)" 0 "and nothing was minted or posted"
crun forkpin "$CPIN" fork; refused forkpin "and it does not carry: "
st "$(grep -c "head moved: .*does not carry: .*no branch tip of origin" "$W/forkpin/err")" 1 "refused as a head that is not ours"
st "$(calls forkpin curl)" 0 "and nothing was minted or posted"
st "$(grep -c '^carry:' "$W/ok/posted.body")" 0 "an unmoved head posts with no carry line (null control)"
st "$(grep -c 'CARRY' "$W/ok/out")" 0 "and prints none"

# The class word (#4511), asked of the real policy_lint.mjs --verdict-class.
mkcase untaught "$SHA" "Fix review: blocked $SHA zz-word: x"
run untaught o/r 7 "$W/untaught/seat/verdict.md"; st $? 1 "REFUSE: a blocked verdict whose class word is taught nowhere"
st "$(grep '^app_comment: REFUSE: ' "$W/untaught/err" | grep -F 'zz-word' | grep -cF 'seat-refused')" 1 "naming the word and the taught list"
st "$(wc -l < "$W/untaught/log" | tr -d ' ')" 0 "  before any gh, openssl or curl call"
mkcase alias "$SHA" "Fix review: blocked $SHA test-gap: x"
run alias o/r 7 "$W/alias/seat/verdict.md"; st $? 1 "REFUSE: a blocked verdict whose class word is an alias"
st "$(grep '^app_comment: REFUSE: ' "$W/alias/err" | grep -cF 'write `mutation-vacuous`')" 1 "naming the taught word"
mkdir "$W/badnode"; printf '#!/bin/sh\necho planted crash >&2; exit 3\n' > "$W/badnode/node"; chmod +x "$W/badnode/node"
mkcase nolint "$SHA" "$BLOCKED"
PATH="$W/badnode:$PATH" run nolint o/r 7 "$W/nolint/seat/verdict.md"; st $? 1 "REFUSE: the word check itself fails"
st "$(grep '^app_comment: REFUSE: ' "$W/nolint/err" | grep -cF 'policy_lint.mjs --verdict-class failed (rc 3)')" 1 "naming the tool"
mkcase relayed "$SHA" "Fix review: blocked $SHA zz-word: x"
HPO_VERDICT_RELAYED=1 run relayed o/r 7 "$W/relayed/seat/verdict.md"; st $? 0 "a relayed verdict posts with the word as written: its seat has gone"
mkcase relayedmoved "$OTHER" "$MERGE"
HPO_VERDICT_RELAYED=1 run relayedmoved o/r 7 "$W/relayedmoved/seat/verdict.md"; st $? 1 "  and a relayed merge at a moved head is still refused"
taught=$(awk '/^const VERDICT_CLASSES = \[/ { on = 1 } on; on && /^\]/ { exit }' "$_root/.claude/workflows/web-fix-wave.js" \
         | grep -v '^ *//' | grep -o "'[a-z][a-z0-9-]*'" | tr -d "'")
bad=""; k=0
for c in $taught; do
  k=$((k + 1)); mkcase taught "$SHA" "Fix review: blocked $SHA $c: x"
  run taught --dry-run o/r 7 "$W/taught/seat/verdict.md" || bad="$bad $c"
done
st "$bad" "" "every taught class word passes (null control)"
st "$([ "$k" -ge 31 ] && echo yes)" yes "  over the whole list the wave script teaches ($k words)"

echo "app_comment self-test: $N checks, $FAILS failed"
[ "$FAILS" -eq 0 ]
