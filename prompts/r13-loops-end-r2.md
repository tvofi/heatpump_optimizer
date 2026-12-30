## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=R13-LOOPS-END-R2 model=pro
- Role/Topic: `fixer` / `R13-LOOPS-END-R2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `947d39862bffb4ce0533d3b949aa124ab808b6d1`
- Expected return ref(s): `refs/heads/handoff-wip/r13-loops-end`

---

# Group R13-LOOPS-end Round 2 (`r13-loops-end-r2`, Size S, NO PR, NO Merge Before v12.0.0)

- **Base**: `refs/heads/handoff-wip/r13-loops-end` (`947d39862bffb4ce0533d3b949aa124ab808b6d1`).
- **Return ref**: `refs/heads/handoff-wip/r13-loops-end` (push updated commits to this ref; **DO NOT** open a PR or touch `main`).
- **Source review**: Fetch `origin refs/heads/probe/pre-t-review-r13-loops-end` (`479c0591a8`) and read `RESULT.md` in FULL!

## All Five Blockers (B1–B5) + Notes to Resolve
- **B1**: `merge_train.py` `auto_train_argv` passes no lease: every normal start of the train by `add --auto` or sweep is refused. Pass a lease there and add a test arm that drives `launch_detached` into the real `train.sh`.
- **B2**: The end is announced and nothing ends: the train must end its own process tree at its end time and on a moved head through its exit trap, and register its lease in `leases/` while it runs.
- **B3**: A nested `_run_pg` in `hooks_setup.py` leaves the inner child alive after the outer limit.
- **B4**: Remove both added `killpg` calls in `pr_args.sh`; check the session before the reap. No process may be signalled after its number is free.
- **B5**: One red test for each refusal the review lists (failing test first -> green after!).
- **Notes to take with it**:
  - An upper limit for the end time.
  - A moved head is read from `origin`, not only from the local ref.
  - A loop whose end time passes while the machine slept gets one pass to renew.
- **Scope boundary**: Do **NOT** do Part 2 (the seven loops without any lease) yet — Part 2 is a separate commit series only AFTER Part 1 is approved!
- **Constraints**:
  - Bash 3.2 on macOS as well as Linux.
  - `--self-test` in every changed file; update `tools/audit/seat/instruments/` pages as needed.
  - No budget raised (`python3 tests/structure.py` must pass `rc=0`).

## Required Output in Commit Message & Status Note
- 40-char `HEAD` SHA pushed to `refs/heads/handoff-wip/r13-loops-end`
- Own replays BEFORE and AFTER
- Exact unpiped `rc` and verbatim last line of each `--self-test` and `python3 tests/structure.py` (plus explicitly list any script NOT run).
