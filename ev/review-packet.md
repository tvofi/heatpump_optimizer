# Review packet #4277
head: 0d5a2f3556d9e6467cd614480b2c25450a83013a
base: 72445a43ec218bdd3660a3439ce779401a98119b

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=151094510531 success
arch-score / arch-score id=151094442612 success
budget-raise-gate / budget-raise-gate id=151094442775 success
cancel-superseded id=151094036017 success
codeql id=151094314280 skipped
codeql / Analyze (actions) id=151094442560 success
codeql / Analyze (javascript-typescript) id=151094442633 success
codeql / Analyze (python) id=151094442597 success
gate id=151094909062 failure
governance id=151094314111 skipped
governance / env-matrix id=151094442627 in_progress
governance / instrument-self-tests id=151094442628 in_progress
governance / policy-docs id=151094442634 success
governance / record id=151094443554 skipped
governance / wave-script id=151094442607 success
hassfest id=151094314323 skipped
hassfest / hassfest id=151094442593 success
kernel-points id=151094444424 skipped
pr-contract id=151094910087 skipped
prelude id=151094035773 success
sweep-self id=151095387609 skipped
tests id=151094315111 skipped
tests / arch-instrument id=151095027332 success
tests / briefs id=151094442608 success
tests / browser id=151095027331 success
tests / closure-scope id=151094442691 success
tests / closures id=151095027262 in_progress
tests / coverage id=151095027308 success
tests / coverage-ratchet id=151095625247 success
tests / fast (3.14, 1/2) id=151095027313 in_progress
tests / fast (3.14, 2/2) id=151095027382 success
tests / graders-head-copy id=151095625303 in_progress
tests / mutation id=151094442743 success
tests / mutation-autofix id=151095153171 skipped
tests / mutation-pins id=151095152179 skipped
tests / nightly-ha id=151095029387 skipped
tests / nightly-status id=151094442728 success
tests / replay id=151095028482 skipped
tests / typing id=151095027301 success
validate id=151094313920 skipped
validate / validate-hacs id=151094442616 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4277's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `gate` is not named in ## Red checks
required-red: required context `gate` concluded failure at 0d5a2f3556d9e6467cd614480b2c25450a83013a (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4277's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 151094442628: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         bash tools/pr/prepr.sh --self-test
             `tools/pr/prepr.sh` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  unverified git archive ab8a7ce20167978ebfe286e569071f9e9b19a1cb
             `git archive` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         tools/pr/prepr.sh
             `tools/pr/prepr.sh` is in the tree at this head
  ok         python3 tests/mutation_table.py --pin-killed --base origin/main
             `tests/mutation_table.py` is in the tree at this head
  unverified python3 vacuous_probe.py --repo . --head HEAD --base <merge-base>
             `vacuous_probe.py` does not look like a path in this tree

FIGURES: 5 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4277.md b/dev/programme/delivery/4277.md
new file mode 100644
index 0000000000..cbea1135fb
--- /dev/null
+++ b/dev/programme/delivery/4277.md
@@ -0,0 +1 @@
+- [#4277](https://github.com/tvofi/heatpump_optimizer/pull/4277) — **open**, prepr --self-test: the 6d fixture's origin/main re-records structure budgets at its own tree (body_push zz-lint) (-)
diff --git a/tools/pr/prepr.sh b/tools/pr/prepr.sh
index 4e884ae846..e2210d180f 100755
--- a/tools/pr/prepr.sh
+++ b/tools/pr/prepr.sh
@@ -3327,11 +3327,19 @@ EOF
   # comment in a selectable script) must stay quiet, and each red the
   # predictor names is planted alone on its own branch and must trip it with
   # its own PREDICT line -- R9-RO-11's perturbation, one arm per class.
+  # The fixture's origin/main re-records tests/structure_budgets.json at its own
+  # tree: body_push's review packet runs tests/structure.py on each zz-lint head
+  # merged with it, so a host checkout over a budget (a PR's merge ref) refused
+  # every body push the block expects to land (r11-hotfix-prepr-selftest-zzlint).
+  # The table is breached first (class_excess_loc 0), so every host takes the
+  # over-budget path and the re-record is exercised wherever this runs.
   PDX=$(mktemp -d)
   (throwaway_git_clone -q --shared . "$PDX/r" && cd "$PDX/r" \
     && $G checkout -q --detach && $G checkout -q -b pfork \
     && git update-ref refs/remotes/origin/main pfork \
     && cp "$OLDPWD/tools/pr/ci_predict.py" tools/pr/ci_predict.py \
+    && python3 -c "import json,pathlib as P;p=P.Path('tests/structure_budgets.json');t=json.loads(p.read_text());t['class_excess_loc']=0;s=json.dumps(t);p.write_text(s);P.Path('$PDX/breached.json').write_text(s)" \
+    && python3 tests/structure.py --record --allow-regression="prepr self-test fixture: the host tree's ratchet verdict is not under test" \
     && $G add -A && $G commit -qm predictor --allow-empty \
     && git update-ref refs/remotes/origin/main HEAD \
     && $G checkout -q -b pnull && echo "# a comment" >> tests/wood_advisor.py && $G commit -qam pnull \
@@ -3372,6 +3380,8 @@ EOF
     && python3 -c "import pathlib as P;p=P.Path('custom_components/heatpump_optimizer/away.py');t=p.read_text();o='    return stored_instant(value, dt_util.DEFAULT_TIME_ZONE)\\n';assert o in t;p.write_text(t.replace(o,o[:-1]+' or None\\n'))" \
     && $G commit -qam pstale \
     && $G checkout -q -b pstaleun pstale && echo "# a comment" >> tests/wood_advisor.py && $G commit -qam pstaleun) >/dev/null 2>&1
+  python3 -I -c "import json,sys;sys.exit(json.load(open(sys.argv[1]))['class_excess_loc'] != 0)" "$PDX/breached.json" 2>/dev/null
+  st $? 0 "the fixture's origin/main is cut from a breached budget table, so its re-record runs on every host (the body_push block's precondition)"
   predict_at() { (cd "$PDX/r" && git checkout -q "$1" && predict_line origin/main 2>&1 >/dev/null; echo "rc=$?"); }
   got=$(predict_at pnull); st "$(tail -1 <<<"$got")" rc=0 "6d stays quiet on a comment in a selectable script (null control)"
   got=$(predict_at porphan); grep -q 'PREDICT tests / fast (3.14) .*UNCLASSIFIED custom_components/heatpump_optimizer/zz_planted.py' <<<"$got"

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
