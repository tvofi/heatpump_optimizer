#!/bin/bash
# body_push.sh <topic> <body.md> [note.md]
# Publishes a handoff's transport on the orphan ref handoff-body/<topic>, so it
# never enters the code head's ancestry (`prepr.sh` step 1a refuses that).
# Each call appends one commit whose tree is BODY.md, plus RESUME.md when a note
# is given. The first commit has no parent, so the ref shares no history with
# the code; later ones are fast-forwards, so a re-bodied handoff needs neither a
# force-push nor a `-vN` branch. A fetch that fails for any reason but a missing
# ref leaves a parentless commit the push then refuses as a non-fast-forward,
# never a rewrite. `handoff_push.sh` reads BODY.md from the ref's tip.
# Plain variables, no arrays: macOS /bin/bash 3.2 rejects an empty array under -u.
set -euo pipefail
if [ "${1:-}" = "--self-test" ]; then
  # A local bare origin, stub predictor / lint / packet / landing, the real ref_privacy guard. Each
  # refusal path must keep the body on handoff-wip/t-body and still exit 1; each `# mut:keep` call is
  # then deleted from a copy and the same arms must fail.
  set +e; SELF=$(cd "$(dirname "$0")" && pwd)/$(basename "$0"); SH=$(dirname "$SELF")
  W=$(mktemp -d) || exit 2; trap 'rm -rf "$W"' EXIT
  FAILS=0; N=0; st() { N=$((N + 1)); if [ "$1" = "$2" ]; then echo "ok   $3"; else echo "FAIL $3 (got '$1', want '$2')"; FAILS=$((FAILS + 1)); fi; }
  # shellcheck source=../../../tests/throwaway_git.sh
  . "$SH/../../../tests/throwaway_git.sh"
  mkcopy() { mkdir -p "$W/$1/audit/seat" "$W/$1/pr"; cp "$SH/ref_privacy.py" "$SH/content_guard.py" "$W/$1/audit/seat/"; cp "$SH/../../pr/prepr_receipt.py" "$W/$1/pr/"
    case $2 in real) cp "$SELF" "$W/$1/audit/seat/body_push.sh";;
      privacy) sed '/# mut:privacy$/s/^\( *\)if .*/\1if false; then/' "$SELF" > "$W/$1/audit/seat/body_push.sh";;
      parent) sed '/# mut:parent$/s/.*/      :/' "$SELF" > "$W/$1/audit/seat/body_push.sh";;
      publish) sed '/# mut:publish$/s/.*/  git push -q origin "$C:refs\/heads\/$REF" || exit 1/' "$SELF" > "$W/$1/audit/seat/body_push.sh";;
      ancestor) sed '/# mut:ancestor$/s/.*/  [ "$2" = "$4" ] || { echo "not-ancestor:${2:0:12}"; return 0; }/' "$SELF" > "$W/$1/audit/seat/body_push.sh";;
      refusal) sed '/# mut:refusal$/s/.*/      :/' "$SELF" > "$W/$1/audit/seat/body_push.sh";;
      *) sed '/# mut:keep$/s/.*/    :/' "$SELF" > "$W/$1/audit/seat/body_push.sh";; esac
    printf '#!/bin/bash\n[ "$1" = --body-check ] && [ -f "$FLAGS/lint" ] && { echo lint-stub-refuses; exit 1; }\nexit 0\n' > "$W/$1/pr/prepr.sh"; }
  mkcopy t real; mkcopy m mutant; mkcopy p privacy; mkcopy pa parent; mkcopy an ancestor; mkcopy pb publish; mkcopy rf refusal
  printf '#!/bin/bash\n[ -f "$FLAGS/packet" ] && { echo packet-stub-refuses; exit 1; }\nexit 0\n' > "$W/packer"
  printf '#!/bin/bash\n[ -f "$FLAGS/landed" ] && { echo landed-stub-refuses; exit 1; }\nexit 0\n' > "$W/landed"; chmod +x "$W/packer" "$W/landed"
  throwaway_git_init "$W/o.git" -q --bare; throwaway_git_init "$W/repo" -q
  mkdir -p "$W/repo/tools/pr"
  printf 'import os, sys\nif os.path.exists(os.environ["FLAGS"] + "/pred"):\n    print(os.environ.get("PREDMSG", "pred-stub-refuses"))\n    sys.exit(1)\n' > "$W/repo/tools/pr/ci_predict.py"
  ( cd "$W/repo" && throwaway_git_env && echo a > a && git add . && git commit -qm code && git remote add origin "$W/o.git" \
    && git push -q origin HEAD:refs/heads/main && git fetch -q origin && git push -q origin HEAD:refs/heads/handoff/t ) >/dev/null 2>&1
  # A hook that refuses any push to handoff-wip/, installed for the failed-keep arm only.
  printf '#!/bin/sh\nwhile read o n r; do case $r in refs/heads/handoff-wip/*) exit 1;; esac; done\n' > "$W/hook"; chmod +x "$W/hook"
  run() { # copy -> rc ; FLAGS names the refusal switches, out in $W/out
    ( cd "${RD:-$W/repo}" && throwaway_git_env && W="$W" FLAGS="$W/flags" HPO_HANDOFF_PACKER="$W/packer" HPO_HANDOFF_LANDED="$W/landed" \
        bash "$W/$1/audit/seat/body_push.sh" t "$W/body.md" > "$W/out" 2>&1 ); }
  keepsha() { git -C "$W/o.git" rev-parse -q --verify refs/heads/handoff-wip/t-body 2>/dev/null || echo none; }
  drop() { git -C "$W/o.git" update-ref -d refs/heads/handoff-wip/t-body 2>/dev/null; rm -rf "$W/flags"; mkdir -p "$W/flags"; }
  drop
  CODE=$(git -C "$W/repo" rev-parse HEAD)
  printf '## Head\n\n%s\n\n## Other\n\nthe body\n' "$CODE" > "$W/body.md"; BODYTXT=$(cat "$W/body.md")
  for arm in pred lint packet landed; do
    drop; : > "$W/flags/$arm"; run t; rc=$?
    want=1; [ "$arm" != landed ] || want=4  # CARRY-LANDED alone is exit 4, so the relay can fold it
    st "$rc" "$want" "REFUSE $arm: exit code ($want)"
    tok=$(echo "$arm" | tr a-z A-Z); case $arm in pred) tok=PREDICTOR;; lint) tok=BODY-LINT;; packet) tok=REVIEW-PACKET;; landed) tok=CARRY-LANDED;; esac
    st "$(grep -c "^body_push: REFUSED $tok\$" "$W/out")" 1 "... and the output names the refusal REFUSED $tok"
    k=$(keepsha)
    st "$(git -C "$W/o.git" show "$k:BODY.md" 2>/dev/null)" "$BODYTXT" "... and the refused body is kept at handoff-wip/t-body"
    st "$(grep -c "^body_push: refused body kept at handoff-wip/t-body $k\$" "$W/out")" 1 "... and the keep line names the ref and sha"
    st "$(git -C "$W/o.git" rev-list --count "$k" 2>/dev/null)" 1 "... as a parentless commit"
    # R11-CARRY-FOLD-REFUSAL: the kept body carries the refusal as the instrument wrote it, which the relay's fold arm reads.
    rec=$(git -C "$W/o.git" show "$k:REFUSAL" 2>/dev/null)
    st "$(sed -n 1p <<< "$rec")|$(grep -c "^body_push: REFUSED $tok\$" <<< "$rec")|$(sed -n '$p' <<< "$rec")" \
      "$arm-stub-refuses|1|exit $want" "... beside a REFUSAL record: the step's output verbatim, its refusal line, its exit code last"
    if [ "$arm" = landed ]; then  # the stub refusal reaches the relay's reader with the record, and is missed without it
      bb=$(sed 's/^/    /' "$W/out" | git -C "$W/o.git" hash-object -w --stdin)  # the seat's BLOCKED.md quotes the output indented
      bc=$(printf '100644 blob %s\tBLOCKED.md\n' "$bb" | git -C "$W/o.git" mktree | xargs git -C "$W/o.git" -c user.name=t -c user.email=t@t commit-tree -m stop)
      st "$(cd "$W/o.git" && bash "$SH/cloud_relay.sh" stop-kinds "$bc" "$k" 2>&1; echo "|$?")" "CARRY-LANDED |0" \
        "... and cloud_relay.sh's carry-fold reader (stop-kinds) reads CARRY-LANDED alone from the kept record"
    fi
    drop; : > "$W/flags/$arm"; run rf; rc=$?
    st "$rc|$(git -C "$W/o.git" cat-file -e "$(keepsha):REFUSAL" 2>/dev/null; echo $?)" "$want|128" "  MUTANT mut:refusal ($arm): the body is kept with no REFUSAL, so the arm above would fail"
    [ "$arm" != landed ] || st "$(cd "$W/o.git" && bash "$SH/cloud_relay.sh" stop-kinds "$bc" "$(keepsha)" 2>&1; echo "|$?")" "|2" \
      "  null control: without the record the reader is missed (rc 2, predates REFUSAL), the indented BLOCKED.md unread"
    st "$(git -C "$W/repo" merge-base --is-ancestor "$k" "$CODE" 2>/dev/null; echo $?)" 1 "(null) the kept body is not in the code head's ancestry"
    drop; : > "$W/flags/$arm"; run m; rc=$?
    st "$(keepsha)" none "MUTANT keep deleted ($arm): nothing is kept, so the arm above would fail"
  done
  # PC-1113-17: a refused body that names this host (ref_privacy body-lines) keeps nothing on origin, and says so locally.
  # The host is a fixture account, not a public one; the null control is the same body under another non-public host.
  # A seat python3 shim resolves its venv under $HOME: the real interpreter's dir goes first.
  pfp=$(dirname "$(python3 -I -c 'import sys; print(sys.executable)')"):$PATH
  hostrun() { ( export HOME="/srv/$1" USER="$1" LOGNAME="$1" PATH="$pfp"; run "$2" ); }
  printf '%s\n\nsee /srv/hpofixa/notes\n' "$BODYTXT" > "$W/body.md"
  drop; : > "$W/flags/lint"; hostrun hpofixa t; rc=$?
  st "$rc$(grep -c '^body_push: REFUSED BODY-LINT$' "$W/out")" 11 "PRIVACY: a lint-refused body naming this host still refuses, exit 1"
  st "$(keepsha)" none "... and nothing is kept on origin"
  st "$(grep -c "^body_push: the refused body or its refusal record fails ref_privacy body-lines (above); nothing is kept on origin, the body stays at $W/body.md\$" "$W/out")" 1 "... and the output says so and names the local body"
  st "$(grep -c 'refused body kept at' "$W/out")" 0 "... and prints no keep line"
  drop; : > "$W/flags/pred"; hostrun hpofixa t; rc=$?; st "$rc$(keepsha)" 1none "PRIVACY: the predictor arm keeps nothing either"
  printf '%s\n' "$BODYTXT" > "$W/body.md"
  drop; : > "$W/flags/pred"; ( export PREDMSG="see /srv/hpofixa/notes"; hostrun hpofixa t ); rc=$?
  st "$rc$(keepsha)" 1none "PRIVACY: a clean body whose refusal record (the step's output) names this host keeps nothing either"
  drop; : > "$W/flags/pred"; ( export PREDMSG="see /srv/hpofixa/notes"; hostrun hpofixb t ); rc=$?
  st "$rc$(git -C "$W/o.git" show "$(keepsha):REFUSAL" 2>/dev/null | grep -c hpofixa)" 11 "  null control: the same record under another host is kept, REFUSAL and all"
  printf '%s\n\nsee /srv/hpofixa/notes\n' "$BODYTXT" > "$W/body.md"
  printf '%s\n' "$BODYTXT" > "$W/body.md"; printf 'see /srv/hpofixa/notes\n' > "$W/note.md"
  drop; : > "$W/flags/lint"
  ( export HOME=/srv/hpofixa USER=hpofixa LOGNAME=hpofixa PATH="$pfp"; cd "$W/repo" && throwaway_git_env && W="$W" FLAGS="$W/flags" HPO_HANDOFF_PACKER="$W/packer" \
      HPO_HANDOFF_LANDED="$W/landed" bash "$W/t/audit/seat/body_push.sh" t "$W/body.md" "$W/note.md" > "$W/out" 2>&1 ); rc=$?
  st "$rc$(keepsha)" 1none "PRIVACY: a RESUME note naming this host keeps nothing either"
  printf '%s\n\nsee /srv/hpofixa/notes\n' "$BODYTXT" > "$W/body.md"
  drop; : > "$W/flags/lint"; hostrun hpofixb t; rc=$?
  st "$rc$(git -C "$W/o.git" show "$(keepsha):BODY.md" 2>/dev/null | grep -c hpofixa)" 11 "  null control: the same body under another host is a non-privacy BODY-LINT refusal, kept on origin"
  drop; : > "$W/flags/lint"; hostrun hpofixa p; rc=$?
  st "$rc$(keepsha)$(grep -c 'fails ref_privacy body-lines' "$W/out")" 1none0 "  MUTANT mut:privacy (its predicate never true): the arm that names the local body would fail; the guard's content read still keeps the body off origin"
  printf '%s\n' "$BODYTXT" > "$W/body.md"
  drop; : > "$W/flags/lint"; run t; first=$(keepsha); run t
  st "$(git -C "$W/o.git" rev-parse "$(keepsha)^" 2>/dev/null)" "$first" "a second refusal fast-forwards the keep ref"
  drop; : > "$W/flags/lint"; cp "$W/hook" "$W/o.git/hooks/pre-receive"; run t; rc=$?
  st "$rc$(keepsha)" 1none "a keep whose push fails leaves the same refusal"
  st "$(grep -c 'could not be kept at handoff-wip/t-body; the refusal stands' "$W/out")" 1 "... and says the keep failed"
  rm -f "$W/o.git/hooks/pre-receive"
  drop; : > "$W/flags/lint"; run t; st "$(keepsha | grep -c .)" 1 "a refusal is kept before the healthy run"
  rm -rf "$W/flags"; mkdir -p "$W/flags"; run t; rc=$?
  st "$rc" 0 "the healthy run pushes"
  st "$(git -C "$W/o.git" show handoff-body/t:BODY.md 2>/dev/null)" "$BODYTXT" "... to handoff-body/t"
  st "$(keepsha)" none "... and the keep ref is gone"
  # What a ref publishes already is origin_scan.py's to report: it refuses no later body, and vouches for no new line.
  leak() { # ref: a commit on its tip whose file holds an address, sent past the guard as an old push was
    local b t; b=$(printf 'to alice@%s\n' mail.se | git -C "$W/o.git" hash-object -w --stdin); t=$(printf '100644 blob %s\tBODY.md\n' "$b" | git -C "$W/o.git" mktree)
    git -C "$W/o.git" update-ref "refs/heads/$1" "$(git -C "$W/o.git" -c user.name=t -c user.email=1+t@users.noreply.github.com commit-tree "$t" -m old)"; }
  leak handoff-body/t; drop; run t; rc=$?
  st "$rc$(git -C "$W/o.git" show handoff-body/t:BODY.md 2>/dev/null)" "0$BODYTXT" "a clean body is sent over a body that held an address"
  drop; leak handoff-wip/t-body; first=$(keepsha); : > "$W/flags/lint"; run t
  st "$(git -C "$W/o.git" rev-parse "$(keepsha)^" 2>/dev/null)" "$first" "... and a refused one is kept over a kept body that held one"
  # A ref deleted between the read of its tip and the push: what it held does not go out again.
  mkdir -p "$W/gone"
  # shellcheck disable=SC2016 # the wrapper's own variables
  printf '#!/bin/sh\nfor a; do [ "$a" != push ] || "%s" --git-dir="%s" update-ref -d "refs/heads/$GONE"; done\nexec "%s" "$@"\n' \
    "$(command -v git)" "$W/o.git" "$(command -v git)" > "$W/gone/git"; chmod +x "$W/gone/git"
  gone() { ( export GONE=$1 PATH="$W/gone:$PATH"; run t ); }
  leak handoff-body/t; drop; gone handoff-body/t; rc=$?
  st "$((rc != 0))$(git -C "$W/o.git" rev-parse -q --verify refs/heads/handoff-body/t || echo none)" 1none "a body over a ref deleted before the push is refused, and what the ref held stays off origin"
  leak handoff-wip/t-body; : > "$W/flags/lint"; gone handoff-wip/t-body; rm -f "$W/flags/lint"
  st "$(keepsha)" none "... and a refused body is not kept over one"
  printf '%s\n\nto alice@%s\n' "$BODYTXT" mail.se > "$W/body.md"
  leak handoff-body/t; first=$(git -C "$W/o.git" rev-parse handoff-body/t); drop; run t; rc=$?
  st "$((rc != 0))$(git -C "$W/o.git" rev-parse handoff-body/t)$(grep -c '^CONTENT email BODY.md' "$W/out")" "1${first}1" "a body that adds an address is refused all the same"
  printf '%s\n' "$BODYTXT" > "$W/body.md"; git -C "$W/o.git" update-ref -d refs/heads/handoff-body/t; drop; run t
  st "$(git -C "$W/repo" merge-base --is-ancestor "$(git -C "$W/o.git" rev-parse handoff-body/t)" "$CODE" 2>/dev/null; echo $?)" 1 "(null) the published body is not in the code head's ancestry"
  # head-stale: a body whose ## Head names another sha is refused and nothing is pushed; the fresh one (null) passes.
  OTHER=$(printf '%040d' 7); drop; git -C "$W/o.git" update-ref -d refs/heads/handoff-body/t
  printf '## Head\n\n%s\n\n## Other\n\n%s\n' "$OTHER" "$CODE" > "$W/body.md"; run t; rc=$?
  st "$rc$(grep -c "^body_push: REFUSE head-stale: ## Head does not name the handoff's code sha $CODE; it names $OTHER\$" "$W/out")" 11 "REFUSE head-stale: a stale ## Head is refused, naming both shas"
  st "$(git -C "$W/o.git" rev-parse -q --verify refs/heads/handoff-body/t 2>/dev/null || echo none)" none "... and nothing is pushed to handoff-body/t"
  st "$(git -C "$W/o.git" show "$(keepsha):REFUSAL" 2>/dev/null | sed -n '1s/: ## Head.*//p;$p' | tr '\n' '|')" "body_push: REFUSE head-stale|exit 1|" \
    "... and its kept REFUSAL holds the head-stale line and exit 1, and no REFUSED kind the fold arm reads"
  printf '## Head\n\n%s\n' "$CODE" > "$W/body.md"; drop; run t; rc=$?
  st "$rc$(grep -c head-stale "$W/out")" 00 "(null) a ## Head naming the code sha passes the head check"
  # C1 and C2 of R10-RCA-OPEN-PREPR-SLOW section 6: the trailer each receipt writes, read off the
  # published body commit. K is the receipted code, Mn main's next commit, M the clean merge of
  # the two from a second clone (R2) holding no receipt, N a non-merge commit past M. The arms
  # below write commits from this shell (commit-tree, a clean merge of main), so it takes the
  # throwaway identity a runner without a git identity lacks.
  throwaway_git_env
  G=$(git -C "$W/repo" rev-parse --absolute-git-dir)/hpo-prepr-receipt
  ptr() { git -C "$W/o.git" log -1 --format="%(trailers:key=$1,valueonly)" refs/heads/handoff-body/t 2>/dev/null | sed '/^[[:space:]]*$/d'; }
  fresh() { git -C "$W/o.git" update-ref -d refs/heads/handoff-body/t 2>/dev/null; drop; }
  at() { git -C "${RD:-$W/repo}" push -q -f origin HEAD:refs/heads/handoff/t; printf '## Head\n\n%s\n' "$(git -C "${RD:-$W/repo}" rev-parse HEAD)" > "$W/body.md"; }
  tri() { local g=$W/repo; [ ! -d "$W/r2" ] || g=$W/r2; printf '%s %s' "$1" "$(git -C "$g" rev-parse "$2^{tree}")"; }
  ( cd "$W/repo" && throwaway_git_env && echo k > k && git add k && git commit -qm fix ) >/dev/null 2>&1
  K=$(git -C "$W/repo" rev-parse HEAD); RD=; at; rm -f "$G"; fresh; run t; rc=$?
  st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0||local=no-file parent=no-parent" "C2 no-file: no receipt and a first body write Prepr-absent local=no-file parent=no-parent"
  st "$(grep -c '^body_push: no Prepr: trailer -- Prepr-absent: local=no-file parent=no-parent, so the open runs the full prepr$' "$W/out")" 1 "... and the line names it"
  echo "$(tri "$K" "$K")" > "$G"; fresh; run t; rc=$?
  st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0|$(tri "$K" "$K")|" "(null) a valid receipt at the code head writes Prepr and no Prepr-absent"
  ( cd "$W/repo" && throwaway_git_env && git checkout -q -b side "$CODE" && echo m > m && git add m && git commit -qm main \
    && git push -q origin HEAD:refs/heads/main && git checkout -q - ) >/dev/null 2>&1
  throwaway_git_clone "$W/o.git" "$W/r2" -q >/dev/null 2>&1
  ( cd "$W/r2" && throwaway_git_env && git checkout -q --detach "$K" && git merge -q --no-edit origin/main ) >/dev/null 2>&1
  M=$(git -C "$W/r2" rev-parse HEAD); RD=$W/r2; at; drop; RD=$W/r2 run t; rc=$?
  st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0|$(tri "$K" "$K")|" "C1: a second clone with no receipt, at a clean merge of main past it, keeps the parent tip's Prepr"
  (cd "$W/r2" && python3 -I "$SH/../../pr/prepr_receipt.py" cover --topic t) > "$W/why"; rc=$?
  st "$rc|$(grep -c '(legacy, code)' "$W/why")" "0|1" "... and prepr_receipt.py's cover reads it as a legacy source and covers the merge ($(cat "$W/why"))"
  drop; RD=$W/r2 run pa; st "$(ptr Prepr)" "" "  MUTANT mut:parent (the parent arm never returns): no Prepr, so the C1 arm would fail"
  fresh; RD=; echo "$(tri "$K" "$K")" > "$G"; git -C "$W/repo" checkout -q --detach "$K"; at; run t; RD=$W/r2; at; drop; RD=$W/r2 run an
  st "$(ptr Prepr)" "" "  MUTANT mut:ancestor (equality for ancestry): no Prepr at the merge, so the C1 arm would fail"
  RD=; at; drop; run t
  ( cd "$W/r2" && throwaway_git_env && echo n > n && git add n && git commit -qm more ) >/dev/null 2>&1
  RD=$W/r2; at; drop; RD=$W/r2 run t; rc=$?
  st "$rc|$(ptr Prepr)" "0|$(tri "$K" "$K")" "(null) a non-merge commit past the receipt keeps the trailer"
  (cd "$W/r2" && python3 -I "$SH/../../pr/prepr_receipt.py" cover --topic t) > "$W/why"; rc=$?
  st "$rc|$(cat "$W/why")" "1|RECEIPT: uncovered 1 path(s): n" "... and cover leaves the code lane only that commit's own path"
  G2=$(git -C "$W/r2" rev-parse --absolute-git-dir)/hpo-prepr-receipt
  O=$(git -C "$W/r2" commit-tree "$(git -C "$W/r2" rev-parse "$CODE^{tree}")" -p "$CODE" -m other)
  for c in "not-ancestor:${O:0:12}|$(tri "$O" "$CODE")" "tree-mismatch:${K:0:12}|$(tri "$K" "$CODE")" "malformed|not a receipt"; do
    printf '%s\n' "${c#*|}" > "$G2"; fresh; RD=$W/r2 run t; rc=$?
    st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0||local=${c%%|*} parent=no-parent" "C2 ${c%%[:|]*}: a local receipt that fails names local=${c%%|*}"
  done
  rm -f "$G2"; drop; RD=$W/r2 run t; rc=$?
  st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0||local=no-file parent=no-trailer" "C2 no-trailer: a parent tip holding only Prepr-absent is no receipt"
  PB=$(git -C "$W/r2" commit-tree "$(git -C "$W/r2" rev-parse "$CODE^{tree}")" -m "$(printf 'body: t\n\nCode: %s\nPrepr: %s' "$O" "$(tri "$O" "$O")")")
  git -C "$W/r2" push -q -f origin "$PB:refs/heads/handoff-body/t" 2>/dev/null; drop; RD=$W/r2 run t; rc=$?
  st "$rc|$(ptr Prepr)|$(ptr Prepr-absent)" "0||local=no-file parent=not-ancestor:${O:0:12}" "(null) a parent receipt on a non-ancestor writes no Prepr, and names it"
  # (h1): the fixer's receipt ref at the code head's tree is published by the body push itself.
  RD=; git -C "$W/repo" checkout -q --detach "$K"; at
  (cd "$W/repo" && python3 -I "$SH/../../pr/prepr_receipt.py" write --tree "$(git rev-parse "$K^{tree}")" --lanes code) > "$W/rref"
  fresh; run t; rc=$?
  st "$rc|$(git -C "$W/o.git" for-each-ref --format='%(refname)' "$(cat "$W/rref")")" "0|$(cat "$W/rref")" "(h1) the body push publishes the fixer's receipt ref with the body (mut:publish)"
  git -C "$W/o.git" update-ref -d "$(cat "$W/rref")"; fresh; run pb
  st "$(git -C "$W/o.git" for-each-ref --format='%(refname)' refs/prepr-receipts/)" "" "  MUTANT mut:publish (the plain push): no receipt reaches origin, so the (h1) arm would fail"
  git -C "$W/repo" update-ref -d "$(cat "$W/rref")"
  RD=
  echo "body_push self-test: $N checks, $FAILS failed"; [ "$FAILS" = 0 ]; exit $?
fi
TOPIC=${1:?topic}; BODY=${2:?body file}; NOTE=${3:-}
REF=handoff-body/$TOPIC
# The receipt (P386; C1 and C2 of dev/audit/rca/R10-RCA-OPEN-PREPR-SLOW.md): a candidate
# `<sha> <tree>` from prepr.sh's last passing full run in this checkout (hpo-prepr-receipt in its
# git dir), else from the one `Prepr:` trailer on the parent body tip, qualifies when its sha is an
# ancestor of the code head this body describes (equal included) and its tree is that sha's tree.
# So a re-push from a second clone, or a clean merge of main past the receipt, keeps the trailer,
# which tools/pr/prepr_receipt.py's `cover` reads as a legacy source beside the receipt refs: a
# commit past the receipt runs the code lane over that commit's own paths. Anything else
# writes `Prepr-absent: local=<why> parent=<why>`, each why one of no-file, no-parent, no-trailer,
# malformed, not-ancestor:<sha12> or tree-mismatch:<sha12>, which open_prepr_receipts.py splits.
receipt_fault() { # root, sha, tree, code head -> the failed condition, or nothing
  [[ $2 =~ ^[0-9a-f]{40}$ && $3 =~ ^[0-9a-f]{40}$ ]] || { echo malformed; return 0; }
  git -C "$1" merge-base --is-ancestor "$2" "$4" 2>/dev/null || { echo "not-ancestor:${2:0:12}"; return 0; }  # mut:ancestor
  [ "$3" = "$(git -C "$1" rev-parse "$2^{tree}" 2>/dev/null)" ] || echo "tree-mismatch:${2:0:12}"
}
prepr_trailer() { # checkout root, code head, parent body tip or "" -> `Prepr: <sha> <tree>` or `Prepr-absent: ...`
  local f s="" t="" tr lw pw
  f=$(git -C "$1" rev-parse --absolute-git-dir 2>/dev/null)/hpo-prepr-receipt
  if [ -f "$f" ]; then
    read -r s t _ < "$f" || true
    lw=$(receipt_fault "$1" "$s" "$t" "$2")
    [ -n "$lw" ] || { printf 'Prepr: %s %s' "$s" "$t"; return 0; }
  else
    lw=no-file
  fi
  if [ -z "${3:-}" ]; then
    pw=no-parent
  else
    tr=$(git -C "$1" log -1 --format='%(trailers:key=Prepr,valueonly)' "$3" 2>/dev/null | sed '/^[[:space:]]*$/d')
    if [ "$(printf '%s\n' "$tr" | grep -c .)" != 1 ]; then
      pw=no-trailer
    else
      read -r s t _ <<<"$tr"
      pw=$(receipt_fault "$1" "$s" "$t" "$2")
      [ -n "$pw" ] || { printf 'Prepr: %s %s' "$s" "$t"; return 0; }  # mut:parent
    fi
  fi
  printf 'Prepr-absent: local=%s parent=%s' "$lw" "$pw"
}
[ -f "$BODY" ] || { echo "body_push: no body at $BODY" >&2; exit 2; }
[ -z "$NOTE" ] || [ -f "$NOTE" ] || { echo "body_push: no note at $NOTE" >&2; exit 2; }
# A refusal after the body exists must not cost the body: keep_refused publishes it on the orphan
# ref handoff-wip/<topic>-body (parentless, then fast-forward, as the real push below), a prefix
# neither cloud_relay.sh's handoff arm nor `bus.sh orphans` lists. It changes neither the refusal
# nor its exit code; a failed keep is said and nothing else. drop_keep removes it after a success.
# A body or note the comment gate would refuse to post (ref_privacy body-lines: this host's identity,
# a tool attribution) is not kept: origin gets nothing, the body stays local and its path is said
# (PC-1113-17). Any refusal arm, the lint's privacy one included; a judge that fails keeps nothing.
# Beside BODY.md the kept tree holds REFUSAL, the record refuse passes in (R11-CARRY-FOLD-REFUSAL): cloud_relay.sh's
# carry-fold arm reads the kinds from it, never from the seat's BLOCKED.md prose. The record is judged as the body is.
keep_refused() { # <refusal record>
  local kref=handoff-wip/$TOPIC-body kdir kw krec="${TMPDIR:-/tmp}/body_refusal.$$"; kdir=$(dirname "$0")
  printf '%s\n' "$1" > "$krec"
  if ! kw=$(python3 -I "$kdir/ref_privacy.py" body-lines "$BODY" 2>&1) || { [ -n "$NOTE" ] && ! kw=$(python3 -I "$kdir/ref_privacy.py" body-lines "$NOTE" 2>&1); } || ! kw=$(python3 -I "$kdir/ref_privacy.py" body-lines "$krec" 2>&1); then  # mut:privacy
    printf '%s\n' "$kw" >&2
    echo "body_push: the refused body or its refusal record fails ref_privacy body-lines (above); nothing is kept on origin, the body stays at $BODY" >&2
    rm -f "$krec"; return 0
  fi
  (
    kt=$(git ls-remote origin "refs/heads/$kref" 2>/dev/null | awk 'NF { print $1; exit }') || kt=""
    kp=""
    if [ -n "$kt" ]; then git fetch -q origin "refs/heads/$kref" || exit 1; kp="-p $kt"; fi
    kf="${TMPDIR:-/tmp}/body_keep.$$"
    { printf '100644 blob %s\tBODY.md\n' "$(git hash-object -w -- "$BODY")"
      [ -z "$NOTE" ] || printf '100644 blob %s\tRESUME.md\n' "$(git hash-object -w -- "$NOTE")"
      printf '100644 blob %s\tREFUSAL\n' "$(git hash-object -w -- "$krec")"  # mut:refusal
    } > "$kf" || exit 1
    kx=$(git mktree < "$kf"); rm -f "$kf"
    # shellcheck disable=SC2086 # $kp is empty or exactly "-p <sha>"
    kc=$(git commit-tree "$kx" $kp -m "refused body: $TOPIC") || exit 1
    python3 -I "$kdir/ref_privacy.py" guard --ref "$kref" --commits "$kc" --strict ${kt:+--over "$kt"} || exit 1
    git push -q "--force-with-lease=refs/heads/$kref:$kt" origin "$kc:refs/heads/$kref" || exit 1
    echo "body_push: refused body kept at $kref $kc"
  ) || echo "body_push: the refused body could not be kept at $kref; the refusal stands" >&2
  rm -f "$krec"; return 0
}
# refuse <rc> <step output> <line>...: prints the lines, keeps the body with its REFUSAL record (the step's output
# verbatim, the lines, `exit <rc>` last) and exits rc. Each refusal after the body exists goes through here.
refuse() {
  local rc=$1 out=$2; shift 2
  printf '%s\n' "$@" >&2
  keep_refused "$({ [ -z "$out" ] || printf '%s\n' "$out"; printf '%s\n' "$@"; echo "exit $rc"; })"  # mut:keep
  exit "$rc"
}
drop_keep() {
  local kref=handoff-wip/$TOPIC-body
  [ -n "$(git ls-remote origin "refs/heads/$kref" 2>/dev/null)" ] || return 0
  git push -q origin ":refs/heads/$kref" 2>/dev/null || echo "body_push: could not delete the kept body $kref" >&2
  return 0
}
# The handoff gate (dev/audit/rca/R10-HANDOFF-PREPR-BOUNCE.md, M2): the static
# predictor, over the code head this body describes (the checkout it runs in),
# refuses before the push a head that `open_pr.sh`'s prepr step 6d would refuse
# for a reason a static read names. Seconds, where a full prepr here (M1) costs
# minutes on every handoff and failed the RCA's cost test. Its output names
# each arm's repair (M3). A checkout with no predictor is refused, never passed.

ROOT=$(git rev-parse --show-toplevel)
[ -f "$ROOT/tools/pr/ci_predict.py" ] || { echo "body_push: $ROOT carries no tools/pr/ci_predict.py; run it from the code head's worktree" >&2; exit 1; }
if ! PRED=$(cd "$ROOT" && PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main 2>&1); then
  printf '%s\n' "$PRED" >&2
  refuse 1 "$PRED" "body_push: the predictor refuses this head (above); repair it, push the code, then the body" "body_push: REFUSED PREDICTOR"
fi
# The pr-body gate (dev/audit/rca/R10-RCA-BODY-LINT.md). A body for the head
# published at handoff/<topic> is the pull-request body `open_pr.sh` lints in
# prepr step 7, so that step runs here first (`prepr.sh --body-check`, this
# script's sibling copy) and its refusal is this push's. No handoff/<topic>
# means a result (probe, design, verdict), which is no PR body. A handoff/<topic>
# that is not this checkout's HEAD names a head the open will not run on.
HERE=$(cd "$(dirname "$0")" && pwd)
HREF=$(git ls-remote origin "refs/heads/handoff/$TOPIC") || { echo "body_push: could not read handoff/$TOPIC from origin" >&2; exit 1; }
HREF=$(printf '%s\n' "$HREF" | awk 'NF { print $1; exit }')
if [ -n "$HREF" ]; then
  [ "$HREF" = "$(git -C "$ROOT" rev-parse HEAD)" ] || { echo "body_push: handoff/$TOPIC is at ${HREF:0:12}, this checkout at $(git -C "$ROOT" rev-parse --short=12 HEAD); push the code, then the body" >&2; exit 1; }
  ABS=$(cd "$(dirname "$BODY")" && pwd)/$(basename "$BODY")
  # The identity refusal at the handoff (P274): the code head's commits over main are judged
  # as the opener would judge them (its guard and the author-identity guard), so a commit authored by a
  # runner default is refused here, before the body ref -- the return signal -- is written.
  python3 -I "$HERE/ref_privacy.py" guard --ref "handoff/$TOPIC" --commits "$HREF" --over refs/remotes/origin/main -C "$ROOT" || {
    echo "body_push: a commit of handoff/$TOPIC fails the push guard (above); re-author it, push the code again, then the body" >&2
    exit 1
  }
  # After the identity guard, which outranks it (ref_privacy's self-test pins that order):
  # a body's ## Head is a claim about what was measured: refused, never rewritten, when it does not name this code sha.
  HEADSEC=$(awk '/^## Head[[:space:]]*$/ { f = 1; next } /^## / { f = 0 } f' "$BODY")
  case $HEADSEC in *"$HREF"*) ;; *)
    NAMED=$(printf '%s\n' "$HEADSEC" | grep -oE '[0-9a-f]{40}' | head -1 || true)
    refuse 1 "" "body_push: REFUSE head-stale: ## Head does not name the handoff's code sha $HREF; it names ${NAMED:-none}" ;;
  esac
  # The `mutation` red an unpinned site makes is derived, so it is written into
  # `## Red checks` before the lint, not refused at the open (P67).
  (cd "$ROOT" && bash "$HERE/../../pr/prepr.sh" --fill-red "$ABS")
  # A body stores no figure block: pr-contract renders the registered instruments into its job summary,
  # and the lint below (prepr.sh --body-check, figure_block.py verify) refuses a body that carries one.
  # The red-check arm reads the pull request's head ref over the network, so it
  # is asked for only when origin holds fix/<topic> (a first handoff has none).
  PRB=""
  [ -z "$(git ls-remote origin "refs/heads/fix/$TOPIC" 2>/dev/null)" ] || PRB="--pr-branch fix/$TOPIC"
  # shellcheck disable=SC2086 # PRB is empty or exactly two words
  if ! LINT=$(cd "$ROOT" && bash "$HERE/../../pr/prepr.sh" --body-check "$ABS" $PRB 2>&1); then
    printf '%s\n' "$LINT" >&2
    refuse 1 "$LINT" "body_push: the pr-body lint refuses this body (above), as open_pr.sh's prepr step 7 would; repair it and push again" \
      "body_push: REFUSED BODY-LINT"
  fi
  printf '%s\n' "$LINT" | tail -1
  # The review packet's refusals that need no CI run (P256): structure merged
  # with main, hot-file and brief-carries, answered here rather than after the
  # open. rc 3 is a seat that cannot read their inputs: said, never a refusal.
  # HPO_HANDOFF_PACKER replaces the checker (prepr's self-test stub).
  prc=0
  PK=$(cd "$ROOT" && ${HPO_HANDOFF_PACKER:-python3 -I "$HERE/review_packet.py"} handoff --topic "$TOPIC" --body "$ABS" 2>&1) || prc=$?
  printf '%s\n' "$PK"
  if [ "$prc" = 1 ]; then
    refuse 1 "$PK" "body_push: the review packet refuses this head at the handoff (above); answer each, push the code, then the body" \
      "body_push: REFUSED REVIEW-PACKET"
  elif [ "$prc" != 0 ]; then
    echo "body_push: the review packet's handoff refusals were not run (rc $prc, above); dispatch still runs structure and hot-file" >&2
  fi
  # The carry landing (CARRY 11, P287): a body carry its group does not yet hold, on main's
  # roster or the round's branch, is refused here, so it lands before the open rather than after
  # a review round (2 of 15 blocked verdicts on 2026-10-29). bus.sh dispatch runs the same check.
  # rc 3 (the roster unreadable) is said, never a refusal. HPO_HANDOFF_LANDED replaces the check.
  lrc=0
  LD=$(cd "$ROOT" && ${HPO_HANDOFF_LANDED:-python3 -I "$ROOT/tools/audit/carry_audit.py" --roster-ref origin/main} \
    landed --body "$ABS" --topic "$TOPIC" 2>&1) || lrc=$?
  printf '%s\n' "$LD"
  if [ "$lrc" = 1 ]; then  # mut:landed
    # exit 4, not 1: CARRY-LANDED alone, the one refusal a cloud fixer cannot repair (it may not
    # write the roster). cloud_relay.sh's carry-fold arm keys on this line in the kept body's REFUSAL.
    refuse 4 "$LD" "body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body" \
      "body_push: REFUSED CARRY-LANDED"
  elif [ "$lrc" != 0 ]; then
    echo "body_push: the carry landing was not checked (rc $lrc, above); bus.sh dispatch checks it again" >&2
  fi
else
  echo "body_push: no handoff/$TOPIC on origin, so a result body: the pr-body lint does not apply"
fi
P=""
# The parent is what ORIGIN ANSWERED, never FETCH_HEAD. `git fetch` rewrites
# FETCH_HEAD as per-worktree state of the checkout it runs in, so any other
# fetch landing between the fetch below and the read -- a sibling seat, the
# orchestrator, a watcher -- substitutes an unrelated ref's tip and the push is
# refused non-fast-forward (R9-RC-BUS-FETCHHEAD: the predicate bus.sh carried).
# The fetch stays for the objects: commit-tree cannot write a parent it cannot
# read.
tip=$(git ls-remote origin "refs/heads/$REF" 2>/dev/null | awk 'NF { print $1; exit }') || tip=""
if [ -n "$tip" ]; then
  git fetch -q origin "refs/heads/$REF" || { echo "body_push: could not fetch $REF" >&2; exit 1; }
  P="-p $tip"
fi
{ printf '100644 blob %s\tBODY.md\n' "$(git hash-object -w -- "$BODY")"
  [ -z "$NOTE" ] || printf '100644 blob %s\tRESUME.md\n' "$(git hash-object -w -- "$NOTE")"
} > "${TMPDIR:-/tmp}/body_push.$$"
TREE=$(git mktree < "${TMPDIR:-/tmp}/body_push.$$")
rm -f "${TMPDIR:-/tmp}/body_push.$$"
# A PR body names the code head it describes in a `Code:` trailer, the handoff/<topic> tip
# proved equal to this checkout's HEAD above; cloud_relay.sh updates a PR only with the body
# naming the handoff it applies (V147). A result body names none.
MSG="body: $TOPIC"
[ -z "$HREF" ] || MSG=$(printf 'body: %s\n\nCode: %s' "$TOPIC" "$HREF")
PT=""; [ -z "$HREF" ] || PT=$(prepr_trailer "$ROOT" "$HREF" "$tip")
[ -z "$PT" ] || MSG=$(printf '%s\n%s' "$MSG" "$PT")
case $PT in
  "Prepr: "*) echo "body_push: $PT (a passing full prepr.sh run at an ancestor of this code head)";;
  ?*) echo "body_push: no Prepr: trailer -- $PT, so the open runs the full prepr";;
esac
# shellcheck disable=SC2086 # $P is empty or exactly "-p <sha>"
C=$(git commit-tree "$TREE" $P -m "$MSG")
# The topic names the ref and the message: refuse one that names this host
# (#2310). The commit is judged as written, not as composed: its message and
# identity (R10-FLY-NO-FOOTERS-PUSH-PATHS), over the ref's own tip: an earlier body is
# published already, and nothing in this one could take it back.
python3 -I "$(dirname "$0")/ref_privacy.py" guard --ref "$REF" --commits "$C" --strict ${tip:+--over "$tip"}
# Only onto the tip just judged: a plain push would make a ref deleted since again, with all it held.
set -- git push -q "--force-with-lease=refs/heads/$REF:$tip" origin "$C:refs/heads/$REF"
# The fixer's receipt travels on this push, the one guaranteed to run in the clone where prepr.sh
# ran (prepr_receipt.py push: atomic with the body; a refused receipt costs the receipt, never the body).
if [ -n "$HREF" ]; then
  python3 -I "$(dirname "$0")/../../pr/prepr_receipt.py" push --worktree "$ROOT" --head "$HREF" -- "$@" || exit 1  # mut:publish
else
  "$@" || exit 1
fi
drop_keep
echo "$REF $C"
