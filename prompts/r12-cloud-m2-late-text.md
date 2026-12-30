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
HPO_SEAT_KEY: role=fixer group=r12-cloud-m2-late-text model=inherit
- Role/Topic: `fixer` / `r12-cloud-m2-late-text`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-m2-late-text`

---

Apply user-text-only truth repairs for **Merge 2** from `origin/probe/pre-t-late-4965-4968-4974` (`80f6224834`, `RESULT.md` section 2) cleanly as ONE atomic commit on top of `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b` (`origin/handoff/r12-m1-final`) on clean Linux cloud hardware!

## Exact Directive & Strict Rules
Fetch `--no-tags origin refs/heads/handoff/r12-m1-final` and `origin/probe/pre-t-late-4965-4968-4974`, checkout `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`, and read `origin/probe/pre-t-late-4965-4968-4974:RESULT.md` section 2 in full.

1. **Priority order**:
   - First: **`S1–S6`** (all 7 catalogues each: `strings.json` + `translations/{da,de,en,fi,nb,sv}.json`, plus `docs/setup.md:237` for `S1`).
   - Second: **`C1–C3`** (blocked in `probe/rev-4965-07fabdfe` before `#4965` merged and never fixed).
   - Third: the other **`C`** and **`W`** rows in `docs/` and `README.md`.
   - **`P1–P7`** are code/test comments: **LEAVE ALL `P1–P7` FOR ROUND 13** (do not touch them).
2. **Verify every cited code line yourself before editing**:
   - Read each cited code line in the checkout before changing the sentence.
   - Where the table says **`1x`** and you cannot confirm it from the code, **leave the sentence unchanged and list its ID**.
3. **Text only, zero behaviour change**:
   - Do NOT change any production Python behaviour (0 AST change).
   - Move any pin in `tests/entities.py` or `tests/doc_claims.py` that quotes a changed sentence (e.g. `S2`'s `max_temperature` pin in `tests/entities.py`) cleanly alongside the text edit.
   - Keep every translation key and placeholder intact; keep `strings.json` byte-identical to `translations/en.json`; avoid straight single quotes where `doc_claims.py`/`entities.py` forbid them; keep markdown tables valid (`node tests/md_tables.mjs`).
4. **Big-batch boundary**:
   - If a sentence describes something the big batch (`Batch R + Combi`: combi tank, engine) changes, **leave it to the big batch and list its ID**.
5. **No budget raises / no forbidden files**:
   - Do NOT touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt`.
   - Author & Committer: `tvofi <70032254+tvofi@users.noreply.github.com>`.
   - Push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-late-text` (do NOT push `handoff-body/*`, `handoff/*`, `probe/*`, `review/*`).

## Verification at Committed HEAD (exact unpiped `rc` + verbatim last line + NOT RUN list)
- `python3 tests/doc_claims.py`
- `node tests/md_tables.mjs`
- `python3 tests/comment_ratchet.py`
- `python3 tests/structure.py`
- `python3 tests/entities.py` (WHOLE!)
Include in the commit message body AND queue status note:
- Exact lists of: **IDs taken**, **IDs left (with reason: unconfirmed 1x or big-batch)**, and **IDs moved to Round 13 (`P1–P7` + any deferred)**;
- Exact unpiped `rc` + verbatim last line of every script run, plus every relevant script NOT run.
Push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-late-text` and stop cleanly.
