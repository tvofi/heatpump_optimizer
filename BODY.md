R11-CI-MUTATION-BUDGET: the nightly mutation drain is planned once and dealt by measured cost, and a change gate runs a nightly lane only when its inputs moved; carry 0's one-way unpinned total lands with it.

**Part 1, the drain budget (owner order 2026-12-02).** Each `mutation-ledger` shard ran every driver's traced baseline and the null control before its first mutant, and drew `--max 80` sites. A new `mutation-ledger-plan` job (`tests/mutation_table.py --make-plan`) pays those runs once, then deals the night's whole anchors in drain order to the least-loaded of the four shards while the sweep `drive_pool` charges at admission (`anchor_cost`: every shared driver's measured pool seconds, less each pair its traced baseline shows cannot kill) fits the shard's budget times its workers (`plan_slices`). A shard given `--plan` for its own head drives that slice against the plan's baselines and reaches and starts at once; no plan, or one for another head or shard count (`load_plan`), and it draws through `drain_pool` and baselines exactly as on main. Shard budget 270 -> 200 minutes, so the plan's runner comes out of the same minutes. Four shards kept, not more: each further shard adds its setup and its last admission's slack to the same total; the drive minutes are what the plan frees.

**Part 2, the change gate (owner order 2026-12-05).** `nightly-gate` keys the night on main's sha and the Home Assistant release the `stable` arm resolves to, through `.github/actions/nightly-ha` itself (new `resolve-only` input; the `stable` arm now runs the version it resolved, read from the image's `io.hass.version` label). `tools/ci/nightly_gate.py decide` reads the last green night's record: both keys equal skips every lane with `NIGHTLY UNCHANGED sha=<sha> ha=<ver>`; an HA-only move runs `nightly-ha (stable)` alone; a main move runs a lane when `git diff --name-only <its last sha>..<sha>` meets its closure (`lane_paths`: the measured closures in `tests/closures.json` and `tests/case_closures.json` of the lane's scripts, the mutation lanes' by every recorded script reaching `custom_components/`, plus the globs declared in `tools/ci/nightly_lanes.json` only for what no closure measures, and the workflow and the gate in every lane). No record, an unreadable one, or a last sha off main's ancestry runs every lane; any `workflow_dispatch` (lanes=all) or the repository variable `NIGHTLY_GATE=off` forces a full run. `record-autofix` is untouched.

The record store: the actions/cache entry `nightly-gate-<run id>` (path `record.json`), restored by the `nightly-gate-` prefix, newest first; written only by `nightly-gate-record`, and only when every lane concluded `success` or was gate-skipped, so a red night is never recorded and the next night reruns it. Retention: GitHub evicts a cache entry not read for 7 days, and the 10 GB repository cap evicts least-recently-used entries first; an evicted record reads as absent, which runs every lane.

`tests/nightly_status.py`: `REQUIRED_LANES` keeps every lane and adds the three new jobs (`mutation-ledger-plan`, `nightly-gate`, `nightly-gate-record`), as `tests/entities.py`'s derivation from the `if:`s requires. A lane the gate skipped is satisfied only through the gate job's `NIGHTLY GATE` notice: `read_gate` reads that annotation, then the run it names, and `gate_satisfied` accepts the lane only when that run's job of the same name concluded `success` at the recorded sha; no notice, an unreadable read or a red recorded job leaves it MISSING (red).

**Carry 0.** (b) `max_unpinned_sites` in `tests/mutation_budgets.json`, recorded at the head's total; `total_cap_refusal` refuses a head above it, a cap above the base's, and a removed cap, in every mode but the measuring ones (`--pin-killed`, `--drain`, `--anchor`, `--make-plan`); `--record-total` writes it down and refuses a raise. (a) The per-site refusal already exists at the base: `added_unpinned` refuses every unpinned site the diff adds or edits, by content (identity is file, operator and stripped line text, so an edited guard is new), and a survived site is unpinned; this PR closes the `unmeasured` body state in `dev/governance/rules/ci-autofix.md` (regenerated into `.claude/rules/` and `.cursor/rules/` by `tools/policy/rules_sync.mjs`). That is policy text: this PR merges only on tvofi's approving review at its head (under mandate 6893738184 the orchestrator posts it, declared with the mandate id).

D12: the diff touches nothing under `custom_components/` or `www/`, so no combination matrix is reachable.

## Head

`7aae7ce57be12ec502a2c1c1ee7284d187cae94b` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`0af20a8dd25f766c61066eaf369040d4a8ccaf32` adds one commit to `341cbe58217c14449cd3a110d95281d14d839ae3`, for re-review from 341cbe58: comment and docstring text only, in `tests/entities.py` and `tests/mutation_table.py`. It splits three sentences over 40 words that this PR added, each at a clause boundary with its wording kept: the gate-inputs comment above the `_ng_decl` block and the `REQUIRED_LANES` comment above `_mb_deferrals` (`tests/entities.py`), and `plan_slices`' docstring (`tests/mutation_table.py`). No code, test logic or other comment changes. The brief named the two `tests/entities.py` sentences; job 145875078061's ratchet line also names `tests/mutation_table.py: long units 61 -> 62` (`Deal whole anchors, ...`), and `tests/doc_claims.py` cannot pass with it left, so it is split too. `git merge-tree --write-tree origin/main HEAD` reports no conflict, so origin/main is not merged.

0af20a8dd25f766c61066eaf369040d4a8ccaf32 on origin/main f6ac703681eb68fc7d03ea01a0b4e97d13dccf40 (merge base 3f27f27d600a4427b574d282377658979ecb700f), measured 2026-12-06T01:14Z

### Previous head

`341cbe58217c14449cd3a110d95281d14d839ae3` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4123.md`. The authored code head is `6a9531af7f41dcf4e9165a167b4139c2030f9613`.

`835163a0c2e4c225ee7b6f4345ab2cfdaab0d142` merges origin/main `3f27f27d60` into the authored code head `6a9531af7f41dcf4e9165a167b4139c2030f9613` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

6a9531af7f41dcf4e9165a167b4139c2030f9613 on origin/main 004f30d3f57ac9e9c82076b3eeba6d30821c2e62, measured 2026-12-05T22:15Z

## Mutation proof

The killing check for every line below is `python3 dev/audit/harnesses/r11_nightly_gate_block.py` (landed here: it executes tests/entities.py's gate, reporter, drain, plan and total-cap checks verbatim, exit 1 on a red).

- `tools/ci/nightly_gate.py`, every diff mutant `--list` draws: `python3 tools/audit/seat/mutant_run.py --diff 004f30d3f5...HEAD --path tools/ci/nightly_gate.py --timeout 60 --cmd 'python3 dev/audit/harnesses/r11_nightly_gate_block.py gate'` -> 108 of 119 KILLED, 11 SURVIVED (each dispositioned under `## Unpinned sites`).
- `tests/mutation_table.py` (under `tests/`, outside `--list`'s draw), 16 hand mutants in a git-archive copy each, `--cmd ... drain plan total`: 15 KILLED, among them `loads[k] + cost > capacity_s or max(runs, default=0.0) > longest_s` -> either half alone, `k = min(...)` -> `k = 0`, `loads[k] += cost` -> `pass`, the reach-skip term dropped, `EXCLUSIVE` ignored, `plan["head"] == head` dropped, `len(plan["slices"]) == shard[1]` dropped, `plan["slices"][k - 1]` -> `[0]`, the baselines' rounding dropped, `len(unpinned) > cap` -> `> cap + 1`, the base-cap and form guards off; `drain_pool`'s cap and `drain_order`'s no-driver guard are killed by the existing `--drain` check. 1 SURVIVED (`load_plan`'s `if not path or shard is None` guard, below).
- `tests/nightly_status.py`: `gate_satisfied`'s sha, conclusion and record-presence conjuncts are each read by the reporter check (`green, red, other sha, unread`), and `missing_lanes`' `satisfied` exclusion by the verdict pair (`PASSED` with it, `ABSENT` without).

### Unpinned sites

- `tools/ci/nightly_gate.py:130` CONST_SWAP (`capture_output=True` -> `False`, also prepr.sh's diff-mutant survivor): equivalent, git's stderr only.
- `:194`, `:195`, `:197`, `:198`, `:203`, `:204`, `:205`, `:207` CONST_SWAP (argparse `description` text and `required=`): equivalent for every call the workflow makes, which passes every argument.
- `:215` CONST_SWAP (`indent=`): equivalent, the record's layout only.
- `:229` RETURN_DEL: `return 0` -> `pass` is `sys.exit(None)`, exit 0, equivalent.
- `tests/mutation_table.py` `load_plan`'s `if not path or shard is None`: equivalent, the `try` below catches the `TypeError` either input raises and returns `(None, ...)` alike.

## Null control

- No plan: `load_plan` refuses a plan of another head, another shard count, an absent file and no `--plan` (four `None`s), and the shard then calls `drain_pool` unchanged; `drain_order` flattened equals `drain_pool`'s walk at an unbinding cap (plan check), and the existing `--drain` check's exact anchors pass on the refactored `drain_pool`.
- The gate (`decide`, through the tree's own `all_paths`): an unchanged night runs zero lanes and prints `NIGHTLY UNCHANGED sha=… ha=…`; an HA-only bump runs exactly `nightly-ha (stable)`; a docs-only move runs no lane; a move inside one lane's closure runs that lane alone; `.github/workflows/nightly.yml` runs every lane; no record, a malformed record and a last sha off main's ancestry run every lane; forced (the gate disabled) runs every lane, as on main.
- The reporter: the same jobs with the skip and no satisfied lane read `ABSENT`, with the recorded green run `PASSED`.
- The total cap: passes at this head, refuses one inserted unpinned site, a cap one above the base's, and a removed cap.

## Figures

- Before, per shard (drawn, evaluated, not run): `python3 dev/audit/harnesses/nightly_drain_breakdown.py <the four mutation-ledger job logs of run N>` (logs from `gh api repos/tvofi/heatpump_optimizer/actions/jobs/<id>/logs`). Run 47457229117 (head d0f1058f4f): shards drawn 80/76/84/80, not run 70/60/65/72, total drawn 320, killed 11, lives 40, split 2, not run 267, so 53 evaluated. Run 47242562693 (head 2747609a02): drawn 81/78/80/81, total killed 15, lives 40, split 2, not run 262, so 57 evaluated (one row `UNCLASSED` skip-unparseable in shard 3). Null control of the rule: each shard's classes sum to its drawn count or the harness prints `UNCLASSED`.
- Before, the baselines' share: shard 1 of run 47457229117 printed its null control at 00:52:30Z and `null control ... survived every driver` at 02:01:12Z, 69 minutes of its 270 (`grep -E 'null control|baseline ' <that log>`).
- Before, runner minutes of the four `mutation-ledger` jobs: 1022 (run 47457229117) and 922 (run 47242562693): `gh api repos/tvofi/heatpump_optimizer/actions/runs/<run>/jobs?per_page=60 --jq '[.jobs[]|select(.name|startswith("mutation-ledger ("))|((.completed_at|fromdateiso8601)-(.started_at|fromdateiso8601))/60]|add|floor'`.
- After: not measurable before the merge (`mutation-ledger` runs only at `refs/heads/main`); owed by the first two nightlies after it, by the same two commands plus `grep '^DRAIN PLAN' <the mutation-ledger-plan log>`. Budget arithmetic the after-figures are to be read against: plan job about 75 minutes (the 69 above plus setup) and four shards of 200, about 875 minutes plus each shard's setup, against 922 and 1022.
- The gate replayed over the last 30 scheduled nights' head shas, oldest first, each night's record the night before's and the HA version held fixed: 145 of 150 lane runs still run (night 97026ed8cf ran 2 lanes, 3210fcd733 ran 3): `python3 dev/audit/harnesses/r11_nightly_gate_replay.py --partition $(gh api 'repos/tvofi/heatpump_optimizer/actions/workflows/nightly.yml/runs?per_page=30&event=schedule' --jq '.workflow_runs[]|.head_sha' | tac)`. The rule behind it, from the same command's partition: every tracked path slow or nightly-ha reads, some mutation driver reads too, and the mutation lanes' measured closure covers 8610 of 19532 tracked files (8341 + 177 + 87 + 5), so main moves inside it on almost every night; 10922 files reach no lane.
- The unpinned total: 989 of 8837 candidate sites at this head and at 004f30d3f5: `python3 -c "import sys; sys.path.insert(0,'tests'); import mutation_table as m; s=m.inventory(); print(len(m.unpinned_sites(m.load_budgets(), s)), len(s))"`.

- The comment ratchet, `python3 tests/doc_claims.py` against the merge base 3f27f27d60: at 341cbe58 `long_units_base=2274 long_units_head=2277` and `FAIL ... (comment ratchet) [REFUSE tests/entities.py: long units 405 -> 407; ... REFUSE tests/mutation_table.py: long units 61 -> 62; ... REFUSE scope total: long units 2274 -> 2277]`, `1 of 449 checks FAILED`; at 0af20a8d `long_units_head=2274`, `ok ... (comment ratchet)`, `ALL 449 checks PASSED`. `python3 tests/structure.py` at 0af20a8d: `STRUCTURE RATCHET PASSED`.

## Red checks

- `budget-raise-gate` (predicted by `tools/pr/prepr.sh`'s pr-body step): `tests/mutation_budgets.json: max_unpinned_sites: None -> 989`, the new one-way cap carry 0 (b) orders, which the gate reads as a pinned value it cannot sign as routine. It clears on tvofi's approving review at the head, which this pull request owes anyway for the policy text in `dev/governance/rules/ci-autofix.md`. Cheaper detector: none is owed; prepr.sh already predicted it before any push, and the gate is the owner's signature, not a defect.
- `budget-raise-gate / budget-raise-gate` (jobs 145876625353, 145873927545): the raise above (`max_unpinned_sites: None -> 989`) merges only on the owner's approving review at the head; under mandate 6893738184 that review is posted with the merge verdict. No cheaper detector exists: the gate itself is the detector, and prepr's pr-body step predicted it.
- `tests / closures` (job 145875078060): `INERT READS UNDER-APPROXIMATED ... tests/entities.py: tests/case_closures.json`. Inherited, not this diff: main's `tests/entities.py` already reads `tests/case_closures.json` (the `_csel_table_only` selection), and the committed `inert_reads` does not list it. R11-HOTFIX-CASE-CLOSURES (#4119) classifies it. This PR's `tests/entities.py` and `tests/closures.json` hunks do not touch that read. The red clears when #4119 (R11-HOTFIX-CASE-CLOSURES) merges and this head is re-run on that main; nothing in this PR is owed for it. At 7aae7ce5, `closures-autofix` (job 145963579106) reported `skip-merge-failed -- THE REPAIR DID NOT HAPPEN`. `./tests/derive_closures.sh --single tests/entities.py`, re-run here on Linux, refuses the same way: `files on the INERT list are actually read by tests: tests/case_closures.json -- remove them from INERT in tests/closure.py, or except them`. It leaves `tests/closures.json` unchanged. The repair is the `tests/closure.py` change #4119 carries, so this head commits no recording.
- `tests / fast (3.14, 4/4)` (shard 4 of the required `tests / fast (3.14)`, job 145875078061, at 341cbe58): `tests/doc_claims.py`'s comment ratchet refused two comment sentences over 40 words in this PR's `tests/entities.py` hunks and one docstring sentence in its `tests/mutation_table.py` hunk (long units 2274 -> 2277). Fixed at 0af20a8d (`## Head`). Cheaper detector: the same comment ratchet, `python3 tests/doc_claims.py`, run locally before the handoff; it exists already, so no countermeasure is built, and the previous pass ran no `tests/doc_claims.py` because `tests/closure.py select` read the diff `MODE: FULL` (`## Friction`).

## Approval

Owed, not given. This diff changes policy: `dev/governance/rules/ci-autofix.md` (the `unmeasured` body state closed) and its two generated copies, and it raises `max_unpinned_sites` from absent to 989. Both merge only on tvofi's approving review at the head (CLAUDE.md, 0009 step 6; budget-raise-gate, 0013); under mandate 6893738184 the orchestrator posts that review, declared with the mandate id. Nothing merges on this seat's word.

## Raise justification

`tests/mutation_budgets.json: max_unpinned_sites: None -> 989` is no loosening: the key did not exist, and carry 0 (b) orders it as a cap that may only fall, recorded at the head's own total (989 of 8837, the `## Figures` enumerator), so `total_cap_refusal` refuses any later head above it and any cap raised above the base's. The gate reads a new pinned value as a raise it cannot sign; it merges on tvofi's approving review at the head, owed here anyway for the policy text.
Payments tried: recording it below 989 (refuses this very head, which pins nothing); leaving it unrecorded (no cap, which the carry refuses); none of the diff's code moves the unpinned total, which only a pin or a triage lowers, and no such row is in this group's scope.
Architecture score: dS +0.0000 NULL (`python3 tools/audit/archscore/score.py --diff 004f30d3f57ac9e9c82076b3eeba6d30821c2e62`)

## Forward-carry

- The drain push does not re-record `max_unpinned_sites` down: `drain_write_set_problems` and `drain_push_problems` grant the ledger writer only new `killed_by` rows and the survivor record (decision 0011's amendment), and widening that grant to a third path is a change to the writer's contract, recorded `pending owner confirmation`; until then the pin-down seats and any human pin batch re-record with `python3 tests/mutation_table.py --record-total`, and a stale-high cap is looser, never wrong, since the base-relative ratchet still refuses growth. Carry: R11-MUTATION-SURVIVOR-ROUTING

## Friction

fixer.md-step-5: cost: `tests/closure.py select` reads this diff `MODE: FULL` (`.github/actions/nightly-ha/action.yml` changes the gate itself), so the scoped run here was `tests/entities.py` whole (ALL 2901 ENTITY CHECKS PASSED), `tests/structure.py` (STRUCTURE RATCHET PASSED) and the block harness, the rest left to CI. Carry: dismissed: the gate's own rule, applied as written

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`



