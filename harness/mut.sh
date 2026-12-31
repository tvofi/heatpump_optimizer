# mut.sh <tree>: each repaired predicate reverted alone in a clone; the wave check or the closeout self-test must go red, and the null must not
set -u; T=$1; W=$(mktemp -d); for i in 0 1 2 3; do git clone -q -s "$T" $W/$i; done; K=0
one() { local d=$W/$((K%4)); K=$((K+1)); job "$d" "$@" & }
job() { local d=$1; shift; git -C $d checkout -q -- .
  python3 - "$d/$2" "$3" "$4" <<'P' || { echo "$1: NOT APPLIED"; return; }
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1,s.count(a); open(p,'w').write(s.replace(a,b))
P
  (cd $d && eval "$5" > log 2>&1); local rc=$?; echo "$1: rc=$rc | $(grep -E '^ *FAIL' $d/log | grep -v deliberate | head -1 | cut -c1-150)"; }
J=.claude/workflows/audit-find.js; N='node tools/policy/check-wave-script.mjs'; C=tools/audit/seat/closeout.py; P='python3 tools/audit/seat/closeout.py --self-test'
one null $J 'const NO_BUNDLE' 'const NO_BUNDLE' "$N"
one retry-merge $J 'reports[s.id] = mergeReports(s, second, first, carry)' 'reports[s.id] = second' "$N"
one relaunch-merge $J 'for (const s of ALL_RUN) if (earlier[s.id]) reports' 'for (const s of []) if (earlier[s.id]) reports' "$N"
one zero-open $J '(c.universe < (lines ?? 1))' '(false)' "$N"
wait
one renumber $J 'return id ? { ...f, id, renumbered_from: f.id } : f' 'return f' "$N"
one shrank $J 'size(later, m) < size(earlier, m)' 'false' "$N"
one readback $J 'lost = await lostNow()
    if (lost.length) { log' 'if (lost.length) { log' "$N"
one unread-branch $J 'if (got.error || got.absent) throw' 'if (false) throw' "$N"
wait
one quiet-evidence $J 'if (!quiet) await leaveEvidence({}, true)' '' "$N"
one missing-open $J "defer.includes(s.id) ? 'deferred' : 'not reported'}\`); continue }" "defer.includes(s.id) ? 'deferred' : 'not reported'}\`); delete out[s.id]; continue }" "$N"
one twin-survivor $J 'Number(n) >= 71 ?' 'false ?' "$N"
one no-bundle $J 'BUNDLE_DIMS.has(s.dim) && !debugBundles.length ?' 'false ?' "$N"
wait
one ledger-gap $J '...(heldAgainst[s.id] ?? []).map(' '...[].map(' "$N"
one gate-only $J '|| !v.every(gateOnly)' '|| true' "$N"
one close-norow $C 'return "no row"' 'return ""' "$P"
one close-zero $C 'if u < 1:' 'if False:' "$P"
wait
one close-dim $C 'sorted(set(led) | set(scopes))' 'sorted(led)' "$P"
one close-accept $C 'if "no-bundle" not in c.accept_open:' 'if False:' "$P"
one close-short $C 'or x != u:' ':' "$P"
wait
rm -rf "$W"
