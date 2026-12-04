R11-CARRY-TOOLCHAIN part 2 (re-fire r2). Part 1 is #4075 (the design's D-cut), untouched here. This part builds what the orchestrator's ruling at design-verdict/r11-carry-toolchain c33c356248 names next, carry 4 (part E) and carry 2's residue (D (viii)), and records carry 3's decision, delegated by the owner on 2026-12-04, where the tree names the ref's pushers. Still owed by the design's parts block (design/r11-carry-toolchain 19ccdd8060): p2 D-stop's carries 9 11 12 13 (after #4075, same file), p3 A (0 1, now unblocked by carry 3), p4 B, p5 C.

- carry 3 (who may push refs/heads/toolchain/stable; ff-only): decided. Ruleset 28726572 `toolchain-stable-ff-only` (rules non_fast_forward, deletion; no bypass actor) and ruleset 28726563 `toolchain-stable-push-restrict` (rule update; bypass only Integration 5003531, the hpo-author App per decision 0011, and DeployKey), both `enforcement: active` on `refs/heads/toolchain/stable`. `toolchain.py`'s docstring and `PUSHERS`, its push refusal, and `instruments/toolchain.py.md` now name both. `promote --init` was already done (dismissed in the design, section 1).
- carry 4 (part E): `replay_draws.py` `gh_api()` adds `--allow-escape-sequences` once per process when `gh api --help` lists it; `gh()` reads through it. New `--self-test`, wired as governance.yml step `replay_draws`, its closure recorded by `selftest_scope.py record --step replay_draws`.
- carry 2 residue (D (viii)): `cloud_dispatch.py` `KERNELS_LINE` sends the fixer and the reviewer to `cloud-setup.sh --kernels <command>` for a diff under `custom_components/`; the Haswell pin is kept, as the design rules (one kernel per seat is not CI's draw). The carry's `kernels` figure is the design's re-measurement at 180261f94a and was not re-run here: this residue is prompt text and no figure of it depends on the kernel set.

## Head

50a28e51ca4f0a2ea452d3a38fc6347ca2594aee (origin/main 795b2fe72aab5dcbe4d2fad215f7970b988d2c30, 2026-12-04T06:58Z).

## Mutation proof

- `python3 -I tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'tools/audit/seat/replay_draws.py:80 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/replay_draws.py --self-test'`: `PROOF tools/audit/seat/replay_draws.py:80 LINE_REVERT: killed by tools/audit/seat/replay_draws.py, which the diff changed; green on the head and on an inert edit`
- Hand mutations of the added `cloud_dispatch.py` lines, each run as `python3 -I tools/audit/seat/cloud_dispatch.py --self-test` and restored:
  - `+ KERNELS_LINE` dropped from the fixer body: `201 checks, 1 failed` (the kernels arm).
  - `+ KERNELS_LINE` dropped from the reviewer body: `201 checks, 1 failed`.
  - `KERNELS_LINE` appended to the shared setup line (every role told): `201 checks, 1 failed`.
  - head: `201 checks, 0 failed`.
- `toolchain.py` changes text only (docstring, `PUSHERS` in the push refusal); no predicate moves. Unpinned: the refusal's wording, read by no caller (`git grep -n "origin refused the push"` names only `toolchain.py`).

## Null control

- `replay_draws.py --self-test`: a fake gh whose `gh api --help` omits the flag gets plain `api|<path>|`. On this seat's real gh 2.89.0 (`gh api --help | grep -c allow-escape` prints 0), `replay_draws.gh_api()` returns `('gh', 'api')`, so a gh predating the flag is called as before.
- `cloud_dispatch.py --self-test`: no role but the fixer and the reviewer carries `--kernels` (same arm); the reviewer's handoff render carries it too.

## Figures

- `python3 -I tools/audit/seat/replay_draws.py --self-test`: `replay_draws self-test: 0 failed` (2 cases).
- `python3 -I tools/audit/seat/cloud_dispatch.py --self-test`: `cloud_dispatch self-test: 201 checks, 0 failed`.
- `python3 -I tools/audit/seat/toolchain.py --self-test`: `toolchain self-test: 42 checks, 0 failed`.
- `gh api repos/tvofi/heatpump_optimizer/rules/branches/toolchain/stable --jq '[.[]|{type,ruleset_id}]'`: non_fast_forward and deletion from 28726572, update from 28726563; the predecessor's read at e648b60aae printed `[]` (no rule), the control.
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `160 self-testing, 160 wired, 0 unwired`; at the base with the self-test added and no step, `UNWIRED tools/audit/seat/replay_draws.py`.
- `python3 -I tools/ci/selftest_scope.py static`: `133 gated step(s), 0 problem(s)`; before the record, `STALE ... missing ['replay_draws']`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D`: `MODE: FULL`, reason `tools/ci/selftest_closures.json changes the gate itself`; left to CI (fixer.md step 5).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `git merge-tree --write-tree 093b85fdd46824d82dc96350ad8737b9425dac39 HEAD`: clean, so this part and #4075 merge in either order.

## Red checks

none

## Forward-carry

none

## Friction

none
