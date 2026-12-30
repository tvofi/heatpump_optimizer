# R12-OWNER-BUG-CAUSE: Round 12 per-bug cause census (`loop_ledger.py`)

Root-cause census recording `caused_by` for all 370 Round 12 owed bugs in
`dev/programme/rosters/wave-r12-groups.json` (`origin/handoff/audit-r12-roster`)
per owner order `R12-OWNER-BUG-CAUSE` (decision 0018, card L1).

## 1. Method

- Every owed bug from `REGISTER-r12.json` (`370` verified/weakened bugs across
  `17` audit dimensions) was mapped to its owning Round 12 roster group (`69`
  groups: `319` via `group.findings`, `51` via explicit finding-ID references
  in `group.brief` / `group.carries`).
- Introducing causes were derived mechanically using `loop_ledger.py`
  `_history` + `git blame -w --porcelain` against `origin/main` (`0a62438dcd`):
  - `244` bugs via `merge-diff-blame` on the owning group landing merge diff
    (`M^1..M`) restricted to the group owned files (generated files excluded).
  - `117` bugs via `baseline-file-log` on the owning group target files at the
    Round 12 audit baseline (`20d2f3a9e5`).
  - `9` bugs attributed to `original` (code predating the first PR on `main`).

## 2. Summary

- Total owed Round 12 bugs recorded: **370** across **69** groups
- PR-attributed (`#<n>`): **361** | Pre-PR `original`: **9**
- `R12-OWNER-PROCESS-FLOW-OVERHAUL` group `caused_by`: `#4359`
  (`dev/audit/rca/r11-process-flow-shipped-defect.md`).

### Top introducing PRs in Round 12 census

| Cause | Bugs |
|---|---:|
| `#4349` | 32 |
| `#51` | 26 |
| `#1834` | 22 |
| `#4354` | 19 |
| `#1559` | 16 |
| `#4192` | 15 |
| `#2647` | 15 |
| `#2006` | 15 |
| `#4883` | 14 |
| `#1273` | 12 |
| `#4154` | 10 |
| `#4325` | 10 |
| `original` | 9 |

## 3. Process state & cost test

- **Process state**: **(a)** — `loop_ledger.py --backfill` only auto-proposed
  single-finding merged groups (`len(rows) == 1`), leaving multi-finding groups
  unpopulated until round-end closeout.
- **Cost test**: mechanical `git blame` derivation ran in 86 s once per round
  (standing cost `0 s` per PR); no additional per-PR refusal is added.
- **Verification**: `python3 -I tools/audit/seat/loop_ledger.py --roster-ref
  origin/handoff/audit-r12-roster --require-recorded --round 12` exits `0`.
