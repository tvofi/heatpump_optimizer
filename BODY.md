Nightly run 50715060230 on main 924c213a2d refused the mutation table because the null control `custom_components/heatpump_optimizer/__init__.py:38 NULL_COMMENT` was killed by `tests/entities.py`'s gate-lease hardening check, on `grandchild_alive=True`. The check is not wrong. It found a real race in `tests/gate_lock.py`'s `run_group`, and the race only opens under load. `gate_lock`'s `__main__` installs SIGTERM/SIGHUP handlers that raise `SystemExit`. A signal landing inside `subprocess.Popen`, after the fork and before `proc` is bound, unwinds run_group before its `try`, so no `finally` signals the gate's process group and the group outlives the lease. Under the drain's load the check's SIGTERM fell into that window.

Fix: `run_group` replaces the unwinding handlers (SIGTERM, SIGHUP, SIGINT) with a recorder across the spawn (`_hold_signals`). Inside the `try` whose `finally` signals the group, it restores them and re-delivers what it recorded (`_release_signals`). A spawn that raises restores them before re-raising. Off the main thread nothing is replaced, because Python runs no handler there.

Check: the wrapper arm now has two cases. In the steady case the test sends SIGTERM while run_group waits, as before. In the spawn-window case a Popen shim sends it inside Popen on every run. Grandchild death is polled to a deadline instead of sampled after a fixed 0.3 s. The grandchild sleeps 300 s, past every deadline, and a wrapper that has to be killed fails the arm. A failed spawn must also restore the caller's handler. All four existing assertions are unchanged: one winner, a dead holder stolen, a live one not, run.sh unleased.

Alternatives considered:
- Lengthening the 0.3 s sample: the diagnosis shows the leak still alive at +5 s, so a longer sample hides nothing and fixes nothing.
- `pthread_sigmask` around Popen: the child inherits the blocked mask (bash then reads `SigBlk: 0000000000004000`, SIGTERM blocked), so the group would ignore run_group's own SIGTERM.
- `os.posix_spawn` with `setsigmask`: replaces Popen's wait and returncode handling with more code for the same guarantee.

## Head

113d47026177dde6527565bd1964d4487c7b4f3f is the head handed off. Every runtime figure below was measured at 13bda465ee; the handed-off head adds only the harness and its `tests/closures.json` classification: `git diff --stat 13bda465ee 113d470261 -- tests/gate_lock.py` prints nothing, and `tests/entities.py` changes only in one docstring sentence. Scoped scripts and harness rates were run on the worktree at 1e1ea8a23b's content, origin/main 924c213a2d, 2026-12-21 UTC.

## Mutation proof

`mutant_run.py --list --diff 924c213a...HEAD` draws no mutants: every changed line is under `tests/` or `dev/`. Each was mutated by hand on a `git archive HEAD` copy, then the check was run through the harness's compile of `_gl_lease_hardening` (`--load 0 --runs 1`):
- `tests/gate_lock.py` `run_group`: `previous = _hold_signals(held)` → `previous = {}` (the revert): RESULT fails=1/1, `spawn_window_grandchild_alive=True`
- `_hold_signals`: the recorder `signal.signal(sig, lambda n, _f: held.append(n))` → `signal.signal(sig, handler)`: fails=1/1
- `run_group`'s spawn `except BaseException:` arm `_release_signals(previous, [])` → `pass`: fails=1/1, `failed_spawn_restores_handlers=False`
- `run_group`: `_release_signals(previous, held)` → `_release_signals(previous, [])` (held signal dropped): fails=1/1, wrapper hung, then killed. It survived the first cut of the check, whose 60 s grandchild died inside the 60 s wrapper wait. That is why the grandchild now sleeps 300 s and a hung wrapper fails the arm.

## Null control

The original check against the original `gate_lock.py` fails at a measured rate under load. The fixed check fails every run against the original `gate_lock.py` with no load, and passes every run against the fix under the same load (Figures).

## Figures

Instrument: `dev/audit/harnesses/gate_lease_spawn_window.py`, added in this PR. It compiles the given tree's own `_gl_lease_hardening` and runs it N times beside K `while True: pass` processes on a 4-CPU container. `base0` is `git archive 924c213a2d`. `base` is the same archive with the head's `tests/entities.py` copied in.
- Base check, base `gate_lock.py`, loaded: `python3 -I dev/audit/harnesses/gate_lease_spawn_window.py --tree base0 --runs 30 --load 32` → RESULT fails=4/30, every failure `grandchild_alive=True`. An earlier scratch run of the same function beside 32 bash spinners read 7/30, every failure the same field.
- Base `run_group` leak, loaded: `python3 -I dev/audit/harnesses/gate_lease_spawn_window.py --tree base0 --groups --runs 25 --load 32` → RESULT leaked=5/25, all with `wrapper_rc=143`. The handler ran and the group was never signalled: alive 5 s after the wrapper exited, not slow to die.
- Head check, head `gate_lock.py`, loaded: `python3 -I dev/audit/harnesses/gate_lease_spawn_window.py --runs 30 --load 32` → RESULT fails=0/30. A second 30-run scratch measurement at 03ce95614c read 0/30, then one at 13bda465ee read 0/30.
- Perturbation, head check against base `gate_lock.py`, unloaded: `python3 -I dev/audit/harnesses/gate_lease_spawn_window.py --tree base --runs 5 --load 0` → RESULT fails=5/5, every failure `spawn_window_grandchild_alive=True`.
- Scope: `python3 tests/closure.py select --diff 924c213a2d` → `MODE: SCOPED -- 4 script(s) run, 40 scoped out`. With `PYTHONPATH=tests/hastub`: `tests/class_ratchet.py` rc=0; `tests/entities.py` rc=0; `tests/harness_headers.py` ALL 112 HARNESS HEADER CHECKS PASSED; `tests/doc_claims.py` ALL 476 checks PASSED after the docstring split. Its first run refused `long units 405 -> 406` on the spawn-window docstring. `python3 tests/structure.py` STRUCTURE RATCHET PASSED.
- `python3 tools/pr/ci_predict.py --apply-inert` → `CI PREDICT: no closures, fast, governance or instrument red predicted against 924c213a2d6e` after it wrote the harness into `class_ratchet.py`'s and `harness_headers.py`'s inert reads.
- Seams: `_gl_lease_hardening` has two other fixed sleeps, the 0.5 s before `taken_after_gate_dead` and the 1.0 s after run.sh's banner. Neither read false in any of the 120 loaded runs above. They are left alone and are not a claim of determinism.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
