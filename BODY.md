R11-CI-MUTATION-BUDGET: the nightly mutation drain is planned once and dealt by measured cost, and a change gate runs a nightly lane only when its inputs moved; carry 0's one-way unpinned total lands with it.

**Part 1, the drain budget (owner order 2026-12-02).** Each `mutation-ledger` shard ran every driver's traced baseline and the null control before its first mutant, and drew `--max 80` sites. A new `mutation-ledger-plan` job (`tests/mutation_table.py --make-plan`) pays those runs once, then deals the night's whole anchors in drain order to the least-loaded of the four shards while the sweep `drive_pool` charges at admission (`anchor_cost`: every shared driver's measured pool seconds, less each pair its traced baseline shows cannot kill) fits the shard's budget times its workers (`plan_slices`). A shard given `--plan` for its own head drives that slice against the plan's baselines and reaches and starts at once; no plan, or one for another head or shard count (`load_plan`), and it draws through `drain_pool` and baselines exactly as on main. Shard budget 270 -> 200 minutes, so the plan's runner comes out of the same minutes. Four shards kept, not more: each further shard adds its setup and its last admission's slack to the same total; the drive minutes are what the plan frees.

**Part 2, the change gate (owner order 2026-12-05).** `nightly-gate` keys the night on main's sha and the Home Assistant release the `stable` arm resolves to, through `.github/actions/nightly-ha` itself (new `resolve-only` input; the `stable` arm now runs the version it resolved, read from the image's `io.hass.version` label). `tools/ci/nightly_gate.py decide` reads the last green night's record: both keys equal skips every lane with `NIGHTLY UNCHANGED sha=<sha> ha=<ver>`; an HA-only move runs `nightly-ha (stable)` alone; a main move runs a lane when `git diff --name-only <its last sha>..<sha>` meets its closure (`lane_paths`: the measured closures in `tests/closures.json` and `tests/case_closures.json` of the lane's scripts, the mutation lanes' by every recorded script reaching `custom_components/`, plus the globs declared in `tools/ci/nightly_lanes.json` only for what no closure measures, and the workflow and the gate in every lane). No record, an unreadable one, or a last sha off main's ancestry runs every lane; any `workflow_dispatch` (lanes=all) or the repository variable `NIGHTLY_GATE=off` forces a full run. `record-autofix` is untouched.

The record store: the actions/cache entry `nightly-gate-<run id>` (path `record.json`), restored by the `nightly-gate-` prefix, newest first; written only by `nightly-gate-record`, and only when every lane concluded `success` or was gate-skipped, so a red night is never recorded and the next night reruns it. Retention: GitHub evicts a cache entry not read for 7 days, and the 10 GB repository cap evicts least-recently-used entries first; an evicted record reads as absent, which runs every lane.

`tests/nightly_status.py`: `REQUIRED_LANES` keeps every lane and adds the three new jobs (`mutation-ledger-plan`, `nightly-gate`, `nightly-gate-record`), as `tests/entities.py`'s derivation from the `if:`s requires. A lane the gate skipped is satisfied only through the gate job's `NIGHTLY GATE` notice: `read_gate` reads that annotation, then the run it names, and `gate_satisfied` accepts the lane only when that run's job of the same name concluded `success` at the recorded sha; no notice, an unreadable read or a red recorded job leaves it MISSING (red).

**Carry 0.** (b) `max_unpinned_sites` in `tests/mutation_budgets.json`, recorded at the head's total; `total_cap_refusal` refuses a head above it, a cap above the base's, and a removed cap, in every mode but the measuring ones (`--pin-killed`, `--drain`, `--anchor`, `--make-plan`); `--record-total` writes it down and refuses a raise. (a) The per-site refusal already exists at the base: `added_unpinned` refuses every unpinned site the diff adds or edits, by content (identity is file, operator and stripped line text, so an edited guard is new), and a survived site is unpinned; this PR closes the `unmeasured` body state in `dev/governance/rules/ci-autofix.md` (regenerated into `.claude/rules/` and `.cursor/rules/` by `tools/policy/rules_sync.mjs`). That is policy text: this PR merges only on tvofi's approving review at its head (under mandate 6893738184 the orchestrator posts it, declared with the mandate id).

D12: the diff touches nothing under `custom_components/` or `www/`, so no combination matrix is reachable.

## Head

`e76dfa03ef9ba2e4f5ae8bbd35755c8bf375ce0e` is the code head. It merges #4123's head 7aae7ce57b into `643e3a02a99de37594a68a757af6558f4751635e`, and the tree is unchanged (`git rev-parse HEAD^{tree}` equal before and after), so `handoff/r11-ci-mutation-budget` fast-forwards. Re-review from 15b944bb; the content delta is four commits:

- `a04eb07f68`: merges origin/main 0718b3c629 into 15b944bb with no conflict.
- `bc7cf1c72a`: fixes the `tests / fast (3.14, 2/4)` red. The total-cap check in `tests/entities.py` now measures growth from the recorded cap, and `tests/mutation_budgets.json` re-records `max_unpinned_sites` down from 989 to 982 with `--record-total`.
- `1c3021a9a4`: fixes the `tests / closures` red. `nightly_gate.all_paths` takes the case table as an argument, and the entities rows pass `{}`. The same commit rejoins the `REQUIRED_LANES` deferral comment, which this PR's gate block had split mid-sentence ("... EXISTENCE, because" then the gate's comment), and splits one gate-comment sentence the doc ratchet then counted over 40 words.
- `643e3a02a9`: `tests/closures.json` from `./tests/derive_closures.sh --single tests/entities.py` on Linux.

e76dfa03ef9ba2e4f5ae8bbd35755c8bf375ce0e on origin/main 0718b3c629e8df7da8167fb20d604ccd7ca593e5 (merge base 0718b3c629), measured 2026-12-06T15:20Z

### Previous head

`341cbe58217c14449cd3a110d95281d14d839ae3` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4123.md`. The authored code head is `6a9531af7f41dcf4e9165a167b4139c2030f9613`.

`835163a0c2e4c225ee7b6f4345ab2cfdaab0d142` merges origin/main `3f27f27d60` into the authored code head `6a9531af7f41dcf4e9165a167b4139c2030f9613` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

6a9531af7f41dcf4e9165a167b4139c2030f9613 on origin/main 004f30d3f57ac9e9c82076b3eeba6d30821c2e62, measured 2026-12-05T22:15Z

## Mutation proof

The killing check for every line below is `python3 dev/audit/harnesses/r11_nightly_gate_block.py` (landed here: it executes tests/entities.py's gate, reporter, drain, plan and total-cap checks verbatim, exit 1 on a red).

- `tools/ci/nightly_gate.py`, every diff mutant `--list` draws: `python3 tools/audit/seat/mutant_run.py --diff 004f30d3f5...HEAD --path tools/ci/nightly_gate.py --timeout 60 --cmd 'python3 dev/audit/harnesses/r11_nightly_gate_block.py gate'` -> 108 of 119 KILLED, 11 SURVIVED (each dispositioned under `## Unpinned sites`).
- `tests/mutation_table.py` (under `tests/`, outside `--list`'s draw), 16 hand mutants in a git-archive copy each, `--cmd ... drain plan total`: 15 KILLED, among them `loads[k] + cost > capacity_s or max(runs, default=0.0) > longest_s` -> either half alone, `k = min(...)` -> `k = 0`, `loads[k] += cost` -> `pass`, the reach-skip term dropped, `EXCLUSIVE` ignored, `plan["head"] == head` dropped, `len(plan["slices"]) == shard[1]` dropped, `plan["slices"][k - 1]` -> `[0]`, the baselines' rounding dropped, `len(unpinned) > cap` -> `> cap + 1`, the base-cap and form guards off; `drain_pool`'s cap and `drain_order`'s no-driver guard are killed by the existing `--drain` check. 1 SURVIVED (`load_plan`'s `if not path or shard is None` guard, below).
- `tests/nightly_status.py`: `gate_satisfied`'s sha, conclusion and record-presence conjuncts are each read by the reporter check (`green, red, other sha, unread`), and `missing_lanes`' `satisfied` exclusion by the verdict pair (`PASSED` with it, `ABSENT` without).

- This pass's `tools/ci/nightly_gate.py` lines: `if cases is None:` -> `if True:` (the tree's table read whatever the caller passes) is the code at 15b944bb, and its detector is the recording, not a value check. At a04eb07f, `derive_closures.sh --single tests/entities.py` refused it (`files on the INERT list are actually read by tests: tests/case_closures.json`); at 1c3021a9 it passed. The entities rows' decisions are equal either way (`## Red checks`), so no row can kill it.
- The total-cap check (`tests/entities.py`): the old text with the cap at 989 reproduces CI's `[None, False, False, True]`, and the new text passes at 989 and at 982 (`## Figures`). `len(unpinned) > cap` -> `>= cap` fails the head arm (982 against 982). `> cap + 1` passes the one-past arm, which then reads False.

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
- The total cap: passes at this head, refuses one unpinned site past the recorded cap (however far main's pins put the count below it), a cap one above the base's, and a removed cap; the old text, which inserted one site past the count, read the cap-above-count head as no growth (`## Figures`).

## Figures

- Before, per shard (drawn, evaluated, not run): `python3 dev/audit/harnesses/nightly_drain_breakdown.py <the four mutation-ledger job logs of run N>` (logs from `gh api repos/tvofi/heatpump_optimizer/actions/jobs/<id>/logs`). Run 47457229117 (head d0f1058f4f): shards drawn 80/76/84/80, not run 70/60/65/72, total drawn 320, killed 11, lives 40, split 2, not run 267, so 53 evaluated. Run 47242562693 (head 2747609a02): drawn 81/78/80/81, total killed 15, lives 40, split 2, not run 262, so 57 evaluated (one row `UNCLASSED` skip-unparseable in shard 3). Null control of the rule: each shard's classes sum to its drawn count or the harness prints `UNCLASSED`.
- Before, the baselines' share: shard 1 of run 47457229117 printed its null control at 00:52:30Z and `null control ... survived every driver` at 02:01:12Z, 69 minutes of its 270 (`grep -E 'null control|baseline ' <that log>`).
- Before, runner minutes of the four `mutation-ledger` jobs: 1022 (run 47457229117) and 922 (run 47242562693): `gh api repos/tvofi/heatpump_optimizer/actions/runs/<run>/jobs?per_page=60 --jq '[.jobs[]|select(.name|startswith("mutation-ledger ("))|((.completed_at|fromdateiso8601)-(.started_at|fromdateiso8601))/60]|add|floor'`.
- After: not measurable before the merge (`mutation-ledger` runs only at `refs/heads/main`); owed by the first two nightlies after it, by the same two commands plus `grep '^DRAIN PLAN' <the mutation-ledger-plan log>`. Budget arithmetic the after-figures are to be read against: plan job about 75 minutes (the 69 above plus setup) and four shards of 200, about 875 minutes plus each shard's setup, against 922 and 1022.
- The gate replayed over the last 30 scheduled nights' head shas, oldest first, each night's record the night before's and the HA version held fixed: 145 of 150 lane runs still run (night 97026ed8cf ran 2 lanes, 3210fcd733 ran 3): `python3 dev/audit/harnesses/r11_nightly_gate_replay.py --partition $(gh api 'repos/tvofi/heatpump_optimizer/actions/workflows/nightly.yml/runs?per_page=30&event=schedule' --jq '.workflow_runs[]|.head_sha' | tac)`. The rule behind it, from the same command's partition: every tracked path slow or nightly-ha reads, some mutation driver reads too, and the mutation lanes' measured closure covers 8610 of 19532 tracked files (8341 + 177 + 87 + 5), so main moves inside it on almost every night; 10922 files reach no lane.
- The unpinned total: 982 at this head and 982 at the merge base 0718b3c629, by `python3 -c "import sys; sys.path.insert(0,'tests'); import mutation_table as m; print(len(m.unpinned_sites(m.load_budgets(), m.inventory())))"` run in each; at 004f30d3f5 it read 989 (the earlier recording), and main moved it 7 down between 004f30d3f5 and 0718b3c629. `python3 tests/mutation_table.py --record-total --base origin/main` printed `RECORDED max_unpinned_sites=982`.
- The total-cap check, the repair of `tests / fast (3.14, 2/4)`: the block extracted from `tests/entities.py` (the `# The one-way total` comment through its `R.check`) and executed beside `_dp_site`. At 15b944bb's text with the cap at 989 (the CI red's state): `FAIL ... -> [None, False, False, True]`, CI's result reproduced. The new text at cap 989: `PASS ... -> [None, True, True, True]`; at cap 982: `PASS ... -> [None, True, True, True]`. `python3 dev/audit/harnesses/r11_nightly_gate_block.py total` at the head: `PASS the unpinned total may only fall ...`.
- `python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED`; `python3 tests/doc_claims.py`: `ALL 449 checks PASSED`; vacuous probe (round note, `proto/vacuous-probe`) against 0718b3c629: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

- The comment ratchet, `python3 tests/doc_claims.py` against the merge base 3f27f27d60: at 341cbe58 `long_units_base=2274 long_units_head=2277` and `FAIL ... (comment ratchet) [REFUSE tests/entities.py: long units 405 -> 407; ... REFUSE tests/mutation_table.py: long units 61 -> 62; ... REFUSE scope total: long units 2274 -> 2277]`, `1 of 449 checks FAILED`; at 0af20a8d `long_units_head=2274`, `ok ... (comment ratchet)`, `ALL 449 checks PASSED`. `python3 tests/structure.py` at 0af20a8d: `STRUCTURE RATCHET PASSED`.

## Red checks

At 15b944bb (`failure_logs.sh 4138`):

- `tests / closures`: `INERT READS UNDER-APPROXIMATED ... tests/entities.py: tests/case_closures.json`; `tests / closures-autofix`: skip-failed-recording, no bot commit. Cause, this PR's own: `nightly_gate.all_paths` opened the INERT `tests/case_closures.json` inside `tests/entities.py`'s process. The fire note's repair, `./tests/derive_closures.sh --single tests/entities.py` on Linux after merging origin/main 0718b3c629, refused at a04eb07f (exit 1, `closures.json` unchanged): `closure: files on the INERT list are actually read by tests: tests/case_closures.json -- remove them from INERT in tests/closure.py, or except them`. #4119 (R11-HOTFIX-CASE-CLOSURES) is still open, so main does not carry its `inert_read_owners` change, and that change files a child-process read under `inert_reads` and leaves this in-process read refused anyway. Neither remedy the message names was taken: the table's INERT entry is R11-CI-CASE-SELECT-P3's design, pinned by main's own check (`a diff touching only tests/case_closures.json scopes to no script`), and an exception would reselect `tests/entities.py` on every table-only push. The read moved instead: `all_paths` takes the case table as an argument, and the entities rows pass `{}`. They decide the same either way: per lane, `all_paths()` against `all_paths(cases={})` differs only in `slow`'s `tests/case_select.py` and `tests/features_plan.py`, which no row changes. The `lane_paths` fixture check still drives a case table. At 1c3021a9 the same recording passed (exit 0): `closure: updated 1 closure(s)`, `tests/entities.py 632 files`. It adds `tools/ci/nightly_gate.py` and `tools/ci/nightly_lanes.json` to the closure, and puts `tests/case_closures.json` under `tests/entities.py`'s `inert_reads`, the child-process read #4119's `tests/closures.json` hunk also adds, line for line. Cheaper detector: the same `--single` recording, run before the handoff. It costs about 33 minutes of one heavy slot, and the previous seat ran it and stopped on the same refusal, so no countermeasure is built. Carry: dismissed: the existing detector fired, and the repair is in this diff
- `tests / fast (3.14, 2/4)`, shard 2 of the required `tests / fast (3.14)`: `the unpinned total may only fall` read `[None, False, False, True]`. The check inserted one site past the COUNT and raised the cap to count plus one, so it held only while the count equalled the cap. Main's pins took the count to 982 under the recorded 989. Both are fixed: the check now measures growth from the recorded cap (one site past it, the cap plus one), and `--record-total` re-recorded the cap down to 982 (`## Figures`). Cheaper detector: none. The cap equalled the count at the head that recorded it, so no local run before main moved could see the defect. The fixed check holds at any count at or under the cap.
- `budget-raise-gate / budget-raise-gate`: `RAISE tests/mutation_budgets.json: max_unpinned_sites None -> 982` then `REFUSED: no decisive review by tvofi`. This is the owner's review, not a defect, and `## Raise justification` carries what the gate needs. Cheaper detector: none is owed. prepr.sh's pr-body step predicts it before any push.
- `tests / nightly-status` is red on main's nightly. It is not in `merge_train.py owed-reds`' set, so it is not answered here.

## Approval

Owed, not given. This diff changes policy: `dev/governance/rules/ci-autofix.md` (the `unmeasured` body state closed) and its two generated copies, and it raises `max_unpinned_sites` from absent to 982. Both merge only on tvofi's approving review at the head (CLAUDE.md, 0009 step 6; budget-raise-gate, 0013); under mandate 6893738184 the orchestrator posts that review, declared with the mandate id. Nothing merges on this seat's word.

## Raise justification

`tests/mutation_budgets.json: max_unpinned_sites: None -> 982` is no loosening: the key did not exist, and carry 0 (b) orders it as a cap that may only fall, recorded at the head's own total (982, the `## Figures` enumerator, at the head and at the merge base 0718b3c629), so `total_cap_refusal` refuses any later head above it and any cap raised above the base's. The gate reads a new pinned value as a raise it cannot sign; it merges on tvofi's approving review at the head, owed here anyway for the policy text.
Payments tried: recording it below 982 (refuses this very head, which pins nothing); leaving it unrecorded (no cap, which the carry refuses); none of the diff's code moves the unpinned total, which only a pin or a triage lowers, and no such row is in this group's scope.
Architecture score: dS +0.0000 NULL (`python3 tools/audit/archscore/score.py --diff 0718b3c629e8df7da8167fb20d604ccd7ca593e5`)

## Forward-carry

- The drain push does not re-record `max_unpinned_sites` down: `drain_write_set_problems` and `drain_push_problems` grant the ledger writer only new `killed_by` rows and the survivor record (decision 0011's amendment), and widening that grant to a third path is a change to the writer's contract, recorded `pending owner confirmation`; until then the pin-down seats and any human pin batch re-record with `python3 tests/mutation_table.py --record-total`, and a stale-high cap is looser, never wrong, since the base-relative ratchet still refuses growth. Carry: R11-MUTATION-SURVIVOR-ROUTING

## Friction

fixer.md-step-5: cost: `tests/closure.py select` reads this diff `MODE: FULL` (`.github/actions/nightly-ha/action.yml` changes the gate itself), so the scoped run here was `tests/entities.py` whole (ALL 2901 ENTITY CHECKS PASSED), `tests/structure.py` (STRUCTURE RATCHET PASSED) and the block harness, the rest left to CI. Carry: dismissed: the gate's own rule, applied as written

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`



