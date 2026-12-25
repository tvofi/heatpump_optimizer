# RCA: recurring friction `seat-identity` and `fixer-identity` (#4606)

Date: 2026-12-21. Keys covered: `seat-identity`, `fixer-identity` (one contradiction).

## Cause

Two sets of repository helpers and dispatch instructions agree on the noreply
email `70032254+tvofi@users.noreply.github.com` and disagree on `user.name`:

- `hpo-fixer`: `tools/audit/seat/cloud_dispatch.py` (`SEAT_NAME`),
  `tools/audit/seat/cloud-setup.sh` (`SEAT_NAME`), and
  `tools/audit/seat/agy_cloud_dispatch.py` (`SEAT_GIT_ARGS`).
- `tvofi`: `tools/audit/seat/ref_privacy.py` (remediation text),
  `tools/audit/seat/hpo_exec.sh`, `tools/audit/seat/remerge_main.sh`,
  `tools/audit/seat/update_pr.sh`, `tools/audit/seat/delivery_row.sh`, and
  `dev/programme/triage/s6-batch59.md`.

In the Round 11 friction records (`dev/audit/rca/r11-friction-families/agg.txt`
and `fixer-friction-A.txt`, `fixer-friction-B.txt`), `seat-identity` appeared in
7 PRs and `fixer-identity` in 4 PRs (PRs #4199, #4237, #4245, #4338 explicitly
cite the standing-terms `tvofi` vs fire-prompt `hpo-fixer` contradiction).

## Process state: (c)

Process state: (c) followed and did not produce the intended result. Both
instructions existed and were followed; seats picked whichever line was closer
to their dispatch or wrapper and logged a friction line each time because the
two sources named different `user.name` values.

## Class search

`rg 'user\.name|SEAT_NAME|GIT_AUTHOR_NAME' tools/audit/seat/` shows the split
above between cloud-dispatch helpers (`hpo-fixer`) and local/privacy helpers
(`tvofi`). `ref_privacy.py` accepts both names when paired with
`70032254+tvofi@users.noreply.github.com`.

## Cost test

- Standing cost of a single canonical `user.name` across dispatch templates and
  helper scripts: 0 s per PR run (constant change only), plus one owner ruling.
- Defect cost per occurrence: one friction line and reviewer read (~1 min/PR)
  across 11 logged entries in `r11-friction-families/agg.txt` (7 `seat-identity`
  + 4 `fixer-identity`), recurring whenever a new seat reads both sources.
- Frequency: 4 PRs (#4154, #4203, #4261, #4264) for `seat-identity` and 3 PRs
  (#4237, #4245, #4338) for `fixer-identity` in the D11 intake window.

## Countermeasure (pending owner ruling)

No code change is landed here: reconciling `user.name` across
`cloud_dispatch.py`, `cloud-setup.sh`, `hpo_exec.sh`, and `ref_privacy.py`
alters seat-contract behavior, so it stays `pending owner confirmation` per
`CLAUDE.md` until tvofi selects one canonical `user.name` (`hpo-fixer` or
`tvofi`). This record documents the contradiction and its seams so neither key
lacks an RCA record.
