#!/usr/bin/env bash
# finish.sh -- what is left of round 12's records once the two product merges are on main.
#
#   finish.sh records --late N:SHA --batch N:SHA [--last N:SHA] --records N [--push]        after the product merges, before the records merge
#   finish.sh tag     --late N:SHA --batch N:SHA [--last N:SHA --parts P,..] --records N    after the records merge: notes, stamp trial; stamps nothing
#   --last: one more product pull request merged after --batch. --parts: which of its sentences the notes keep (speed, readme, hold, notice); none: --parts none
#   --late may also be the head of a pull request that reached main inside --batch, without a merge commit of its own: give that head's SHA.
#
# N is a pull request number, SHA its merge commit on main. Open the records pull request as a draft early: its number is needed for its own row.
# Options (environment): BRANCH=handoff-wip/r12-m4-ready  MAIN=origin/main  ROSTER=origin/handoff/audit-r12-roster  REMOTE=origin
#   OUT=<work folder, default ../finish-r12>  NOTES=<NOTES-v12.md, default beside this file>  OBJ_REUSE=1 (keep a finished objective run of the same main)
#   ALL=1 runs entities.py, doc_claims.py and the whole objective here even when main after the batch is the rehearsed tree
#   QUICK=1 leaves out the three long checks and therefore never passes
# Without --push nothing leaves this clone. --push writes BRANCH only, as a fast-forward. It never writes main, the roster branch, a tag or an issue.
# Exit 0 all done and every check passed; 1 a check failed (named); 2 refused before anything was written.
{
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(git rev-parse --show-toplevel); cd "$REPO"
BRANCH=${BRANCH:-handoff-wip/r12-m4-ready} MAIN=${MAIN:-origin/main} ROSTER=${ROSTER:-origin/handoff/audit-r12-roster} REMOTE=${REMOTE:-origin}
OUT=${OUT:-$(dirname "$REPO")/finish-r12} NOTES=${NOTES:-$HERE/NOTES-v12.md} RF=dev/programme/rosters/wave-r12-groups.json
REHEARSED=f89b891b0bfd8efc74bfcecec1c5b99a631ff6ab   # the joined batch this was tried on, its whole suite of record checks included
mode=${1:-}; shift || true; late= batch= final= rec= parts= push=
while [ $# -gt 0 ]; do case $1 in --late) late=$2; shift 2;; --batch) batch=$2; shift 2;; --last) final=$2; shift 2;; --parts) parts=$2; shift 2;; --records) rec=$2; shift 2;; --push) push=1; shift;; *) echo "REFUSE: $1"; exit 2;; esac; done
[[ $mode =~ ^(records|tag)$ && $late =~ ^[0-9]+:[0-9a-f]{7,40}$ && $batch =~ ^[0-9]+:[0-9a-f]{7,40}$ && $rec =~ ^[0-9]+$ && ( -z $final || $final =~ ^[0-9]+:[0-9a-f]{7,40}$ ) && $parts =~ ^((speed|readme|hold|notice|none)(,(speed|readme|hold|notice))*)?$ ]] || { sed -n 2,17p "$0"; exit 2; }
[ "$rec" != "${late%%:*}" ] && [ "$rec" != "${batch%%:*}" ] && [ "$rec" != "${final%%:*}" ] || { echo "REFUSE: --records names a product merge"; exit 2; }
[[ $mode != tag || -z $final || -n $parts ]] || { echo "REFUSE: tag with --last needs --parts (speed, readme, hold, notice, or none)"; exit 2; }
T0=$SECONDS; bad=0; did() { printf '%3d min %02d s  %s\n' $(( (SECONDS-T0)/60 )) $(( (SECONDS-T0)%60 )) "$*"; }; fail() { bad=1; did "FAILED: $*"; }
export GIT_AUTHOR_NAME=hpo-fixer GIT_COMMITTER_NAME=hpo-fixer GIT_AUTHOR_EMAIL=70032254+tvofi@users.noreply.github.com GIT_COMMITTER_EMAIL=70032254+tvofi@users.noreply.github.com
eval "$(bash .claude/hooks/session-start.sh --env-lines)"; unset BASH_ENV
git fetch -q "$REMOTE" "+refs/heads/main:refs/remotes/$MAIN" "+refs/heads/${ROSTER#*/}:refs/remotes/$ROSTER" "+refs/heads/$BRANCH:refs/remotes/$REMOTE/$BRANCH" "+refs/heads/probe/pre-t-m4-objective:refs/remotes/$REMOTE/probe/pre-t-m4-objective"
[ $mode != records ] || ! git log --first-parent --format=%s "$MAIN" | grep -E "Merge pull request #$rec |\(#$rec\)$" > /dev/null || { echo "REFUSE: #$rec is merged already"; exit 2; }
mkdir -p "$OUT"/{log,sum}; OUT=$(cd "$OUT" && pwd); rm -f "$OUT"/sum/*

# the product merges are what the caller says they are
tag_prev=$(git describe --tags --abbrev=0 --match 'v[0-9]*' --first-parent "$MAIN")
carried=
for p in "batch:$batch" "late:$late" ${final:+"final:$final"}; do IFS=: read -r what n s <<< "$p"
  s=$(git rev-parse -q --verify "$s^{commit}") || { echo "REFUSE: ${what/final/last}: no such commit here"; exit 2; }
  if grep -qx "$s" <<< "$(git log --first-parent --format=%H "$MAIN")" && grep -qE "(Merge pull request #$n |\(#$n\))" <<< "$(git show -s --format=%B "$s")"; then :
  elif [ $what = late ] && git merge-base --is-ancestor "$s" "$batch_s" && ! git merge-base --is-ancestor "$s" "$tag_prev"; then
    h=$(gh api "repos/tvofi/heatpump_optimizer/pulls/$n" --jq .head.sha) || { echo "REFUSE: late: cannot read the head of #$n"; exit 2; }
    [ "$h" = "$s" ] || { echo "REFUSE: late: ${s:0:10} is inside the batch but is not the head of #$n (${h:0:10})"; exit 2; }; carried=1
  elif grep -qx "$s" <<< "$(git log --first-parent --format=%H "$MAIN")"; then echo "REFUSE: ${what/final/last}: ${s:0:10} does not name #$n"; exit 2
  else echo "REFUSE: ${what/final/last}: ${s:0:10} is not a merge on $MAIN$([ $what != late ] || echo ", nor the head of #$n carried by the batch")"; exit 2; fi
  printf -v "${what}_n" %s "$n"; printf -v "${what}_s" %s "$s"; done
[ -z "$final" ] || git merge-base --is-ancestor "$batch_s" "$final_s" && { [ -z "$final" ] || [ "$final_s" != "$batch_s" ]; } || { echo "REFUSE: last: #$final_n did not merge after #$batch_n"; exit 2; }
end_s=${final_s:-$batch_s}   # main after the last product merge
did "the product merges are on $MAIN: #$late_n ${late_s:0:10}${carried:+ (carried by #$batch_n)}, #$batch_n ${batch_s:0:10}${final:+, #$final_n ${final_s:0:10}}; window from $tag_prev"
d=$(git diff --name-only "$REHEARSED" "$MAIN" | wc -l); same=; [ "$d" != 0 ] || same=1; [ -z "${ALL:-}" ] || same=; [ "$d" = 0 ] && did "main is the rehearsed tree" || did "NOTE: main differs from the rehearsed tree in $d file(s): read them against NOTES-v12.md (git diff --stat ${REHEARSED:0:10} $MAIN)"
L=$OUT/log
r() { n=$1; shift; s=$SECONDS; rc=0; "$@" > "$L/$n.txt" 2>&1 || rc=$?; echo "$rc $((SECONDS-s))" > "$OUT/sum/$n"; }   # a failing check must leave its result under set -e
rc_of() { cut -d' ' -f1 "$OUT/sum/$1" 2>/dev/null || echo none; }
judge() { for n in "$@"; do if [ "$(rc_of "$n")" = 0 ]; then did "ok $n ($(cut -d' ' -f2 "$OUT/sum/$n") s)"; else fail "$n (rc $(rc_of "$n")): $(tail -n 1 "$L/$n.txt" 2>/dev/null | cut -c1-200)"; fi; done; }   # by name: a check that left nothing fails
fresh() { git worktree remove --force "$OUT/$1" 2>/dev/null || true; git worktree prune; git worktree add -q --detach "$OUT/$1" "$2"; }
# marks <file...>: prints every marked place left; the stamp does not see them
marks() { grep -nHE '\[(FIGURE|PR-[A-Z]+|PART-[A-Z]+|SHA|SHA-[A-Z]+|TBD|TODO|XX+)\]' "$@" || true; }

if [ "$mode" = records ]; then
  W=$OUT/records; fresh records "$REMOTE/$BRANCH"; fresh main "$MAIN"; cd "$W"; tip=$(git rev-parse HEAD)
  # the README lines moved into the last product pull request: the records give them up before main comes in
  if [ -n "$final" ] && git show "$MAIN:README.md" | grep -q "^Twenty of the entities below" && ! git diff --quiet "$REHEARSED" HEAD -- README.md; then
    git checkout -q "$REHEARSED" -- README.md; git commit -q -m "docs(r12): the README lines are in #$final_n"; did "README lines are on main with #$final_n: taken out of the records"; fi
  git merge -q --no-edit -m "docs(r12): take main in after the last product merges" "$MAIN" > "$OUT/log/merge.txt" 2>&1 || { cat "$OUT/log/merge.txt"; echo "REFUSE: main does not merge clean into $BRANCH; join by hand"; exit 2; }
  did "took $MAIN in"

  # the objective record: the long one, beside everything else
  ( cd "$OUT/main"; git -C "$REPO" show "$(git -C "$REPO" rev-parse f573b95b99)":objective_r12.py > "$OUT/objective_r12.py"
    # regret, operation and generality read the tree alone: on the rehearsed tree their logs are taken from the rehearsal, beside this file
    if [ -n "$same" ] && [ -d "$HERE/objective-logs" ]; then mkdir -p "$OUT/objective/logs"; cp "$HERE"/objective-logs/{regret,operation,generality}.txt "$OUT/objective/logs/"; OBJ_REUSE=1; fi
    if [ -n "${OBJ_REUSE:-}" ] && [ -z "$same" ] && [ "$(cat "$OUT/objective.main" 2>/dev/null)" != "$(git rev-parse HEAD)" ]; then OBJ_REUSE=; fi
    git rev-parse HEAD > "$OUT/objective.main"
    [ -n "${QUICK:-}" ] || r objective python3 "$OUT/objective_r12.py" --repo . --out "$OUT/objective" --roster "$ROSTER" --jobs 2 ${OBJ_REUSE:+--reuse} ) &

  # delivery rows of every merge in the window, then this pull request's own
  python3 - "$MAIN" "$tag_prev" > "$OUT/merges.json" <<'P'
import json, re, subprocess, sys
out = []
for rec in subprocess.run(["git", "log", "--first-parent", "--format=%H%x1f%s%x1f%b%x1e", f"{sys.argv[2]}..{sys.argv[1]}"], capture_output=True, text=True, check=True).stdout.split("\x1e"):
    if not rec.strip(): continue
    sha, s, b = rec.strip().split("\x1f"); m = re.match(r"Merge pull request #(\d+) from [^/]+/(\S+)", s); q = re.search(r"\(#(\d+)\)$", s)
    if m: out.append(dict(number=int(m[1]), merge_sha=sha, title=next((l for l in b.splitlines() if l.strip()), m[2]).strip(), head_ref=m[2], state="MERGED"))
    elif q: out.append(dict(number=int(q[1]), merge_sha=sha, title=s[:q.start()].strip(), head_ref="", state="MERGED"))
print(json.dumps(out, indent=1))
P
  if [ -n "$carried" ]; then   # no merge commit of its own, so no first-parent line: its row takes the batch's merge
    gh api "repos/tvofi/heatpump_optimizer/pulls/$late_n" > "$OUT/late.json"
    python3 - "$OUT/merges.json" "$OUT/late.json" "$late_n" "$batch_s" "$batch_n" <<'P'
import json, sys
f, j, n, s, b = sys.argv[1:]; m = json.load(open(f)); p = json.load(open(j))
m.append(dict(number=int(n), merge_sha=s, title=f"{p['title']}, on main inside pull request {b}", head_ref=p["head"]["ref"], state="MERGED"))
json.dump(m, open(f, "w"), indent=1)
P
  fi
  python3 tools/audit/seat/record_row.py --plan --merges-file "$OUT/merges.json" --roster-ref "$ROSTER" > "$OUT/plan.json"
  python3 tools/audit/seat/record_row.py --apply --plan-file "$OUT/plan.json" --root . > "$OUT/log/rows.txt"
  # Its merge is not of the record class (README, dev/audit), so the stamp asks for its row, and a row that says **open** is refused once it has merged.
  own=dev/programme/delivery/$rec.md; [ -e "$own" ] || echo "- [#$rec](https://github.com/tvofi/heatpump_optimizer/pull/$rec) — the records of round 12's close; this row lands with its own merge." > "$own"
  did "delivery rows: $(tr '\n' ' ' < "$OUT/log/rows.txt")and #$rec's own"

  # the roster of the round branch, its citations turned to the archive tags the closeout makes
  git show "$ROSTER:$RF" > "$RF"; git add -A; git commit -q -m "docs(r12): delivery rows of the last merges, and the roster at $(git rev-parse --short=10 "$ROSTER")"
  python3 - "$RF" "$REMOTE" > "$OUT/log/retarget.txt" 2>&1 <<'P' || fail "retarget: see log/retarget.txt"
import argparse, json, re, subprocess, sys
sys.path.insert(0, "tools/audit/seat")
import closeout, prune_refs
f, remote = sys.argv[1:]
a = argparse.Namespace(repo="tvofi/heatpump_optimizer", remote=remote, main="HEAD", checkout=".", roster_file=f, seats_root=[], orch_root="/nonexistent", keep_orch=[], report_dir=".", issues_file="", successor=3394, verdicts_drained=False, apply=False)
c = closeout.Ctx(a, json.load(open(f)))
doomed = [x for v, x, _ in closeout.plan_refs(c)["actions"] if v == "delete"]
s = open(f, encoding="utf-8").read(); elsewhere = []; hits = closeout.cited_refs(c, doomed)
for ref, paths in sorted(hits.items(), key=lambda r: -len(r[0])):
    elsewhere += [f"{ref} in {p}" for p in paths if p != f]
    s, n = re.subn(r"(?<![\w./-])" + re.escape(ref) + r"(?![A-Za-z0-9_]|[./-]+[A-Za-z0-9_])", prune_refs.archive_tag(ref), s); print(f"{n:3} {ref}")
json.loads(s); open(f, "w", encoding="utf-8").write(s)
subprocess.run(["git", "commit", "-q", "-am", "docs(r12): the roster cites the archive tags of the branches the closeout deletes"], check=bool(hits))
left = closeout.cited_refs(c, doomed); print(f"doomed {len(doomed)}, cited {len(hits)}, left bare {len(left)}")
for e in elsewhere: print("ELSEWHERE", e)
sys.exit(bool(left))
P
  did "roster citations: $(tail -n 1 "$OUT/log/retarget.txt")"

  # the four state documents, the edited places kept as pointers
  gh api 'repos/tvofi/heatpump_optimizer/pulls?state=open&per_page=100' --jq '[.[]|{number,head:.head.ref,state:"OPEN"}]' > "$OUT/pr.json"
  python3 tools/audit/seat/state_docs.py --roster-ref "$ROSTER" --pr-state "$OUT/pr.json" --mirror "$OUT/state" > "$OUT/log/state.txt" 2>&1 || fail "state_docs.py: see log/state.txt"
  python3 - "$OUT/state" dev/archive/rounds/round12/state <<'P' || fail "state documents: a pointer has no place any more"
import pathlib, sys
new, old = map(pathlib.Path, sys.argv[1:])
def cut(s, a, b): i = s.index(a); return i, s.index(b, i)
def swap(name, a_new, a_old, b, note):
    n, o = (new / name).read_text(), (old / name).read_text(); i, j = cut(n, a_new, b); k, l = cut(o, a_old, b)
    n = n[:i] + o[k:l] + n[j:]; h = n.split("\n"); h[1] += note; (old / name).write_text("\n".join(h))
swap("NEXT-SESSION-PROMPT.md", "Worktrees in flight", "A group's own `resume.branch`", "## Resume steps", " Then edited: the branch list and the round 13 index are pointers.")
swap("RESUME-CURRENT.md", "## Open pull requests", "## Open pull requests", "## Ready next", " The pull-request table is replaced by the command that reads it.")
for f in ("FLOW-BOARD.md", "PLAN-TABLE.md"): (old / f).write_text((new / f).read_text())
P
  head_s=$(git rev-parse "$MAIN")
  sed -i "s/^updated-for: .*/updated-for: $head_s/" dev/programme/HANDOVER.md
  did "state documents at roster $(git rev-parse --short=10 "$ROSTER"), HANDOVER at ${head_s:0:10}"

  git add -A; git diff --cached --quiet || git commit -q -m "docs(r12): state documents and handover after the last product merges"
  before=$(git rev-parse HEAD); fresh check "$before"

  # the checks run on this commit beside the objective run, which adds two data files at the end
  ( cd "$OUT/check"; export PYTHONPATH=$PWD/tests:$PWD/tests/hastub
    r brief_lint node tools/policy/brief_lint.mjs & r policy_lint node tools/policy/policy_lint.mjs & r policy_budgets node tools/policy/policy_lint.mjs --budgets & r rules_sync node tools/policy/rules_sync.mjs --check &
    r claims python3 tests/env_drift.py --claims-only "$MAIN" & r class_ratchet python3 tests/class_ratchet.py & r scopes python3 -I tools/audit/check_scopes.py --repo . --ref HEAD &
    [ -n "${QUICK:-}$same" ] || r entities python3 tests/entities.py &
    [ -n "${QUICK:-}$same" ] || r doc_claims python3 tests/doc_claims.py & wait ) &
  did "objective run and checks side by side"; wait
  long=objective; if [ -z "$same" ]; then long="$long entities doc_claims"; elif [ -z "${QUICK:-}" ]; then did "entities.py and doc_claims.py are left to GitHub's tests / fast; RESULT.md says how they stood on this tree in the rehearsal"; fi
  [ -z "${QUICK:-}" ] || { long=; fail "QUICK: objective, entities and doc_claims were not run"; }
  if [ "$(rc_of objective)" = 0 ]; then
    sed 's/ (this folder.s operation.tsv; not in the tree yet)/ (this folder'"'"'s operation.tsv)/' "$OUT/objective/OBJECTIVE.json" > dev/audit/yardstick/round12/OBJECTIVE.json
    cp "$OUT/objective/operation.tsv" dev/audit/rounds/round12/product-reads/operation.tsv; python3 -c 'import json; json.load(open("dev/audit/yardstick/round12/OBJECTIVE.json"))'
    git add -A; git diff --cached --quiet || git commit -q -m "docs(r12): objective record at main after the last product merges"
    did "objective: $(grep -E '^[a-z_]+: ' "$L/objective.txt" | grep -v NO-READ | tr '\n' ';')"
  fi
  judge $long brief_lint policy_lint policy_budgets rules_sync claims class_ratchet scopes
  mapfile -t D < <(git diff --name-only "$before" HEAD); if [ ${#D[@]} -gt 0 ]; then python3 tests/closure.py select --files "${D[@]}" > "$L/select.txt" 2>&1 || true
    did "the ${#D[@]} file(s) added after the checks select: $(grep -m1 'MODE:' "$L/select.txt")"; fi
  mapfile -t F < <(git diff --name-only --diff-filter=d "$MAIN" HEAD); m=$(marks "${F[@]}"); [ -z "$m" ] && did "no marked place in the ${#F[@]} files of the records" || fail "marked places left: $m"
  u=$(git diff "$MAIN" HEAD | grep -nE '^\+.*(\bTBD\b|\bTODO\b|<PR number>)' || true); [ -z "$u" ] && did "no unbracketed placeholder in the added lines" || fail "unbracketed placeholder(s): $(cut -c1-200 <<< "$u")"
  p=$(git diff "$MAIN" HEAD | grep -cE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])' || true); [ "$p" = 0 ] && did "no machine path" || fail "$p added line(s) with a machine path"
  c=$(git diff --name-only "$MAIN" HEAD -- custom_components tests tools .github blueprints | wc -l); [ "$c" = 0 ] && did "no code, test or tool in the records" || fail "$c file(s) of code, tests or tools"
  git diff --quiet "$MAIN" HEAD -- README.md && did "no README in the records" || did "NOTE: the records carry README.md, a product file: GitHub runs the product jobs and the push is a full run"
  git diff --stat "$tip" HEAD | tail -n 1
  if [ -n "$push" ]; then [ $bad = 0 ] && git push -q "$REMOTE" "HEAD:refs/heads/$BRANCH" && did "pushed $(git rev-parse HEAD) to $BRANCH" || fail "not pushed"
  else did "ready at $(git rev-parse HEAD) in $W; run again with --push OBJ_REUSE=1, or push that commit"; fi
else
  rs=$(grep -m1 -E "Merge pull request #$rec |\(#$rec\)$" <<< "$(git log --first-parent --format='%H %s' "$MAIN")" | cut -d' ' -f1) || true
  [ -n "$rs" ] || { echo "REFUSE: #$rec is not merged on $MAIN"; exit 2; }; did "the records merged as ${rs:0:10}"
  fresh main "$MAIN"; cd "$OUT/main"
  readme=; git diff --quiet "$rs^1" "$rs" -- README.md || readme=" and corrects sentences in the README"
  python3 - "$NOTES" "$batch_n" "$late_n" "$rec" "${final_n:-}" "$parts" "$readme" <<'P'
import pathlib, re, sys
n, b, l, r, f, parts, readme = sys.argv[1:]; t = pathlib.Path(n).read_text().replace("[README-IF-RECORDS]", readme)
keep = set(parts.split(",")) - {"none", ""} if f else set()
for p in ("speed", "readme", "hold", "notice"):
    mark = f"[PART-{p.upper()}] "
    assert not keep & {p} or mark in t, f"the notes have no sentence for part {p}"
    t = t.replace(mark, "") if p in keep else "".join(x for x in t.splitlines(True) if mark not in x)
if not f: t = "".join(x for x in t.splitlines(True) if "[PR-LAST]" not in x)
for k, v in (("[PR-BATCH]", b), ("[PR-LATE]", l), ("[PR-RECORDS]", r)) + ((("[PR-LAST]", f),) if f else ()):
    t = t.replace(k, "#" + v); assert f"\n- #{v} " in t, f"the notes have no line for #{v}"
p = pathlib.Path("RELEASE_NOTES.md"); old = p.read_text(); assert not old.startswith("## v12"), "the notes are there already"
p.write_text(t.rstrip("\n") + "\n\n" + old)
P
  m=$(marks RELEASE_NOTES.md); [ -z "$m" ] && did "notes in $OUT/main/RELEASE_NOTES.md, no marked place left" || fail "marked places left: $m"
  export PYTHONPATH=$PWD/tests:$PWD/tests/hastub; 
  r stamp python3 tools/release/stamp.py --round-close 12 --title "Round 12" --dry-run --no-flush & r claims_rule7 python3 tests/env_drift.py --claims-only "$tag_prev" & r ledger python3 -I tools/audit/seat/loop_ledger.py --require-recorded --round 12 --roster-ref "$ROSTER" &
  r check_scopes python3 -I tools/audit/check_scopes.py --repo . --round 13 & wait
  if [ "$(rc_of stamp)" != 0 ] && grep -q "rule 2" "$L/stamp.txt"; then
    did "the stamp waits for main's run: $(grep -m1 'rule 2' "$L/stamp.txt" | cut -c1-200)"; r stamp python3 tools/release/stamp.py --round-close 12 --title "Round 12" --dry-run --no-flush --allow-red
    [ "$(rc_of stamp)" != 0 ] || did "every other rule of the stamp passes"; bad=1; fi
  did "round 13's own evaluation, no part of this tag: $(tail -n 1 "$L/check_scopes.txt")"
  judge claims_rule7 ledger stamp
  [ $bad = 0 ] && did "stamp from $OUT/main: python3 tools/release/stamp.py --round-close 12 --title \"Round 12\" --push --push-key <key>"
fi
did "end"; exit $bad
}
