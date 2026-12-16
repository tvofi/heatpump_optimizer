The synthetic and owner `loop_cpu_ratio` reds of `tests/replay.py`'s `cycle_cost` are real loop-thread creep, not runner variance. This PR pays the largest share in code: `entity._finite` matches the exact built-in types before its `isinstance` chain. It then re-derives both flat loop budgets over that creep as `COST_CUTS` `loop_cpu_ratio` cuts keyed to the named merges (`LOOP_CREEP_STEPS`), at the totals measured with the fast path applied. This follows the orchestrator's ruling under mandate 7761231887 (scope `all`, in force to 2027-01-15T06:14Z). The synthetic `cpu_ratio` residual on ref23 is #4317's 3a96a0182a cut and is left to it.

Mechanism, cuts over a class key: `COST_CUTS` is the existing mechanism that projects pre-change draws. `derive_cost_classes` is the rule that cuts the tables from the projected draws, so the two are used together, not one instead of the other. A class-keyed loop budget would re-derive the class tables from appended December draws, and those tables are #4317's `cpu_ratio` class work. A cut per named merge leaves an auditable per-step record (`LOOP_CREEP_STEPS`) and leaves `COST_RUNNER_CLASSES` and `COST_CLASS_BUDGETS` byte-identical.

## Head

`bd2c3c1745edafa1e0551d2cafa5bca2a3d016b3`

Measured at base origin/main 7c4763c024 (merge base); origin/main at 6e26874a65 (2026-12-16T22:06Z) merges without conflict (`git merge-tree --write-tree origin/main HEAD`).

## Mutation proof

Every line the diff adds to `entity.py` is an added line (`mutant_run.py --list --diff 7c4763c024...HEAD --path custom_components/` draws no `LINE_REVERT`), so each is mutated by hand. Each mutant is a `git archive` copy of the head with one line edited, and the killing check is `env PYTHONPATH=tests/hastub python3 tests/entities.py`. The kill named is the one beyond the unmutated copy's own failures (C0 below).
- `entity.py:223` `if kind is float:` -> `if False:`: exit 1, `FAIL the finite scrub reaches no isinstance for plain floats, ints, strings, None, dicts and lists [6 isinstance call(s)]`
- `entity.py:225` `if kind in _FINITE_LEAVES:` -> `if False:`: exit 1, the same check, `[24 isinstance call(s)]`
- `entity.py:227` `if kind is dict:` -> `if False:`: exit 1, the same check, `[8 isinstance call(s)]`
- `entity.py:229` `if kind is list:` -> `if False:`: exit 1, the same check, `[5 isinstance call(s)]`
- `entity.py:231` `return _finite_foreign(value)` -> `return value`: exit 1, `FAIL no numpy scalar leaves any sensor's state or attributes (#173)`, `FAIL np.float64, a float subclass, is converted rather than waved through`, `FAIL np.bool_ becomes a plain bool`
- `entity.py:224`, `226`, `228`, `230` (each arm's `return`) -> `pass`: exit 1, the isinstance check, `[6]`, `[24]`, `[8]`, `[5 isinstance call(s)]` respectively
- The chain, now `_finite_foreign` (its six ledger pins re-keyed from `_finite`, `tests/mutation_ledger/killed_by/entity.py/_finite_foreign.*`): `:238` ndarray guard off, `FAIL the finite scrub converts an ndarray recursively, non-finite to None`; `:240` np.generic guard off, `FAIL the schedule's solar gain is published as a plain float`; `:242` float guard off, `FAIL the finite scrub maps each exact type and a subclass of it ... [inf, np.float64(inf)]`; `:244` dict guard off, the same check `[{'k': inf}]`; `:246` list guard off, the same check `[[nan]]`; `:250` `return value` -> `pass`, `FAIL np.bool_ becomes a plain bool`.
- `:244` and `:246` were reachable only by a dict or list subclass once the fast path took exact dicts and lists, and the parity domain held neither. A `_DictSub` and a `_ListSub` row were added; without them those two pins would be stale.
Each failure is counted beyond the unmutated archive copy's own failures (C0: 57 `FAIL` lines, git-dependent or flaky in a copy without `.git`, among them `a8:register_once`, whose service names differ run to run).
In each of the first four, the parity check (`the finite scrub maps each exact type and a subclass of it as the isinstance chain does`) stays green, because the chain maps those values identically. The fast path is a cost change, and the isinstance count is the check that reads it. At the head, in the checkout, `ALL 3109 ENTITY CHECKS PASSED`.
`entity.py:180` (`_FINITE_LEAVES`) and `entity.py:222` (`kind = type(value)`) deleted raise `NameError` on the first published value. They are not run separately.

## Null control

- Goldens, the D12 null control: `GOLDEN_MODE=drift python3 tests/env_drift.py --all 7c4763c024` printed `NO UNCLAIMED DRIFT: 57 scenario(s) checked` and `NO STALE FIXTURE: 57 committed fixture(s) still match`. Had the fast path mapped any published value differently, a fixture holding it would read as drift.
- The box total's null: the same tree against itself, interleaved, read loop_ms x0.9315 (10 pairs). Every per-step comparison overlapped its pre and post ranges (table under `## Figures`).
- The budgets' null: the lane's doubled-loop arm still reads over the new synthetic budget (`loop doubled` 0.3699 against 0.1838, `ok synthetic-dhw-only.json: cycle_cost sees a doubled cycle loop`). `control:cycle_cost:class_rule` passes, so both flat budgets are the rule's own output over the projected draws, and its hand-set nulls still refuse.

D12 combination matrix: no D12 axis is reached. `_finite` is the publication boundary that every entity of every setup passes through, and it maps values by type, never by configuration. One row covers every axis: exact `float`/`int`/`str`/`bool`/`None`/`dict`/`list` take the fast path, and every other type takes `_finite_foreign`, the unchanged chain. Both arms are tested by the parity domain in `tests/entities.py`: each exact type and a subclass of it, numpy scalars, a tuple and a nested dict. The null control is the goldens above: all 57 scenarios are byte-identical.

## Figures

All box figures come from one 4-core Linux box (OPENBLAS_CORETYPE Haswell, `OPENBLAS_NUM_THREADS=1`), 2026-12-16. Trees are `git archive` copies with `git diff 7c4763c024 HEAD -- custom_components/heatpump_optimizer/entity.py` applied by `patch -p1` (recipe: `dev/audit/harnesses/r11_replay_loop_span.py`'s docstring).

Real creep or variance (Carry 0's loop-thread share), with the fast path applied at both ends:
- Synthetic total: `python3 tools/audit/seat/replay_draws.py interleave --pre <6715d97332+fp> --post <7c4763c024+fp> --pairs 10`. loop_ms medians 11.036 -> 13.384, x1.2128. pre 9.65-12.21, post 12.24-15.89: every post run over every pre run. A/A (`--pre <7c4763c024+fp> --post` the same tree): x0.9315.
- Owner total: `tests/replay.py --one`, two runs per tree, all four concurrent. pre0 used `owner-2026-10-30-away.json`, the fixture's name before 8dde6f8bb6. loop_ms 12.929, 12.600 -> 15.685, 15.192; median ratio x1.2095, every post over every pre. `replay_draws.py interleave --fixture install-away.json --pre-fixture owner-2026-10-30-away.json` re-runs it interleaved.
- Per step, each merge against its first parent with the fast path at both, same command: 5bc009bc82 x0.9537 (10 pairs), 3231c071b2 x0.9309 (10), 4ebd430fbf x0.9391 (5/4), 98541868ad x0.9638 (4/4), d664525864 x1.1046 (5/4), ebf90bd27f x1.0389 (5/4). In every row the pre and post loop_ms ranges overlap. No step separates, so no per-step factor is measured by time. The run was stopped before aab57f4d16, 78efa66b59 and ed1cfa11e5.
- Span calls at the committed fast path: `python3 dev/audit/harnesses/r11_replay_loop_span.py count <tree>`. 6715d97332 2182752 -> 7c4763c024 2932601 (x1.3435). The eight `LOOP_CREEP_STEPS` rows carry 519338 of the 749849-call growth (69.3 %); the rest is in merges under 15000 calls each. 98541868ad reads 2659384 -> 2650312 and is not listed. An earlier inline shape of the fast path counted about 192 fewer calls per tree (`_finite_foreign` is one extra call per non-exact value); the totals above were timed under that shape.
- Pre-fast-path attribution (the predecessor's, not re-run): 3208727 -> 4398977 span calls, and its nine STEP lines sum to 891689 of 1190250 (74.9 %). Largest steps: 5bc009bc82 #3274 +418272, 3231c071b2 #3291 +216590, ed1cfa11e5 #4201 +118176. Per-function growth is in `entity.py:_finite`, `isinstance` and `math.isfinite`.
- Cut factors, `loop_cut_factor` (the fixture's total raised to the step's share of the listed steps' log span-call growth), synthetic / owner: 5bc009bc82 1.0446/1.0440, 3231c071b2 1.0863/1.0851, ebf90bd27f 1.0057/1.0056, 4ebd430fbf 1.0060/1.0059, d664525864 1.0109/1.0107, aab57f4d16 1.0135/1.0133, 78efa66b59 1.0058/1.0058, ed1cfa11e5 1.0251/1.0248. Product 1.2126 / 1.2094.
- Budgets, `derive_cost_classes(cost_draws(), name)[2]`: synthetic `loop_cpu_ratio` 0.1527 -> 0.1838 (floor 0.0919), owner 0.2275 -> 0.2503 (floor 0.1252). Owner `cpu_ratio` stays 1064.6876; class tables unchanged.
- CI's clean draws of 2026-12-13..16, before the fast path, pooled loop ruler (`pooled_figures`), from d1848e39fa's harvest of `tests / replay` and nightly `slow` logs (not committed here): synthetic 0.1100-0.1724 over 73 jobs, owner 0.1512-0.2423 over 62 jobs. Both are inside the new bands and over the old ceilings at their maxima.
- Lane at the head's code (`PYTHONPATH=tests/hastub python3 tests/replay.py`, at 95872f14f7, whose `custom_components/` and cost tables are the head's): `1 of 224 replay checks FAILED`, the one being `synthetic-dhw-only.json: cycle_cost [1 offender(s): cpu_ratio 2.533 over its budget 2.38]`. `install-away.json: cycle_cost` ok (loop_cpu_ratio 0.2427), synthetic loop ok (clean 0.1816 at its own ruler), all three doubled arms seen. At 7c4763c024 the predecessor's run read `2 of 224`, with both loop offenders.
- Class enumeration (brief's rule), `git grep -c "cycle_cost\|cpu_ratio\|loop_cpu_ratio" HEAD -- tests/replay.py`: 123 lines (119 at 7c4763c024). The seams it spans are the graded figures per fixture: synthetic `loop_cpu_ratio` (closed here), owner `loop_cpu_ratio` (closed here), synthetic `cpu_ratio` on ref23 (#4317's 3a96a0182a cut, R11-REPLAY-COST-CLASS-RULE), owner `cpu_ratio` and both `peak_kib` (not red in the lane run above: already within budget).
- Fast path, the payment: span calls 4398977 -> 2932409 (-33.3 %), box loop_ms x0.9519 against the 0.9394 A/A null (the predecessor's 8 and 6 pairs).
- Structure: `python3 tests/structure.py` passes at the head. At db5ca86b30 it refused `functions_cc_over_15 26 > 25`, paid by moving the chain into `_finite_foreign`.
- Architecture score: `python3 tools/audit/archscore/score.py --diff 7c4763c024 HEAD` printed `Architecture score: dS +0.0000 NULL`.
- Scoped gate, `tests/closure.py select --diff 7c4763c024` (`MODE: SCOPED -- 30 script(s) run, 11 scoped out`): the 27 scripts run here beside `tests/entities.py` (`ALL 3109 ENTITY CHECKS PASSED`, re-run at the head below), `tests/env_drift.py` (drift mode, above) and `tests/structure.py` exit 0, but two. `tests/golden.py` (strict) and `tests/card_drift.mjs` exit 1 at the merge base too: strict golden is this box's BLAS, which drift mode reads clean, and `card_drift.mjs` prints the same 6 problems at 7c4763c024 (`git checkout 7c4763c024; tests/plan_view.py; node tests/card_drift.mjs`), only temp paths and the tree id differing. `tests/doc_claims.py` refused one comment sentence over 40 words in `LOOP_CREEP_STEPS`'s comment, split since, `ALL 473 checks PASSED`. `tests/replay.py`, a lane the scope does not select, ran as above.

## Raise justification

Raised: `COST_BUDGETS["synthetic-dhw-only.json"]["loop_cpu_ratio"]` 0.1527 -> 0.1838 and `COST_BUDGETS["install-away.json"]["loop_cpu_ratio"]` 0.2275 -> 0.2503, each the rule's output over draws the declared cuts project. The ruling for this raise: the orchestrator, under mandate 7761231887 (scope `all`, in force to 2027-01-15T06:14Z).

Payments tried: the exact-type fast path in `entity._finite` (taken), removing the attributes behind the growth, per-step timed factors, and a class-keyed loop budget; each is measured or refused below.
- `entity._finite`'s exact-type fast path, taken: span calls -33.3 %, box loop_ms x0.9519 against the 0.9394 A/A null. It does not separate on the box, and the measured totals with it applied are still x1.2128 and x1.2095.
- Removing the published attributes behind the growth (#3274's why-now widget, #3291, #4201): refused, because these are intended features that publish more, and deleting working functionality to fit a budget is barred (CLAUDE.md rule 2).
- Per-step timed factors: refused as a measurement. Every step overlapped its parent on the box (table above), so a cut factor timed per step would be noise.
- A class-keyed loop budget from appended December draws: refused, because it re-derives #4317's `cpu_ratio` class tables.

Architecture score: dS +0.0000 NULL

## Red checks

- `tests / mutation`: predicted red by construction on the sites under `## Unpinned sites`, until mutation-autofix pins them. The cheaper detector is `prepr.sh` step 7d's own prediction, which ran before the push; it adds no standing cost, and no further countermeasure is owed.

## Unpinned sites

- `custom_components/heatpump_optimizer/entity.py:223 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed by hand by `tests/entities.py` under `## Mutation proof`
- `custom_components/heatpump_optimizer/entity.py:224 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed by hand by `tests/entities.py` under `## Mutation proof`
- `custom_components/heatpump_optimizer/entity.py:225 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed by hand by `tests/entities.py` under `## Mutation proof`
- `custom_components/heatpump_optimizer/entity.py:226 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed by hand by `tests/entities.py` under `## Mutation proof`
- `custom_components/heatpump_optimizer/entity.py:227 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed by hand by `tests/entities.py` under `## Mutation proof`
- `custom_components/heatpump_optimizer/entity.py:228 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed by hand by `tests/entities.py` under `## Mutation proof`
- `custom_components/heatpump_optimizer/entity.py:229 GUARD_OFF`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed by hand by `tests/entities.py` under `## Mutation proof`
- `custom_components/heatpump_optimizer/entity.py:230 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed by hand by `tests/entities.py` under `## Mutation proof`
- `custom_components/heatpump_optimizer/entity.py:231 RETURN_DEL`: pinned by mutation-autofix (its lane mutates `custom_components/`); killed by hand by `tests/entities.py` under `## Mutation proof`
- `custom_components/heatpump_optimizer/entity.py:180 STMT_DEL`: pinned by mutation-autofix; the deletion leaves a name unbound (`NameError` on the first published value), which every `tests/entities.py` publication check reads
- `custom_components/heatpump_optimizer/entity.py:222 STMT_DEL`: pinned by mutation-autofix; the deletion leaves a name unbound (`NameError` on the first published value), which every `tests/entities.py` publication check reads


## Forward-carry

- The synthetic `cpu_ratio` red on the ref23 class (2.533 over 2.38 in the lane run above) is the 3a96a0182a cut #4317 declares, so it is not repaired here. Carry: dismissed: owned by #4317's own diff
- A loop-thread step under about 7 % cannot be timed apart on one box. The A/A interleave of one tree read x0.9315 at 10 pairs, so a later loop cut takes its factor from a separating total and apportions it by a deterministic count, as `loop_cut_factor` does. Carry: dismissed: the rule is recorded at `LOOP_CREEP_STEPS` in tests/replay.py, where the next re-record reads it

## Friction

- fixer.md#2: cost: `mutant_run.py --probe --mutant '<site>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/entities.py'` printed `VACUOUS ... rule B: the killing check fails on the unmutated head (... exited 1 on the unedited tree)` for every `entity.py` site, under both `--copy-tree` and `--in-place`, while the same command run directly in that checkout printed `ALL 3109 ENTITY CHECKS PASSED`. A copy without `.git` reds 57 lines of its own (C0), and every diff line is an added line, so the mutants were run by hand against that copy's baseline. Carry: dismissed: hand mutants discharge step 2 for added lines

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
