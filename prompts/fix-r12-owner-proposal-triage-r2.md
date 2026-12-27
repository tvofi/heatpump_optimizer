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
HPO_SEAT_KEY: role=fixer group=r12-owner-proposal-triage-r2 model=pro
- Role/Topic: `fixer` / `r12-owner-proposal-triage-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-proposal-triage-r2`, `refs/heads/handoff-body/r12-owner-proposal-triage-r2`

---

# Fixer Task: R12-OWNER-PROPOSAL-TRIAGE r2 (add missing P869 for N-untranslated-splice)

Base: `refs/heads/handoff/r12-owner-proposal-triage` (`81a6fb7a10`) on `origin/main` (`5058e9d1086f`).
Independent review verified P849-P868 cleanly and found 1 sole blocker + 1 minor note:
1. **Blocker (`omitted-mandatory-class-barrier-N-untranslated-splice`)**:
   - `dev/audit/rounds/round11/sweep-N-untranslated-splice.md:64-70` explicitly routes its proposed barrier to round-end triage (`barriered: false`).
   - `dev/audit/config/bugclasses.json` records `N-untranslated-splice` as `status="open"`, `barrier=null`, `total=9`, `class_rca_on_record=true`, and `dev/audit/rca/R11-N-untranslated-splice.md` passed the cost test by `105.3x` (`857 s/release` vs `8.1 s/release`).
   - Add an explicit `## P869:` ruling in `dev/programme/triage/r12-roundend.md` (verify current live seam state in `services.py` / `card.js` after `R12-SEAM-services-repairs-F` and rule `ACCEPT` with new size-S group `R12-PROP-UNTRANSLATED-SPLICE-BARRIER` or `REJECT`/`DEFER` with verified evidence), update the Summary Triage Table + Totals line (line 80), and update Sources Enumerated (line 391).
2. **Note**: In `P851` Spec 3 (line 341), fix the inaccurate claim that `merge_train.py posted-verdict` prints literal `NONE` on no prior verdict (it prints diagnostic text e.g. `no confirmed verdict on the bus (verdict/<n>)` and exits 1).

Verify `tools/audit/seat/roster_edit.py` parses all P849-P869 headings and Verdict lines cleanly, and `git merge-tree --write-tree origin/main HEAD` is clean.
Push to `refs/heads/handoff/r12-owner-proposal-triage-r2` + body to `refs/heads/handoff-body/r12-owner-proposal-triage-r2`.
