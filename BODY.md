Records the root cause of class I1 (#3755) in round 11 at dev/audit/rca/R11-RCA-CLASS-I1.md, cites it from dev/audit/config/bugclasses.json (I1 `rca` and the `_rca` index), and adds the record's evidence scripts and outputs under dev/audit/rca/r11-rca-class-i1/. This is a record only: no production, test, workflow or instrument code changes.

- **The wave's survivors were unpinned stock.** Of the D3 wave's 401 placed survivors, 398 were unpinned at the wave baseline 92d38ecb64 and none carried a `killed_by` row, so none was a miscounted kill. At fa284cd457, 301 are still unpinned and 84 have since been pinned by the R11-D3-PINS groups.
- **The nightly drain had already measured many of them.** Between 2026-11-17 and 2026-11-27 the `mutation-ledger` lane drove 911 sites. It pinned 325 kills and listed 569 `-- lives` drives (62.5%) for a human verdict; 111 of those drives repeat a survivor an earlier night had already listed. The list goes only to a step summary that no seat reads. It had printed 163 of the wave's 401 as `-- lives`, 147 of them before the judge ran.
- **Process state (c).** The burn-in that R9-I1 found missing now exists and is obeyed, but its unit pins kills and has no receiver for survivors.
- **Cost test.** The countermeasure costs about 0 standing seconds and returns about 132 runner-minutes a night, against at least 77 redundant box-hours of finder gate per round at P = 1.
- **Countermeasure, proposal P-R11-RCA-CLASS-I1.** It has three parts:
  - `survivor_seen` rows, which are not a disposition;
  - a drain skip with an expiry, which answers the one measured flip;
  - the D3.md step 1 receiver, which is policy and needs the owner.

  It goes to round-end triage under the instrument freeze.
- **Refused: a full-scope mutation gate on pull requests.** It would cost about 304 runner-hours per pull request.

Carry 0 (the class I1 root-cause analysis owed beside the R11-D3-PINS groups, with its path recorded on #3755) is answered by this record. The path is posted on #3755 as a Root cause comment.

## Head

90fdf6f63e6f0ae76ebfb2ca0e97d9bc05b936c7

## Mutation proof

n/a: a record, no production, test or instrument code changes. The record's demonstration is its section 5 table (`drain_replay.py`: REPEAT 111 on the defect, 0 skips under the cleared-record null).

## Null control

n/a: a record only; the tree's behaviour is unchanged. `python3 tools/audit/fold_ledger.py check` reads 0 violations with the new `_rca` entry.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none
