Fix review: merge ce6fdf1068b5a61948c89a4b0657f16841add1c8

bus-nonce: fe229b3b4d9ef785ec63e1cc11bc81a3
pending-ci: gate

## Evidence

This is round 2. It is a delta review over the reviewed head `d7575544b6`, which got a `merge` verdict with `pending-ci: gate`. The packet's scope line reads `delta`. The previous verdict left no open finding.

- The delta: `git diff d7575544b6 ce6fdf1068` covers 202+ files, nearly all from two merges of origin/main (`39c91a61a1`, then `19a1d2835f`). I compared the PR's own three-dot diff at both heads. `tests/guard_pins.py`, the 44 ledger rows, `pins-sysid/run.sh`, `pins-sysid/guard_pins.json` and `dev/programme/delivery/3978.md` have byte-identical added and removed lines at both heads. Two things changed. In `tests/closures.json`, only the base side of the `doc_claims.py` seconds line moved (main's 24.0 became 56.1; the branch's value is still 59.9). The other change is new: `d9a364219b`'s `dev/audit/config/scopes.json` re-cut (`ev/scopes_delta.diff`). No `custom_components/` file is in the delta, so the scope is not widened.
- The merge resolution at `0ee3c41788` is the `tests/guard_pins.py` import union, keeping one `topology` import. `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at this head prints `ALL 312 GUARD PIN CHECKS PASSED`, rc 0 (`ev/guard_pins_head.txt`). That count of 312 includes main's solver pins.
- The mutation proof, re-taken at this head: `bash dev/audit/rounds/round11/D3/pins-sysid/run.sh` prints `SURVIVED NULL`, then `KILLED` for all 62 entries, rc 0 (`ev/run_sh_head.txt`). The pins still kill every patch after main's merges.
- The scopes.json re-cut: `tests/g*` moves from D5 s8 to s10, and both blocks carry steps M1–M4. I ran `check_scopes.py --repo . --ref <ref> --scopes <that ref's scopes.json>` at three refs (`ev/check_scopes.txt`):
  - at `12d8008efc` (the head before the re-cut): `FAIL D5 ... over ledger.max_units 4500: s8 holds 4519 units`, rc 1;
  - at this head: rc 0, `s8:48f/0loc/3995u` and `s10:381f/0loc/2614u`;
  - at the merge base `19a1d2835f`: s8 4420u and s10 2090u.
  Coverage is `tracked=18774 in_universe=1855 unclassified=0` both before and after the re-cut. `check_scopes.py --seat D5-s10` owns 3 `tests/g*` files and s8 owns none. `check_scopes.py --self-test` prints `SELF-TEST passed (every perturbed scope refused)` (`ev/check_scopes_selftest.txt`). The body's figures 4519 against 4500 and s8 now 3995 reproduce. The commit message's other figures do too: 524 units moved, and s10 going from 2090 to 2614.
- Step 14, scopes.json: the movement is earned by the mechanism the cap's `_rule` prescribes ("a seat that grows past it is re-cut here, never sampled"). With the re-cut removed (`12d8008efc`), check_scopes refuses. The re-cut changes no step and no axis, and coverage is unchanged.
- Step 13: `git merge-tree --write-tree origin/main ce6fdf1068` gives rc 0 and tree `dc826094ca` (`ev/merge_tree.txt`). The head contains origin/main `19a1d2835f` (0 commits behind). `dev/governance/roles/` has no diff between the merge base and main.
- Paperwork, not blocking: three body lines and one commit-message figure do not hold at this head.
  - `## Null control`'s `ALL 216 GUARD PIN CHECKS PASSED` is the count at the old merge base `da9dee36`; this head reads 312.
  - The `## Head` line naming `46a69160457bc02f795ffd86e5470a968bcbf06e` names an object that origin does not serve (`not our ref`).
  - The `instrument-self-tests` red-check line calls `tests/guard_pins.py` "new", but it exists on main and the branch extends it.
  - `d9a364219b`'s message says s8 "held 4199 ... at the merge base" and that guard_pins adds 320. At `19a1d2835f` s8 measures 4420u, so 4199 does not reproduce. The figures the body itself states do reproduce.
- CI: from 02:46 to 03:17 UTC, every run of `merge_train.py classify ce6fdf1068 --pr 3978` printed `WAIT ce6fdf1068b5a61948c89a4b0657f16841add1c8 pending: gate red: none` (`ev/classify.log`). At 03:18 UTC the live read (`ev/checks_live.txt`) shows `tests / closures` and `tests / coverage` still in_progress. Every other context is success or skipped. The `gate` aggregate reads failure, but classify reports no red. The PR head was re-read at the end of review and is still `ce6fdf1068`.
- Carries: carry_audit at the head reports both body items routed.
