Fix review: merge 8f922529e1557cceec99caef8fa1745f39ccca1a
pending-ci: gate

Group R12-MOVE-M4-OPTIONS-SCHEMA, round 2, delta review of `git diff 99d720b1808f03bb801301f85f063b1918d61bc1 8f922529e1557cceec99caef8fa1745f39ccca1a`: `settings_index._raw`, one sentence in `docs/configuration.md`, two checks, the claim text and three ledger rows. The earlier verdict is 8e2e4282. The body read is cfed7a9159, and it names this head.

"Before" below is d04e95af with f756df06 (the zone editor) merged, as in round 1. That merge conflicts only in `docs/architecture.md` and `tests/features_surface.py`, which the harness does not read.

## The block of round 1: resolved

House with a 200 L tank, through `async_step_all_settings` (`harness/settings_text.py`):

| hot water times | at 99d720b1 | at 8f922529 | what the plan uses |
|---|---|---|---|
| never saved | empty | `06:00-08:30, 17:00-22:00` | 6.0-8.5 and 17.0-22.0 |
| saved `05:00-07:00` | `05:00-07:00` | `05:00-07:00` | 5.0-7.0 |
| emptied (`""`) | empty | empty | none |

All three behaviours asked for hold: a default for a key never saved, nothing for a saved `""`, and a probe's guess for an empty slot stays out. Each has a check.

## Every setup, before and after

`harness/index_values.py`: the 322 setups of round 1 (each level alone, then every pair of levels, over 15 axes), each once as it is and once with all 17 emptiable texts stored as `""`. 163,281 listed values at each of the three trees.

| compared | rows that differ |
|---|---|
| before to head, texts as they are | the four thermal rows of finding 1 |
| before to head, texts emptied | the same four |
| 99d720b1 to head, texts as they are | the hot water times (178 setups, restored) and the same four |
| before to 99d720b1 | the hot water times only (178 setups): round 1's finding reproduced |

No listed line is lost or added.

## Findings

1. Note: behaviour beside the repair: compressor modulation, COP learning, "COP map includes defrost" (322 setups each) and the two-zone mode (101 setups) printed empty before this group and now print `auto`, `true`, `true` and `auto`. These equal the `DEFAULT_*` constants the code falls back to for an unset key, so the list now tells the truth, as the docs promise. The body declares it. It is note 2 of round 1.
   Carry: dismissed: declared and correct

2. Note: body-figure: the body lists `tests/doc_claims.py` among the scripts that exit 0. Here it exits 1 at 99d720b1 and at this head alike, on one check: the comment ratchet, two sentences over 40 words in `zone_groups.py`. Neither this delta nor the zone editor wrote them; the one I looked up is already at d04e95af and not at f756df06, so it comes from batch D's stack. Round 1 recorded this script as passing at b264afde; I did not look into why it differs.
   Carry: R12-BATCH-D

3. Note: claim-text (round 1, note 3): resolved. The claim now says 16 text fields suggest their value where they defaulted to it.
   Carry: dismissed: resolved at this head

4. Note: visual-check (round 1, note 4): the options pages were still not rendered in Home Assistant's own frontend. This delta changes no form.
   Carry: dismissed: frontend not available here

## Setup matrix and the no-setup-worse rule

The delta touches only what a read-only page, the find page and the assistant's list print. `_raw` is called from `settings_index.index` alone, and nothing there is stored or planned with. The plant's input is therefore unchanged in every row, and I did not run the independent plant: the rule is argued from identical input, not measured. The matrix is the 15 axes above, and the null control is the comparison above: outside the four declared rows, every listed value equals "before".

## Other steps

- Mutants, my own, each in its own tree, `tests/config_flow_steps.py`: 4 of 4 killed. Entity-slot guard off: the probe's guess check. Default branch off: three checks. Suggestion not returned: the new fallback check. The hot water row's fallback set to empty: the new fallback check.
- Ledger: the old lines of all four `_raw` rows are each in the file once.
- Pass at this head: `config_flow_steps.py`, `assistant.py`, `features_surface.py`, `structure.py`, `golden.py --only config_flow`.
- Drift: `env_drift.py --all` against d04e95af: no unclaimed drift, no stale fixture, 57 scenarios.
- `entities.py`: 1 of 3342 checks fails at 99d720b1 and at this head, the same one: the unpinned total, which the body names under `## Red checks`.
- `VERSION`, manifest and release notes untouched by the delta. The delta has no box path in it.
- The red history between main and this head was not read here (UNCHECKED). The gate and the mutation table are left to CI.
- Harness: mine, in `harness/`, not the finder's. `index_values.py <tree> <out> 0 1 emptiable.json` reuses round 1's setup generator; `emptiable.json` lists the texts whose row stores `""` when emptied.
