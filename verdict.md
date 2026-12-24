Fix review: merge 209e438446e8e314cc13ac22a42ac4e5c5cfec8e
pending-ci: gate

Round 5, delta (50a225b2..209e4384), of PR #4899 (R12-OWNER-HOME-PATH). Body judged at 368c3a91de129b16e7fda0c47a3dcb963b44ca0b; it names this head. The delta is the re-cut the last round asked for: wiring repairs, two merges of main, and the root cause's account of them. Both blocking items are resolved, each by command. The last review stands at `probe/pre-4899-50a225b2`; the dispatch wrote that ref's name with an `-r3` it does not have.

## The blocked items (ev/blocked_items.out)

1. **The five red steps of `instrument-self-tests`: all green at this head.**
   - Raw `git init`: `throwaway_git.py --check` refuses 0 (5 before). `prepr.sh --self-test`: 628 passed, 0 failed.
   - The owner-only canary: `OWNER-ONLY CHANNEL HELD`, 48 arms, 0 failed.
   - The restore list: 29 files, 0 missing. The step that runs it, "the self-tests outside tools/audit/seat/", passes on its own run text.
   - The CI predictor: 0 failed (5 before).
   - The self-test scope: 0 problems, and its step passes on its own run text. Recording `push-names-the-host` again under strace here leaves the committed table byte-identical, so that entry is earned.
2. **`tests / closures`, UNDER-SCOPED: repaired.** `content_guard.py` is in the closures of `entities.py` and `class_ratchet.py`, the two suite scripts whose closures list `ref_privacy.py`, and in `INERT_EXCEPT`, without which no re-record is accepted.

## Proof that each repair is what turns its check green (ev/reverts.out, ev/mutants.out)

- Each repair undone alone turns its own check red: the three raw inits, the restore pathspec, the module not copied into the canary's tree, the old self-test table.
- The last round's mutants, unchanged: 12 of 12 killed, the unedited null green.
- The earlier rounds' harnesses, unchanged (`probe.py`, `hook_arm.sh`, `bus_arm.sh`, `bus_wedge.sh`, `roster_stale.py`): every verdict reads as at 50a225b2 (ev/harnesses.out).

## The merges

- Both merges of main in the branch hold no hand edit: `git show --remerge-diff` of each is empty past the driver's `resolved tests/closures.json`.
- The head merges into main 7e94959a and into main c9c5b96f without a conflict; for the second the driver prints `resolved` for `tests/closures.json`. On that second merge the raw-git, restore, scope, `ref_privacy.py --check`, claims and structure checks all pass.
- The pull request's own diff touches no version, notes, claim, golden, budget or `custom_components/` file.

## The class

A file that copies, restores or records what `ref_privacy.py` loads. The copy sites were read again: six bring both files. `leak_detectors.py`, `heartbeat.sh`, `tick_loop.sh` and `r10_tick_selftest_checkout.sh` bring `ref_privacy.py` alone and make no call with `--commits`, the only guard path that loads the module. The body says the same. No open site found.

## Run on this head or its merge with main 7e94959a

`class_ratchet.py`, `doc_claims.py`, `layout.py`, `structure.py`, `harness_headers.py`, `closure.py selftest`, `entities.py`: exit 0. `policy_lint.mjs`: 0 errors, and 0 on the body with the live reds named.

## Not done

- CI has not run on this head; the gate and the mutation table are CI's. The other gated steps the body counts were not run here, nor the macOS lane.
- `closures` was judged by the listing, not by recording `entities.py` again. A read still missing would be named by that job.

No finding items.

RESULT merge: 2 of 2 blocked items resolved, 0 new
