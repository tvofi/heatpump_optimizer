head=3b9ca3e490caf5870f0bac08ef07622ce790f18a
target=3b9ca3e490caf5870f0bac08ef07622ce790f18a
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=20be70fdd45cbabd0072ddd731be53d39fadcd5d
mutation rc=0 MUTATION TABLE PASSED (partial: 5 evaluated, 0 timed out, 5 not started for the budget, 0 exclusive tails cut) [CITED, not measured by this seat: see Mutation below]
structure rc=0
policy_lint rc=0
closure-no-copies rc=0
entities rc=0
VERDICT: PASS

Delta proof: holds. 8e4118e363 -> 3b9ca3e490 changes 17 files, all added pins under tests/mutation_ledger/killed_by/; none came from main. origin/main merged cleanly.

Mutation: the rc and table line are quoted from ref ciproxy/4860-3b9ca3e4 (commit 0b8f3cefb6), same head, main and merged tree, on the orchestrator's NOTE 3 not to repeat it. That table is partial by its own wording: 5 of 10 drawn mutants evaluated, 5 NOT RUN within the 120-minute budget (debugger.py:160, issues.py:104, services.py:1197, debugger.py:75, wood_fuel.py:477). This seat's own drive was stopped unfinished, with no table line: up to that point the null control had survived every driver tried and the baselines printed (env_drift, debug_collect, features_surface, structure, features) were rc=0 failed=0.

Measured by this seat: structure, policy_lint, closure no-copies, entities (3256 checks passed). entities was run with PYTHONPATH=tests/hastub, as its docstring, tests/run.sh and tests/README.md prescribe. Without it, it exits 1 with "No module named 'homeassistant'" (this seat's first attempt, and the rc=1 behind the earlier ref's FAIL): an invocation error, not a defect of the pull request.

Extra, on request: tests/features_model.py rc=0, 333 checks passed.

TOKENS input_tokens=45 output_tokens=10404 cache_creation_input_tokens=70672 cache_read_input_tokens=1963113 turns=24
METER started=2026-12-23T08:02:58Z finished=2026-12-23T09:26:24Z wall_s=5006 logs_bytes=351731 model=withheld (this session's rules keep model ids out of pushed files)
