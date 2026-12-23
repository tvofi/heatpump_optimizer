head=992ff1e9958a625f045f6835ab503929c556854d
target=HEAD
main=7aaeca63f4714c93fc586e68efb0b3bde8ec762a
merged-tree=751bfdf4ea13ae4da354a4cdd47ed6901a90b6a9
run.sh rc=0 MODE: SCOPED -- 7 script(s) run, 37 scoped out.
selftests rc=0 governance.yml instrument-self-tests replay, scope FULL: 137 step(s) run, 0 failed; skipped only uses:/trace-only steps (step0, step1, strace, regret-oracle-python, drift, step141, step142)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes (not part of the verdict lines):
- merge: origin/main merged cleanly into HEAD (ledger driver resolved tests/closures.json; class_ratchet merged as a set, 743 entries).
- owed-reds rc=0 (printed for record).
- replay order: scope, then launch, then the rest. launch reads selftest-scope.txt, which scope writes, so launch cannot run first; the bg waiters failed when launch ran first (replay fault, re-run).
- observed flake: an earlier replay (concurrent with the gate) recorded verdict-bus rc=1: 1 of 270 checks, "FAIL null control: a dead holder's lock is taken over and released (P354)". The clean replay recorded verdict-bus rc=0. Not triaged further; flagged for the orchestrator.
- run.sh log contains FAIL-prefixed lines inside harness output (e.g. "FAIL a3:roster"); run.sh rc=0; not triaged by this seat.
- stress: run.sh completed its alone-run phase within the gate; no separate stress re-run by this seat.
- no change made to the PR; no comment posted; no branch of the PR pushed.

TOKENS input_tokens=438 output_tokens=98707 cache_creation_input_tokens=595876 cache_read_input_tokens=22863699 turns=218
METER started=2026-12-23T00:18:17Z finished=2026-12-23T02:56:17Z wall_s=9480 logs_bytes=3448189 model=claude-haiku-5-5
