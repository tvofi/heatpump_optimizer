head=07d9785dececf3333f72b786e49b3eab377b85af
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=5373714960d306eeb2196c5942d87688acf38759
run.sh rc=0 MODE: SCOPED -- 39 script(s) run, 5 scoped out.
selftests rc=1 83 selected steps + launch + unread; 84 rc=0, 1 rc=1 (corpus-mirror): launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

The one red is intermittent. Step corpus-mirror (python3 -I tools/audit/seat/corpus_mirror.py --self-test) failed in the replay, while run.sh shared the machine: mutant 'no answer is asked again' survived.
Re-run twice on the same tree, in sequence, after the replay had finished and with run.sh still going: rc=0 and rc=0. The cause was not established. The PR's diff changes no file under tools/. The brief's re-run rule covers tests/stress.py only, so the first rc stands.
run.sh scripts failed: 0 (every script exited 0). Its log also carries three lines starting FAIL, printed inside a script that exited 0: a3:roster, a3:orjson, a3:finite, over sensor.x and sensor.not_ours.
owed-reds rc=0 (print only)
Self-tests ran in a second worktree at the same commit, because policy-lint-mutants writes into the checkout run.sh reads. regret-oracle ran with PY set to a fresh venv in place of setup-python.

## corpus-mirror log, last 60 lines
```
ok   mutant killed: ancestors (by 'a member that is the directory itself')
ok   mutant killed: archive boundary (by 'a member that cannot be read')
ok   mutant killed: archive boundary, zipfile's own (by 'its deflate stream is corrupt is recorded as refused')
ok   mutant killed: memory is the host's (by 'memory running out')
ok   mutant killed: unreadable member (by 'a member that cannot be read')
ok   mutant killed: unreadable archive (by 'open as no archive')
ok   mutant killed: host write raised (by 'a write fails with no OSError')
ok   mutant killed: host write not a rule (by 'its file system is full')
ok   mutant killed: partial removed (by 'what was written before it is removed')
ok   mutant killed: partial of a refused removed (by 'a member that cannot be read')
ok   mutant killed: read once (by 'a later pass downloads none of them again')
ok   mutant killed: host failure caught (by 'its file system is full')
ok   mutant killed: memory failure caught (by 'memory running out')
ok   mutant killed: host failure is no answer (by 'its file system is full')
ok   mutant killed: kept answer listed (by 'still lists it not_reached')
ok   mutant killed: an archive of no file (by 'archives null: nested files')
ok   mutant killed: name cap (by 'past the length cap')
ok   mutant killed: name at the cap (by 'one at the cap extracts')
ok   mutant killed: refusal recorded (by 'is recorded as refused')
FAIL mutant killed: no answer is asked again (by 'is read again by the next')
ok   mutant killed: an answer is kept (by 'reads no answered unit again')
ok   mutant killed: refused is an answer (by 'a refused archive is an answer')
ok   mutant killed: gone is an answer (by 'an asset found gone is an answer')
ok   mutant killed: an error is no answer (by 'is read again by the next')
ok   mutant killed: judged whole (by 'nothing of them is extracted')
ok   mutant killed: site prefix (by 'stays on the site's own prefix')
ok   mutant killed: owner-only files (by 'the files are owner-only')
ok   mutant killed: new pass (by 're-reads every list')
ok   mutant killed: pages of a shorter list (by 'counts only the pages this pass')
ok   mutant killed: S2 depth one (by 'one depth-1 fetch of main')
ok   mutant killed: S2 main only (by 'one depth-1 fetch of main')
ok   mutant killed: S2 fetch failure (by 'a fetch of main that fails')
ok   mutant killed: S3 open asked (by 'asks open items only')
ok   mutant killed: S3 closed dropped (by 'asks open items only')
ok   mutant killed: S3 re-read each pass (by 'present state again')
ok   mutant killed: S4 open alerts (by 'ask open alerts only')
ok   mutant killed: zip extracted (by 'extracted once')
ok   mutant killed: scope line (by 'exactly one current state line')
ok   mutant killed: scope cursor (by 'resumes nothing')
ok   mutant killed: scope corpus cleared (by 'resumes nothing')
ok   mutant killed: scope manifest reset (by 'leaves a manifest holding none of them')
ok   mutant killed: wiki depth one (by 'one depth-1 fetch of the wiki's HEAD')
ok   mutant killed: review-thread body (by 'review-thread comment node asks body')
ok   mutant killed: prune after S2 (by 'not the first pass's tip')
ok   mutant killed: prune run (by 'followed by a gc --prune=now')
ok   mutant killed: prune failure reported (by 'a gc that fails is exactly one not_reached line')
ok   mutant killed: prune exit code read (by 'a gc that succeeds is none')
ok   mutant killed: wiki pruned (by 'then its prune')
ok   mutant killed: assets kept dropped (by 'dropped from the kept answers')
ok   mutant killed: asset files dropped (by 'dropped from the kept answers')
ok   mutant killed: releases drop gated (by 'a failed releases list')
ok   mutant killed: issues drop gated (by 'a failed issue list')
ok   mutant killed: releases kept said (by 'a failed releases list')
ok   mutant killed: issues kept said (by 'a failed issue list')
ok   mutant killed: list failure recorded (by 'a failed releases list')
ok   mutant killed: list failure ends the walk (by 'stays failed on a resume')
ok   mutant killed: list failure read (by 'a failed releases list')
ok   mutant killed: list failure reset (by 'the next whole list drops again')
ok   mutant killed: scope cursor reset (by 'resumes nothing')
corpus_mirror self-test: FAIL mutant no answer is asked again
```
TOKENS input_tokens=81 output_tokens=22546 cache_creation_input_tokens=118708 cache_read_input_tokens=3267788 turns=41
METER started=2026-12-23T03:12:57Z finished=2026-12-23T04:32:58Z wall_s=4801 logs_bytes=3061648 model=withheld
