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
HPO_SEAT_KEY: role=fixer group=d2-judge-270a5ff0 model=flash
- Role/Topic: `fixer` / `d2-judge-270a5ff0`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/d2-judge-270a5ff0`, `refs/heads/handoff-body/d2-judge-270a5ff0`

---

## HPO Cloud Seat Dispatch: CIPROXY
You are an autonomous measurement seat on tvofi/heatpump_optimizer. Follow repository policy and never modify production branches or open any pull request.
- Always fetch with `--no-tags`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, `RESULT.md`, or logs.
- Push ONLY your assigned return ref (`refs/heads/ciproxy/d2-judge-270a5ff0`) and stop cleanly.

--- SEAT ---
HPO_SEAT_KEY: role=ciproxy group=ciproxy-d2-judge-270a5ff0 model=flash
- Role/Topic: `ciproxy` / `ciproxy-d2-judge-270a5ff0`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/ciproxy/d2-judge-270a5ff0`

---

Never send push notifications. No tool footer, trailer or session link in any commit or result. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, run `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`.

Comms (owner ruling): `git fetch --no-tags origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with topic `ciproxy-d2-judge-270a5ff0`.

---

# ciproxy-d2-judge-270a5ff0

Run the repaired D2 6-second walk judge (`probe/job-d2-judge`) over all published plans in `refs/heads/ciproxy/d2-cand-0..3` using `probe/d2-form5` (`270a5ff064f180664d48b41365ca7895a426ceb7`). Zero solves; judge only. Do NOT modify any product code, do NOT judge or repair anything, and do NOT open any PR.

## Exact Steps

1. Fetch:
   - `git fetch --no-tags origin refs/heads/probe/d2-form5:refs/remotes/origin/probe/d2-form5` (expect `270a5ff064f180664d48b41365ca7895a426ceb7`)
   - `git fetch --no-tags origin refs/heads/probe/job-d2-judge:refs/remotes/origin/probe/job-d2-judge` (expect `2621fbf5568f2582aadbfcd3aca553db85aa6448`)
   - Record exact SHAs of `refs/heads/ciproxy/d2-cand-0..3` via `git ls-remote origin refs/heads/ciproxy/d2-cand-0 refs/heads/ciproxy/d2-cand-1 refs/heads/ciproxy/d2-cand-2 refs/heads/ciproxy/d2-cand-3`.
2. In a clean detached worktree at `270a5ff064f180664d48b41365ca7895a426ceb7`:
   - `git checkout 2621fbf5568f2582aadbfcd3aca553db85aa6448 -- cand`
   - Ensure Python 3.12+ with numpy (`eval "$(bash .claude/hooks/session-start.sh --env-lines)"` if needed; pass `"${PYTHON:-python3}"` as arg 2).
   - Run:
     `bash cand/judge.sh 270a5ff064f180664d48b41365ca7895a426ceb7 "${PYTHON:-python3}"`
   - Capture the exact exit code (`rc`) and verify `cand/table-judged.txt` exists and is non-empty.
   - Note: `cand/judge.sh` uses `xargs -P 4`; wait for completion cleanly and inspect `cand/judged/run.txt` for any `FAILED` lines.
3. Build a clean orphan commit containing:
   - `RESULT.md`:
     - `# ciproxy-d2-judge-270a5ff0`
     - `VERDICT: PASS` if `rc == 0` and `cand/table-judged.txt` is non-empty, else `VERDICT: FAIL`
     - Exact SHAs (`H=270a5ff064f180664d48b41365ca7895a426ceb7`, `judge=2621fbf5568f2582aadbfcd3aca553db85aa6448`, and all four `d2-cand-0..3` SHAs)
     - Python version, NumPy version, CPU model/core count, exact `rc`
     - Full text of `cand/table-judged.txt`
   - `cand/table-judged.txt`
   - `cand/judged/run.txt`
   - `cand/judged/lived-*.jsonl` (if total size > 25 MB, gzip each to `cand/judged/lived-*.jsonl.gz` so the push stays fast and compact).
4. Scan `RESULT.md`, `cand/table-judged.txt`, and `cand/judged/run.txt` for any absolute workstation, home, or temp directory path and run `python3 -I tools/audit/seat/ref_privacy.py guard` (or stdin scan against the diff if `ref_privacy.py` expects tracked tree) before pushing. Strip any temp path before committing.
5. Push ONLY to `refs/heads/ciproxy/d2-judge-270a5ff0` and confirm with `git ls-remote origin refs/heads/ciproxy/d2-judge-270a5ff0`.
6. Post comms `DONE` with the pushed 40-char SHA, exact `rc`, and top summary lines from `cand/table-judged.txt`, run `bash $HOME/seat_comms.sh done finished`, and end cleanly.

Comms topic `ciproxy-d2-judge-270a5ff0`
