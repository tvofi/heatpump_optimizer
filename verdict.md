Fix review: merge 016bf854da142bd1a98ce85a2825371d5f2c5b14

bus-nonce: 2a9f834ba5a9630cfbf15ceda6e11825

Round 1 (full review; no earlier verdict). Head re-read over REST at verdict time: 016bf854da142bd1a98ce85a2825371d5f2c5b14, author hpo-author[bot].

## Notes

- Note: owed-red-answered: `governance / policy-docs` and `gate` (both in `merge_train.py owed-reds`) are red at this head on `machinery_ratchet` `FAIL target nonproduction_merges 419 <= 406 + band 5`, a merge-window cap graded on the base, not on this diff; the body's `## Red checks` answers both and names the cheaper detector (`machinery_ratchet.py --check-event`). Per C5 this is a note, not a block; per C8 the relay will refuse to post `merge` while the head is red, and clearing it is the ratchet's remedy (production work landing, an earned exemption, or an owner raise), not a change to this diff. Carry: dismissed: answered in the PR body's ## Red checks; the remedy belongs to the ratchet's owner, not this diff.

## Findings

none

## Evidence

- Scope: `tests/closure.py select --diff 1a50e099 --workdir <tmp>` printed `MODE: SCOPED -- 5 script(s) run, 37 scoped out` (ev/closure-select.txt), matching the body. (A first run of mine with `--workdir .` wrote scope.* files into the worktree, which made it read FULL; I removed them and re-ran. That was my error, not the PR's.)
- Merge: `git merge-tree --write-tree origin/main 016bf854da142bd1a98ce85a2825371d5f2c5b14` exit 0, no conflict.
- Step 1, mutation: no production line in the diff, so `mutant_run` draws nothing. I hand-mutated `tests/nightly_ha.py` and ran the new entities.py check sliced from `class _A9Hass` to its `R.check` (ev/slice.py, ev/mut.sh; the runner and mutants are mine, not the finder's). Head: ok. M1 in-loop settle reverted to `async_block_till_done()`: KILLED. M2 `wait_background_tasks=False`: KILLED. M3 first-sample settle deleted: KILLED (leak under setup work reads True). M4 the `wait_for` bound set to None: KILLED (hang, timeout 124). M5 settle made a no-op: KILLED. M6 TimeoutError re-raised: KILLED. M7 settle moved before the reload: KILLED. M8 bound 0.001 s: KILLED. No survivors.
- Null control: the same slice against base `1a50e099`'s `tests/nightly_ha.py` FAILS (`bounded solve=[False, ... max t/l/s=6/1/1]`), matching the body.
- Vacuous probe (`proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt).
- Step 2, finder's harness (the real-HA nightly lane, cited from CI, not re-run). At #4329's head eb6742a0 (the finding's reading; its merge is the base) both lanes read `FAIL a9:no_growth` (floor `max t/l/s=3/47/19`, stable `3/93/57`). At this head `tests / nightly-ha (floor)` and `(stable)` read `ok a9:no_growth` (`1/47/19`, `1/93/57`), `ALL 66 checks PASSED`. Each lane took about 3 min wall, so no settle hit the 60 s bound in practice (ev/nightly-ha-*.log, ev/base-4329-nightly-*.log). The body's planted-leak run on real HA is the fixer's. The control that a leak stays red is reproduced on the stub by `_a9_leak_bg`, `_a9_leak_loop` and `_a9_leak_busy`, and by M3/M7.
- Step 6, class: by scout grep, `_growth_snapshot` and `asyncio.all_tasks` are reached only from `_async_check_a9`. The other `async_block_till_done()` sites (a4, a5_options, hb_settle, a8, boot) do not sample task counts, so this is a one-seam class. The body names no enumeration rule; that rule returning nothing is one seam, not compliance. D12: the diff is tests-only and reaches no D12 axis.
- Steps 4, 5, 14: no golden, claim file, VERSION, manifest, notes heading or budget is touched (three-dot diff vs 1a50e099). No metric moves.
- CI: `merge_train.py classify 016bf854da142bd1a98ce85a2825371d5f2c5b14 --pr 4334` printed `RED 016bf854da142bd1a98ce85a2825371d5f2c5b14 pending: none red: gate` (rc 1). Cloud CI ref ciproxy/4334-016bf854 RESULT.md reads `VERDICT: PASS` at this head. Live GitHub checks: `tests / mutation`, `tests / fast` x3, `nightly-ha` x2 and `pr-contract` are green. `governance / policy-docs` fails in step machinery_ratchet only (ev/policy-docs.log, tail). `tests / nightly-status` is red but outside owed-reds.
- Figures re-derived: the 5-script scope, the mutants, the null-control line and the CI nightly-ha readings all match the body. I did not re-run the body's per-script PASS counts or the sandboxed Docker real-HA runs; I cite CI's runs instead.
