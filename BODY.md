R11-RECUT-drawmap-band, part 2: `dev/audit/harnesses/r10_cop_gate_band.py` now prints #3106's decision rule as a verdict. The bound is `draw_range.AGREE_TOLERANCE`, imported, times the fitted line's draw at the configured ceiling (`thermal_model.configured_flow_heat_c`). The output is `verdict=non-linear` when `max_resid_kw` exceeds the bound and `verdict=linear` otherwise. Fewer than three distinct in-band set-points still print `fit=none` and no verdict. The band measurement closes on the owner's ruling of 2026-12-04: it closes without the diagnostics download.

Refs #3106 (the roster group lists no issue, so the pr-contract intended list derives none and this body closes none)

## Head

cc7182aafa7b7beabe8538b0b6bf5a988b057bc3, measured against merge base 795b2fe72aab5dcbe4d2fad215f7970b988d2c30 (origin/main at 2026-12-04T07:01:27Z).

## Mutation proof

`mutant_run.py --list --diff 795b2fe72a...HEAD` draws nothing, because the diff lies wholly under `dev/`. So every mutant below was applied by hand. The killing check is `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r10_cop_gate_band.py --self-test`, and the file was restored after each mutant.

- M1: `resid > bound` → `resid < bound`. rc=1, KILLED, 3 FAIL lines.
- M2: `bound = AGREE_TOLERANCE * (...)` → `bound = (...)`. rc=1, KILLED, 3 FAIL lines.
- M3: the draw taken at the mean instead of the ceiling (`AGREE_TOLERANCE * my`). rc=1, KILLED, 2 FAIL lines.
- M4: the verdict made the constant `"linear"`. rc=1, KILLED, 1 FAIL line.
- Fix revert: test-first commit daaeb7e1c3 (expectations only, at the old code) gives rc=1 with `FAIL: synthetic-linear` and `FAIL: synthetic-download`.

## Null control

- Instrument null: M5 replaces `got = line(...)` with `got = want`, so the self-test compares nothing. It gives rc=0 and SURVIVED, which shows the check above can print a survivor.
- Data nulls, inside the self-test:
  - `synthetic-flat` holds four steps at one set-point, which is the flat-price null. It prints `steps=4 distinct_c=1 fit=none` and no verdict.
  - `synthetic-wrapper` prints `steps=0 REFUSED=no-replay-half`.
  - `synthetic-bowed` is the positive control for the non-linear arm. It has four in-band steps drawing 2.0, 0.5, 0.5 and 2.0 kW at 30, 35, 40 and 45 °C: more at both ends than in the middle, the shape the 2026-11-14 measurement reported. It prints `verdict=non-linear`.

## Figures

All runs use `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r10_cop_gate_band.py --synthetic`. The base harness sha1 is aee09f9832767b7830bbb2b39b7ce05f33a4f9a1 and the head harness sha1 is f0b018988c177edb51e020fee38e42fc84bba247.

Base 795b2fe72a, exit 0:
- `tests/replay/owner-2026-10-30-away.json steps=1 distinct_c=1 fit=none`
- `tests/replay/synthetic-dhw-only.json steps=0 distinct_c=0 fit=none`
- `synthetic-linear steps=4 distinct_c=4 gain_kw_per_k=0.1 max_resid_kw=0.0` (no bound, no verdict)
- `synthetic-wrapper steps=0 REFUSED=no-replay-half`

Head cc7182aafa, exit 0:
- The same two committed replay fixtures print `fit=none`. Neither holds three distinct in-band heat set-points, so no tree fixture can take the verdict.
- `synthetic-linear` and `synthetic-download` print `steps=4 distinct_c=4 gain_kw_per_k=0.1 max_resid_kw=0.0 bound_kw=0.45 verdict=linear`. The bound is 0.15 × 0.1 × (55 − 25) = 0.45, with the default ceiling at 55 °C.
- `synthetic-bowed steps=4 distinct_c=4 gain_kw_per_k=0.0 max_resid_kw=0.75 bound_kw=0.1875 verdict=non-linear`
- `synthetic-flat steps=4 distinct_c=1 fit=none`
- `--self-test` prints five `ok` lines and exits 0.

Input range: the zero-evidence end is the flat null and the dhw-only fixture, at `fit=none`. The clamp end is a line whose draw at the ceiling is ≤ 0. There the bound is ≤ 0, so any residual reads `verdict=non-linear`, because the rule is `resid > bound`.

Scoped gate: `python3 tests/closure.py select --diff 795b2fe72a` prints `MODE: SCOPED -- 0 script(s) run, 38 scoped out`. The `run_always` scripts all exit 0:
- `env_drift.py --claims-only`
- `closure.py selftest`: 118 pins
- `layout.py`
- `harness_headers.py`: 112 checks

`python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`.

## Residual

- Residual: no recording holds in-band set-point evidence. That means distinct written flow set-points strictly between gate + `GATE_TOLERANCE_K` and ceiling − `CEILING_TOLERANCE_K`, each held in heat mode with a power reading. The search covered the tree (the two `tests/replay/` fixtures above, `fit=none`), every origin ref matching the topic, and #3106 up to its last comment of 2026-11-14, which holds derived numbers only. The measurement is closed without that evidence on the 2026-12-04 ruling. It reopens when a debug-week download from a set-point install with at least three such set-points exists: the harness run with that download's path prints the verdict as a single line. Carry: dismissed: closed by the owner's ruling of 2026-12-04 pending owner data no stage can produce; the reopening command is in the harness docstring

## Red checks

none

## Forward-carry

none

## Friction

none
