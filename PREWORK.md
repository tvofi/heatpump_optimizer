STATUS: READY

# Pre-work for #4463: entity price source read before it is saved

- Base: origin/main `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` (also the merge base).
- Code head measured: `ff9c47bdf65a65485d550a6322184363b62751cd`, 2026-12-19 22:21 UTC. The only later commit adds this file.
- Owning seam: `config_flow.async_step_user` (entity and Tibber branches), `HeatPumpOptimizerOptionsFlow._entities_errors`, and `async_step_reauth_confirm`, which carried the same Tibber verdict mapping. No module was moved, split or renamed.

## The fix

- `price_entity_error(hass, entity_id, kept=None)`: returns `price_entity_required` for an empty field. Otherwise it reads the entity with `price_model.prices_from_entity_state`, the reader setup uses, and returns `price_<PriceFailure.kind>`, which is `price_entity_empty` or `price_entity_no_series`. This follows the existing `tibber_fetch_failed_<kind>` and `price_feed_stale_<kind>` key convention.
- `tibber_token_error(hass, token, kept=None)`: one copy of the verdict-to-error mapping that the user step, reauth and the entities page each repeated.
- A `kept` value is not re-checked. The options page re-reads a price entity only when the entity changes, or when the source was not already `entity`. This mirrors the existing rule that only a new Tibber token is validated, so a feed that is down for the moment does not block saving the rest of the page.
- The two new error keys are added to `strings.json` and all 6 `translations/*.json`, in both the `config.error` and `options.error` blocks.
- `docs/configuration.md` now describes the check on both price-sensor rows.
- Alternatives that lost:
  - Inlining the read at both seams duplicated the logic, and cost +12 `class_excess_loc` and +26 `module_excess_loc`.
  - Mapping `kind` to keys with a dict was a parallel mechanism to the `_<kind>` convention.
  - Re-reading an unchanged stored entity on every options save refuses an edit the user did not make.

## Harness

The harness is `B_price_entity_untested.py` from `git archive refs/heads/r12pre/find/D10-k1 harness`, sha1 `57ae49005adbb7238116ea40031ec4126f165f13`. Command: `PYTHONPATH=tests/hastub python3 harness/B_price_entity_untested.py`.

| metric | base 346ae68 | head ff9c47b |
|---|---|---|
| untested_accepted (of 3: absent, plain numeric, unavailable) | 3 | 0 |
| options_untested_saved | 1 | 0 |
| readable_accepted (null control, 48-row `raw_today`) | 1 | 1 |
| tibber_invalid_rejected (control) | 1 | 1 |
| setup_not_ready | 1 | 1 |

`setup_not_ready` reads flat on purpose. That arm drives `async_setup_entry` directly with a bad entry, and setup still refuses one, which the fix leaves alone. The change is measured by `untested_accepted` and `options_untested_saved`.

## Mutation proof

PROOF custom_components/heatpump_optimizer/config_flow.py:390 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit

- Command: `mutant_run.py --probe --diff 346ae68...HEAD --mutant '<that>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py'`. It was run at `a17a573`, before the ledger, test and doc commits. Those commits do not change `config_flow.py`.
- All 21 drawn diff mutants: `mutant_run.py --diff 346ae68...HEAD --cmd <same>` printed no `SURVIVED`, `FORKCAP` or `HAND-OWED` line and returned rc 0.
- Hand mutants of the predicates, each run with `config_flow_steps.py`:
  1. `parsed = None if False else …` (always re-read): killed, 2 FAIL.
  2. `kept = current.get(CONF_PRICE_ENTITY)` (ignores the source): it survived at first. The check *switching the source to a price entity stored under Tibber reads it* (commit 24729e6) was added for it, and it is now killed, 1 FAIL.
  3. `verdict = "ok" if False else …` (always asks Tibber): killed, 4 FAIL.
  4. `"invalid_tibber_token" if True else …`: killed, 4 FAIL.
- Null control: the unmutated head is green, `ALL 1056 checks PASSED`.

## Tests run

- Scope: `tests/closure.py select --diff 346ae68` printed `MODE: SCOPED -- 24 script(s) run, 19 scoped out`.
- Gate: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=346ae68 ./tests/run.sh` was run at `24729e6`, without the doc commit.
  - Every script was ok except two:
    - `doc_claims.py`: its first-screen anchor submitted an unseeded `sensor.nordpool`. It is fixed in ff9c47b and re-run: `ALL 476 checks PASSED`.
    - `structure.py` exit 2: `2 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED`, with no violation.
  - `env_drift.py --all 346ae68` was ok, so the goldens are unchanged. That is the D12 null control for installs that do not set the price keys.
- At ff9c47b: `config_flow_steps.py` `ALL 1056 checks PASSED`, `doc_claims.py` `ALL 476 checks PASSED`, and `md_tables.mjs` clean. The doc edit added `md_tables.mjs` to the scope.
- `tools/audit/archscore/score.py --diff 346ae68` printed `Architecture score: dS +0.0000 NULL`.
- Mutation ledger: `mutation_table.completeness_problems` named 14 pins whose sites the refactor removed (13 `killed_by` and 1 `survivor_triage`). They are deleted in ed643ef, and it now returns `[]`.

## D12 matrix (axes the diff reaches)

price source {entity, tibber} × seam {user/reconfigure, options entities} × entity state {absent, unavailable, plain numeric, readable series} × {new, kept}.

- In `price_entity_is_read_before_it_is_saved`:
  - user step: each of the 4 states.
  - options page, switching from Tibber: each of the 4 states.
  - options page: a stored `entity` source with an unavailable entity, saved unchanged, is accepted.
  - options page: an entity stored under Tibber, then the source switched to `entity`, is read.
- The Tibber arms (required, invalid, cannot_connect, unchanged token not re-asked, reauth) are pinned by the existing checks in `config_flow_steps.py`, which pass unchanged.

## What round 12's fixer must still do

1. Run `python3 tests/structure.py --record`. `class_excess_loc` moves 16409 → 16385 and `module_excess_loc` moves 21492 → 21487. Commit it with that reason in the commit message. This seat may not edit any `*_budgets.json`.
2. Delete this `PREWORK.md` before the handoff. It is unclassified, so it forces `MODE: FULL`, and it is not a PR body.
3. Let `mutation-autofix` pin the 7 new killed sites (`--pin-killed` belongs to `ci-autofix.md`). They are the new helpers' guards and returns, the user step's `if not error:`, the reauth guard, and the `_entities_errors` return.
4. Run `tools/pr/prepr.sh` on the committed tree. Write the PR body, with `Closes #4463`, from the figures above re-taken at the head it hands off. Then hand off through `tools/pr/app_push.sh` and `seat/body_push.sh`.
