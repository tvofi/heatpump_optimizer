Fix review: merge 1644ba4259360501b547d04bd0133b3dbfd6d0af

bus-nonce: 16a43210071c3c91c4dd1230e16751ef
pending-ci: gate

## Summary

Test-only hotfix: `tests/debug_collect.py` renames its module-level `kept` to `kept_ring` (3 lines) so `closure.py no-copies` no longer reads it as a copy of production's `slab_seed.kept`. The new name is used at all three sites and nowhere else in the file. Nothing under `custom_components/` changes.

## Evidence

- Mutation proof, re-run in a detached worktree at 1644ba4259360501b547d04bd0133b3dbfd6d0af: with `tests/debug_collect.py` restored from origin/main, `python3 tests/closure.py no-copies` exits 1 with `COPY-CLAIMED: tests/debug_collect.py defines 'kept', which is production's slab_seed.kept` (ev/mutant_no_copies.txt). With the head's file, it exits 0: `closure: no test file defines a symbol production also defines`.
- `grep -nw 'kept|kept_ring'` at the head: `kept_ring` appears only at lines 126, 129 and 130, and the remaining `kept` matches sit inside string literals. No dangling reference to the old name is left, and the file parses.
- `python3 tests/debug_collect.py` cannot run here: neither local venv has `homeassistant` together with `paho`. I did not re-derive the body's figure of 194 checks passing. CI's `tests / fast` shards ran it, and they are green on this head (ev/check_runs.txt).
- vacuous_probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- `git merge-tree --write-tree origin/main 1644ba4259360501b547d04bd0133b3dbfd6d0af` exits 0, so it merges cleanly.
- The PR does not touch VERSION, the manifest, RELEASE_NOTES or the claim files. The three-dot diff is `tests/debug_collect.py` plus the PR's own row `dev/programme/delivery/4268.md`.
- There is no D12 matrix, because no file under `custom_components/` or `www/` changes. The finder's harness is the main-red check itself, `tests / closures`, which is success on this head.
- Role diff `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the role pack is current.
- CI at the head: all completed required checks are success. `tests / coverage` was still in_progress at about 03:27 UTC. Two `gate` roll-up runs (150904665291, 150907391176) concluded failure while jobs were still pending. `gate` is not in the owed-reds set (`tests / mutation`, `tests / typing`, `validate / validate-hacs`, all success here). The last classify line was `WAIT 1644ba4259360501b547d04bd0133b3dbfd6d0af pending: gate red: none` (ev/classify_last.txt), after about 33 minutes of polling.
- Body's Red checks name `tests / closures` and `gate` on main, with a cause, process state (b) and a countermeasure. I checked that the trigger was answered, not the answer itself.
