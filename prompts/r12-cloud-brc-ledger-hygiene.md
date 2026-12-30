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
HPO_SEAT_KEY: role=fixer group=r12-cloud-brc-ledger-hygiene model=inherit
- Role/Topic: `fixer` / `r12-cloud-brc-ledger-hygiene`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `d3371c25c8`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-ledger-hygiene`

---

Fix every stale mutation-ledger entry on `origin/probe/pre-t-brc-preview-1925` (`d3371c25c8`, the join of `f3456`, `l1-tankmem`, `speed-c`, `small-rad`) so `tests/mutation_table.py` starts cleanly with ZERO ledger-vs-inventory refusals (`msg-r12-brc-ledger-1945`)!

1. Fetch `--no-tags origin refs/heads/probe/pre-t-brc-preview-1925`, checkout `d3371c25c8`.
2. Run `python3 tests/mutation_table.py --check` (or `python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --max 9999` if `--check` isn't a flag — check `--help`!).
3. Specifically address `custom_components/heatpump_optimizer/zone_physics.py:simulate_nzone RETURN_DEL 52aa7d43` (where `speed-c` changed `return _assemble_nzone_run(...)`) AND any further stale ledger entries reported until the inventory check passes cleanly with ZERO refusals!
   - If the line only changed form, move/update the entry to the new line and verify its reason/pin still holds; if the line is gone, remove the stale entry.
4. Touch ONLY `tests/mutation_ledger/` files (zero production edits, zero budget edits).
5. Verify the exact command (`python3 tests/mutation_table.py --check` / inventory check) exits `rc=0` and record its exact command + verbatim last line in the commit body and status note.
6. Commit with author/committer `tvofi <70032254+tvofi@users.noreply.github.com>`, push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-ledger-hygiene`, and stop cleanly.
