R11-CARRY-MACHINERY-CHECK, second pass. Carries 0 to 4 merged in #4026 (30d1fee7ee). This pass builds carry 5 and dismisses carry 6 with a number.

- Carry 0 (the push-time ci-ratchet advisory arm and the prelude-cancelled exclusion): built in #4026 (30d1fee7ee, an ancestor of this head). Its self-test arms are in `tests/ci_ratchet.py --self-test`.
- Carry 1 (L3, a machinery check that cannot read its input prints unread): built in #4026, in `tests/ci_ratchet.py` and `tools/audit/seat/review_packet.py`, with `tools/audit/seat/unread.py`.
- Carry 2 (PC-1113-15, `introduced-red: pending` on a running self-tests job): built in #4026, `review_packet.py`.
- Carry 3 (the two sweep candidates): answered in #4026. The first is covered by `merge_train.introduced_at` reading only the head's job; the second is carry 2.
- Carry 4 (the previous verdict on the probe refs): built in #4026, `review_packet.py` `previous_verdict`.

- Carry 5 (D13-s2-01, class N-vocabulary-drift, #3766), item (a): `.claude/workflows/web-fix-wave.js` `VERDICT_CLASSES` now teaches the nine `tools/audit/seat/bus.sh` `MECHANICAL_CLASSES` words it lacked (`ci-red ci-wait ci-pending ci-cancelled red-unanswered body contract carry ungated`). Each gets a `VERDICT_CLAUSES` row of `null`, because fixer.md's mechanical-only paragraph is not a numbered step. `bus.sh`'s self-test now refuses a `MECHANICAL_CLASSES` word that the wave's literal lacks. The wave's list stays the one table, and `bus.sh` keeps only the subset it routes as mechanical.
- Carry 5, item (c): `KNOWN_STAGES` now knows every word that `tools/audit/seat/roster_lib.py` `STAGE_KIND` registers, and `STAGE_ALIASES` routes each one:
  - `not-started`, `planned` and `queued` go to the fresh-fixer path.
  - The words that name work live in another seat (`design`, `design-review`, `in-progress`, `in-flight`, `fixing`, `handoff`) and the settled words (`rca-done` and the five dispositions) are held like `blocked`. The wave starts no fixer over them, and the result's `skipped` names the raw stage.
  - Holding is the fail-safe choice. A held group's dependents read "dependency not merged", which is the same outcome as a group the wave does not run.
  - `roster_lib.py`'s self-test, beside the registry, reads `web-fix-wave.js`'s `KNOWN_STAGES` literal and refuses a registered word that the literal lacks. `tools/policy/check-wave-script.mjs` group 8b drives `fixing` (held) and `not-started` (a fixer).
  - The comparison sits on the Python side because `codeowners_gap.py --check` counts a path literal in `check-wave-script.mjs` as an unpinned load of `roster_lib.py` and of `topic_grammar.py`, which `roster_lib.py` imports, in the `wave-script` job. The first cut put it there, and `uncovered_files` went from 0 to 2.
  - Alternative rejected: the wave reading `roster_lib.py` at run time. A workflow script has no file read of its own (it reconciles through agents), so the derivation is enforced as a check instead.
- Carry 6 (r11-instr-mutation-proof item 9491f0e4): dismissed: the review gate already carries a pin-only move, and wiring `--pin-only` in would loosen it. Re-review on a moved head is decided by `review_carry.py` `classify` → `app_approve.sh --carry` (callers `bus.sh dispatch`, `cloud_relay.sh`, `merge_train.py`). That path already carries mutation-autofix's pin commit through `bot_paths`/`bot_author`. No self-test pinned this until now; `review_carry.py`'s self-test now does, in three arms. `mutant_run.pin_only` keys on the author name alone and on paths. On the three shapes in Figures, the gate carries 1 and `--pin-only` carries 3. The two extra are a rewrite of a ledger row the reviewed head holds and the bot's name with another email, and the gate re-reviews both on purpose. So `--pin-only` stays an instrument with no gate caller.

## Head

902b9b28579df73b289cda3005dbe2c6f266b573, measured. Merge base 2bccf085c19e (origin/main at the cut, 2026-12-03). The brief's base 9efc23202f is an ancestor of it. The step ref `handoff-wip/r11-carry-machinery-check` held the first pass's BLOCKED tip (99dae0cda2). Deleting the ref was refused with HTTP 403, so each step was pushed fast-forward as a `-s ours` merge commit carrying the head's tree.

## Mutation proof

Each mutant was applied in a `git archive HEAD` copy, then its self-test was run:
- `tools/pr/app_approve.sh` `bot_paths`: the `ci: pin killed mutants` arm emptied. `review_carry.py --self-test`: 35 checks, 1 failed: "a mutation-autofix pin commit adding a ledger row answers CARRY".
- `app_approve.sh`: `--diff-filter=A` changed to `AM` and the `git cat-file -e "$v:$p" && continue` line removed, together. 1 failed: "a pin commit rewriting a ledger row the reviewed head holds answers FRESH-REVIEW". Either mutant alone survives, because each guard alone keeps a rewritten reviewed row visible. The arm pins the pair.
- `app_approve.sh`: the `bot_author` comparison replaced by `true`. 1 failed: "the same pin commit under the bot's name and another email answers FRESH-REVIEW".
- `web-fix-wave.js`: `'fixing', ` deleted from `KNOWN_STAGES`. `python3 -I tools/audit/seat/roster_lib.py --self-test`: 127 checks, 1 failed: "every STAGE_KIND word is one .claude/workflows/web-fix-wave.js KNOWN_STAGES knows (the wave routes or holds it) (got: absent=['fixing'])". The scope line reads `18 registered stage(s), 1 absent`.
- `web-fix-wave.js`: `'ungated',` deleted from `VERDICT_CLASSES`. `bash tools/audit/seat/bus.sh --self-test`: 250 checks, 1 failed: "every MECHANICAL_CLASSES word is a web-fix-wave.js VERDICT_CLASSES word (missing: ungated)".

## Null control

- The two mutants just above are the null controls for the new checks. Each new check reads its defect when the fix is reverted one word, and passes at the head.
- `block_classes.mjs` at the merge base (vocabulary not unified) reads `bus_mechanical_not_in_wave=9`, and at the head 0. Its untaught count falls by exactly the 71 verdicts in the bus vocabulary (214 to 143). The other 143 verdicts carry words that neither table teaches, so they are outside this carry.
- Carry 6: the add-row shape, where the gate and `--pin-only` agree (both carry), is the control for the two shapes where they part.

## Unpinned sites

Instrument: `python3 -I tools/audit/seat/mutant_run.py --diff 2bccf085c1...HEAD --path <file> --cmd '<the file's own --self-test>'` at 902b9b2857, with `--in-place` for `roster_lib.py`, whose self-test fails in an archive copy (`BASELINE FAILS`).
- `tools/audit/seat/review_carry.py`: 21 mutants, 9 not killed, all in `self_test`:
  - Equivalent, each arm's answer unchanged:
    - `:357 CALL_DEL`, `os.makedirs` in `pin`: the directory exists from `:368`.
    - `:359 CALL_DEL`, the row text not written: an empty file is still an added row, or a rewrite of the reviewed one.
    - `:370 CALL_DEL`: the same for the reviewed row.
    - `:364 CONST_SWAP`, `check=True` to `False`: the commit always has content and succeeds.
    - `:367 CALL_DEL`, `checkout -b fix/pin`: the base commit lands on the current checkout and is still every pin's parent.
    - `:381 CALL_DEL`, the closing `checkout fix/x`: the next block checks out its own branch.
  - `:374`, `:376`, `:378 STMT_DEL`: each deletes one of the three new `check(...)` statements, so the self-test stays green by construction. What they pin is proven by the `app_approve.sh` mutants under `## Mutation proof`.
  - Before this pass, `:377` (the third arm's `answer`) survived because its check re-read the second arm's `v`. Each arm now checks its own answer inline.
- `tools/audit/seat/roster_lib.py`: 6 mutants, 1 not killed: `:1351 STMT_DEL` deletes the new `check(...)` itself. Its predicate is proven by the `'fixing'` mutant under `## Mutation proof`.
- `tools/` has no mutation-autofix lane (`fixer.md` step 2), so these are answered here.

## Figures

- `node dev/audit/rounds/round11/D13/s2/block_classes.mjs`, the finders' harness re-run on the committed window snapshot:
  - Merge base 2bccf085c1: `bus_mechanical_not_in_wave=9 words`, `untaught_in_bus_vocabulary=71 verdicts`, `untaught_blocked=214`, `class_other_routed=214`, `blocked_verdicts=448`.
  - Head (`--no-window-read`): `bus_mechanical_not_in_wave=0`, `untaught_in_bus_vocabulary=0`, `untaught_blocked=143`, `class_other_routed=143`.
  - The carry's "9 of 12" reproduces at the merge base.
- Stage census. Rule: the `("<word>", "<kind>")` rows of `roster_lib.STAGE_KIND`, less the words in `web-fix-wave.js` `KNOWN_STAGES`.
  - Merge base: 15 of 18 absent (`not-started planned queued design design-review in-progress in-flight fixing handoff rca-done deferred refused refuted absorbed carries-open`). The carry's "14 of 18" was a snapshot, and `STAGE_KIND` has grown since.
  - Head: `roster_lib.py --self-test` prints `scope  18 registered stage(s), 0 absent from web-fix-wave.js KNOWN_STAGES`.
- `python3 -I dev/audit/harnesses/pin_only_vs_carry.py` (new, classified inert by `ci_predict.py --apply-inert`) at the head: `shapes=3`, `gate_carries=1`, `pin_only_carries=3`, `pin_only_over_gate=2`. Neither tool changed in this diff, so the merge base reads the same.
- Self-tests at the head, each run with `python3 -I`, `node` or `bash` from the tree root:
  - `roster_lib.py --self-test`: 127 checks, 0 failed.
  - `check-wave-script.mjs`: 300 passed, 0 failed (its one `FAIL` line is the deliberate `(probe, expected) threw` probe).
  - `bus.sh --self-test`: 250 checks, 0 failed.
  - `review_strength.py --self-test`: 141 checks, 0 failed.
  - `review_carry.py --self-test`: 35 checks, 0 failed.
  - `policy_lint.mjs --self-test`: 0 errors across 58 policy files.
- Scoped gate: `tests/closure.py select` printed `MODE: SCOPED -- 2 script(s) run, 36 scoped out`. Its run set is `tests/doc_claims.py` (449 checks passed) and `tests/entities.py` (2856 entity checks passed; its 54 `FAIL` lines are the script's own null-control probes), run at f0da82233d. The later delta touches neither script's closure. `python3 tests/structure.py` passed. `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check` reads `uncovered_files=0`, at the merge base and at the head. `python3 -I tests/throwaway_git.py --check` reads `0 raw git init or clone site(s) refused`. `node tools/policy/agreement.mjs` reads `divergent=0 unregistered=0`, after the two `KNOWN_STAGES` grammars were registered (it printed `unregistered=2` before). `python3 tools/ci/selftest_scope.py record` was run for steps `verdict-bus` and `roster-library`, which now read `web-fix-wave.js`.

## Red checks

none

## Forward-carry

none

## Friction

none
