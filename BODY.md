# R11-DHW-SHORT-RELEASE-WRITER: measured first, no code

## Head

No code head. Measured at origin/main 0f18cf249141b5fe7554bac6497b3bccc3cb2892, 2026-12-05T09:58Z.

## Result

The brief's measure-first arm: no diagnostics bundle from the reporting install carries a duty-ledger row for any short hot-water release, so no write reason names a writer and there is nothing to fix against. The carry is dismissed with that reading, as the brief directs.

Carry 0 (items 48ddd6f6): Carry: dismissed: no diagnostics bundle from the reporting install carries a ledger row for a short release; the persisted ledger shipped in v10.2.0 at 2026-12-05T00:30Z and the reporter has posted nothing since

## Figures

- Reporter comments on #3805 since the v10.2.0 announcement (2026-12-05T00:30:43Z): 0, with attachment links 0. Command: `gh api "repos/tvofi/heatpump_optimizer/issues/3805/comments?per_page=100&since=2026-12-05T00:30:43Z" --jq '[.[]|select(.user.login=="Bankaifan")]|length'`, and the same filtered on `.body|test("user-attachments|/files/|\\.json")`. Null control: the same command with `since=2026-11-20T00:00:00Z` returns 2 (the 20.11. and 30.11. reports), so the filter reads the reporter's comments; the attachment regex returns `true` on a synthetic `https://github.com/user-attachments/files/123/config_entry-heatpump.json`.
- Comments on #3805 with any attachment link, all authors: 0 (`--jq '[.[]|select(.body|test("user-attachments|/files/"))]|length'`).
- Reporter's own statement on 2026-11-30: the 28.11.-30.11. rows were lost to the in-memory ledger (no bundle exists for the four releases the carry names: 28.11. 15:00, 29.11. 02:15 and 14:15, 30.11. 03:31).
- Tracked files outside `custom_components/` holding a `"pump_duty":` key: 5 (`git grep -l -E '"pump_duty"[[:space:]]*:' -- ':!custom_components'`): `dev/audit/rounds/round11/D1/s2/scratch/fuzz_d.json`, `dev/audit/rounds/round11/D12/s2/cells.py`, `dev/audit/rounds/round9/D1/s3/store_fuzz.py`, `tests/features.py`, `tests/finite_boundary.py` -- each a fuzz harness or test, none an install bundle.
- Writer vocabulary the reading would have used: `duty_ledger.WRITE_REASONS` at the head (`plan`, `boost`, `action`, `early_cutoff`, `supply_hold`, `frost_hold`, `step`, `lead`, `release`).

## Forward-carry

None. The owner's 2026-12-05 comment on #3805 already asks the reporter for a v10.2.0 bundle for R11-OUTSIDE-DHW-SHORT-CHARGE's design, whose note d2 is where this carry came from; a bundle that arrives is that design's input.
