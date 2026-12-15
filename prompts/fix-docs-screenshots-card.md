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
HPO_SEAT_KEY: role=fixer group=r11-docs-screenshots-card model=pro
- Role/Topic: `fixer` / `r11-docs-screenshots-card`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r11-docs-screenshots-card`, `refs/heads/handoff-body/r11-docs-screenshots-card`

---

You are the **Fixer** (`dev/governance/roles/fixer.md`) for newly unblocked Round 11 group **`R11-DOCS-SCREENSHOTS-CARD`** (`size: S`, `source: user`, `R11-DOCS-SCREENSHOTS` `#4304` just merged at `39bab0c3f9a2`).

Read first in a detached worktree of `origin/main` (at or after `39bab0c3f9a2`):
1. `CLAUDE.md`, `dev/governance/roles/fixer.md`, `dev/governance/rules/claim-files.md`.
2. Roster entry `R11-DOCS-SCREENSHOTS-CARD` in `origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json` (plus `PR #4304` commit `39bab0c3f9a2` to see which images `R11-DOCS-SCREENSHOTS` already refreshed vs what belongs to Part 2).

## Scope (`R11-DOCS-SCREENSHOTS-CARD` Brief + 2 Carries)
- Own files ONLY: `docs/img/card/**` (`make_card_figures.mjs`, `pages.json`), `docs/img/model/card-dhw-band-weekly.png` (`make_card_weekly_figure.mjs`), `docs/img/readme/**`, `README.md`, `docs/dashboard-card.md`.
- Re-render every image produced from `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`git ls-files docs/img/card docs/img/model/card-dhw-band-weekly.png` + any card-rendered image in `docs/img/readme/**`) against live `origin/main` in both themes (`dark` / `light`), comparing byte-for-byte / visually against committed PNGs:
  1. **Carry `898423b4`**: verify `docs/img/card/card-plan-chart.png` shows an active series cleanly (both previously started hidden; turn on a series if needed to demonstrate the feature!).
  2. **Carry `a0e752f6`**: check `docs/img/card/advisor-*.png`, `savings-*.png`, `setup-*.png`, `plan-*.png`, `plan-why-*.png`, `health-*.png`, `tile-*.png`, `options-hot-water-by-day.png`, `card-dhw-band-weekly.png` via `tests/card_browser.mjs` / `make_card_figures.mjs` / `make_card_weekly_figure.mjs`. Notice if `R11-DOCS-SCREENSHOTS` (`#4304`) already refreshed any of these at `39bab0c3f9a2`, mark unchanged PNGs as `current` and do NOT churn byte-identical or noise-only renders!
- Note: if headless Chromium / Playwright is missing on the cloud VM and cannot render `tests/card_browser.mjs` / Puppeteer, stop cleanly and report `BLOCKED: no headless browser on cloud VM` (push nothing) so the orchestrator can dispatch locally.
- Verify targeted checks: `node tests/card.mjs`, `tests/doc_claims.py`, `node tools/policy/policy_lint.mjs --pr-body`, `ref_privacy.py body-lines`, `tests/closure.py selftest` (remember `INERT_EXCEPT` — do NOT add unlisted image opens to `doc_claims.py`), `ci_predict.py --base origin/main`.
- Push code to **`refs/heads/handoff/r11-docs-screenshots-card`** and paired PR body (listing every image verdict: `current` / `replaced` / `removed`, plus before/after & carries disposition) to **`refs/heads/handoff-body/r11-docs-screenshots-card`**.
