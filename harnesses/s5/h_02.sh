#!/usr/bin/env bash
# D5-s5-02. argv 1: tree root; argv 2: scratch dir. Metric: the executed behaviour deciding each of the 20 units.
set -u
T=$(cd "$1" && pwd); W=$(mktemp -d "$2/bus.XXXX"); B=$T/tools/audit/seat/bus.sh
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.invalid GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.invalid PYTHONDONTWRITEBYTECODE=1
git init -q --bare "$W/o.git"; git init -q -b main "$W/s"; cd "$W/s"; git remote add origin "$W/o.git"
git commit -q --allow-empty -m base; git push -q origin HEAD:refs/heads/main; h=$(git rev-parse HEAD)
printf '#!/bin/bash\necho "$@" >> %s/poster.calls\n' "$W" > "$W/poster"; chmod +x "$W/poster"; : > "$W/poster.calls"
printf 'while [ $# -gt 0 ]; do case $1 in --head) h=$2; shift 2;; --out) o=$2; shift 2;; *) shift;; esac; done; mkdir -p "$(dirname "$o")"; printf "# Review packet\\nhead: %%s\\n" "$h" > "$o"\n' > "$W/packer"
printf 'echo "$@" >> %s/classify.calls; case ${RC:-0} in 0) echo "GREEN $2 pending: none red: none stage: review ready cause: none reds: none";; 3) echo "WAIT $2 pending: x red: none stage: review pending cause: checks reds: none";; esac; exit ${RC:-0}\n' "$W" > "$W/cls"
printf 'if [ "${IRC:-0}" = 1 ]; then echo "INHERITED u base=bbbbbbbb red-at=cccccccc tip=green"; else echo CLEAR; fi; exit ${IRC:-0}\n' > "$W/inh"
printf '#!/bin/bash\necho "$@" >> %s/gh.calls\ncase "$*" in *.head.sha*) echo %s;; *) echo "";; esac\n' "$W" "$h" > "$W/gh"; : > "$W/gh.calls"
export HPO_BUS_STATE=$W/state HPO_BUS_POSTER=$W/poster HPO_BUS_REPO=o/r HPO_BUS_LEDGER=$W/ledger.log HPO_BUS_GH="bash $W/gh" HPO_BUS_PACKER="bash $W/packer" HPO_CLASSIFY="bash $W/cls" HPO_BUS_INHERITED="bash $W/inh" HPO_STATE_DIR=$W/hs
bus() { (cd "$W/s" && bash "$B" "$@" 2>&1); }
echo "2d02/e516/ab51 rowless-head dispatch: $(bus dispatch 5 "$h" rev | tail -1 | cut -c1-60)"
echo "2d02 bash arrays: $(grep -cE '^[[:space:]]*(local )?[a-z_]+=\(\)' "$B") ($(grep -oE '\b(topic|arms)=\(\)' "$B" | tr '\n' ' '))"
: > "$W/gh.calls"; bus orphans --min-age-h 0 >/dev/null; echo "2d02 orphans gh calls: $(head -c 80 "$W/gh.calls")"
printf 'x\n' > "$W/n.md"; echo "cb3a push-design: $(bus push-design top "$W/n.md" | tail -1 | cut -c1-30) poster_calls=$(grep -c . "$W/poster.calls")"
# source the functions only
L=$W/lib.sh; awk '/^self_test\(\) \{/{skip=1} /^topic_ok\(\)/{skip=0} /^case \$\{1:-\} in/ && !skip{exit} !skip' "$B" > "$L"
lib() { (cd "$W/s" && bash -c '. "$1" >/dev/null 2>&1; ROOT=$2; shift 2; eval "$*"' _ "$L" "$T" "$@" 2>&1); }
echo "2a36 pending+inherited green: $(RC=3 IRC=1 lib 'review_gate 5 '"$h"'; echo rc=$?' | cut -c1-40 | tr '\n' ' ')"
echo "2a36 pending+clear: $(RC=3 IRC=0 lib 'review_gate 5 '"$h"'; echo rc=$?' | cut -c1-30 | tr '\n' ' ')"
echo "4c25 'openssl ... -sign' in post_verdict: $(lib 'declare -f post_verdict' | grep -c -- ' -sign ') in confirm_locked: $(lib 'declare -f confirm_locked' | grep -c -- ' -sign ')"
for f in handoff handoff-body review verdict design design-verdict; do git -C "$W/s" push -q origin "$h:refs/heads/$f/zz"; done
echo "959b snapshot families: $(lib snapshot | grep /zz | awk '{print $1}' | tr '\n' ' ')"
tA=$(printf '100644 blob %s\ta\n' "$(echo A | git hash-object -w --stdin)" | git mktree); tB=$(printf '100644 blob %s\tb\n' "$(echo B | git hash-object -w --stdin)" | git mktree)
tip() { git -C "$W/o.git" rev-parse refs/heads/verdict/9; }
lib "append_commit verdict 9 $tA m" >/dev/null; a=$(tip); lib "append_commit verdict 9 $tA m2" >/dev/null; echo "030c replay of the tip verdict moves ref: $([ "$(tip)" = "$a" ] && echo no || echo yes)"
lib "append_commit verdict 9 $tB m3" >/dev/null; b=$(tip); lib "append_commit verdict 9 $tA m4" >/dev/null; echo "030c replay of an OLDER verdict moves ref: $([ "$(tip)" = "$b" ] && echo no || echo yes)"
git -C "$W/s" push -q origin "$h:refs/heads/handoff/tp" "$h:refs/heads/handoff-body/tp"; : > "$W/gh.calls"; : > "$W/classify.calls"
bus dispatch-handoff tp "$h" rev --pr 5 >/dev/null; echo "e8fe dispatch-handoff --pr: gh_calls=$(grep -c . "$W/gh.calls") classify_calls=$(grep -c . "$W/classify.calls")"
echo "e8fe cloud_relay reads topic: records: $(grep -c 't="topic:\$topic"' "$T/tools/audit/seat/cloud_relay.sh")"
for i in 1 2 3 4 5; do p=$(git -C "$W/o.git" rev-parse -q --verify refs/heads/verdict/8 || true); c=$(git commit-tree "$(git rev-parse HEAD^{tree})" ${p:+-p $p} -m "verdict: #8 Fix review: blocked $(printf '%040d' 1) harness: $i"); git push -q origin "$c:refs/heads/verdict/8"; done
echo "51d4 blocked commits=5 at one head, blocked_rounds=$(lib 'blocked_rounds 8')"
P0=$(printf '100644 blob %s\tkeep\n' "$(echo k | git hash-object -w --stdin)" | git mktree); base=$(echo m | git commit-tree "$P0")
eval "$(awk '/^  mkc\(\) \{/,/^  \}$/' "$B"; awk '/^  mkd\(\) \{/,/^  \}$/' "$B")"; SW=$W; mkdir -p "$W/x"; ln -s "$W/s" "$W/x/seat"; OW=$W; W=$OW/x
c=$(mkc "$base" new); d=$(mkd "$base" dd new); W=$OW
echo "b547 mkc diff: $(git diff --name-status $base $c | tr '\n' ' ')"; echo "f6cb mkd diff: $(git diff --name-status $base $d | tr '\n' ' ')"
body() { awk -v n="$1" 'index($0, "  " n "() {") == 1 {f=1} f {print} f && /^  \}$/ {exit}' "$B"; }
echo "bc57 chk positional-parameter uses: $(body chk | grep -cE '\$([1-9@*]|\{[1-9@])')"
echo "810e raw push/fetch commands: $(body raw | grep -cE 'git .*push')"
echo "b7c0 fx push commands: $(body fx | grep -cE '\bpush\b') aset pushes pull ref: $(body aset | grep -c 'refs/pull/7/head')"
echo "26f3 append_commit order: $(lib 'declare -f append_commit' | grep -oE 'git (ls-remote|fetch)' | tr '\n' ' ')"
echo "2b49 self-test calls with HPO_BUS_STATE but no HPO_BUS_POSTER: $(grep -E 'bash "\$ROOT/tools/audit/seat/bus.sh"' "$B" | grep -v HPO_BUS_POSTER | grep -c HPO_BUS_STATE)"
echo "2c72 'dispatch 30' lines: $(grep -nE 'dispatch 30\b' "$B" | cut -d: -f1 | tr '\n' ' ') comment line: $(grep -n 'exercised on pull request 30 below' "$B" | cut -d: -f1)"
echo "ab51 row loop: $(grep -A0 -E '^  for n in 7 9 12' "$B")"
sed 's/^ROW_DIR=dev\/programme\/delivery$/ROW_DIR=elsewhere/' "$B" > "$W/bus_mut.sh"; mkdir -p "$W/m/tools/audit/seat"; cp "$T"/tools/audit/seat/*.sh "$W/m/tools/audit/seat/"; cp "$W/bus_mut.sh" "$W/m/tools/audit/seat/bus.sh"
mkdir -p "$W/m/tests"; cp "$T/tests/throwaway_git.sh" "$W/m/tests/"
echo "98e3 delivery_row --self-test beside a changed bus.sh ROW_DIR: $(cd "$W/m" && bash tools/audit/seat/delivery_row.sh --self-test 2>&1 | tail -1); bus.sh mentions in delivery_row self_test: $(sed -n '/self.test/,$p' "$T/tools/audit/seat/delivery_row.sh" | grep -c 'bus\.sh')"
