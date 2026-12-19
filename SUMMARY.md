STATUS: FINAL
# R12 pre-intake finder — D5, slice 1 of 3

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`. Slice rule: scopes.json D5 has a `seats` list (s1..s10); slice 1 owns indices i%3==0: **D5-s1, D5-s4, D5-s7, D5-s10**.

## Universe (enumerating commands, run at the baseline)
- D5-s1 (step M1 only): `python3 tools/audit/text_ledger.py outline --seat D5-s1 --repo . --ref 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` → 10 `document` rows × 3 reader paths = **30** cells (227 heading, 229 link rows belong to M2, held by s2). The 7 docs/img scripts in s1's cells print no outline rows.
- D5-s4: `python3 tools/audit/text_ledger.py units --dim D5 --seat D5-s4 --repo . --ref 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` → **4122** units (65 files)
- D5-s7: same with `--seat D5-s7` → **4456** units (tests/features.py)
- D5-s10: same with `--seat D5-s10` → **2550** units (42 files)
- Cells: `python3 tools/audit/check_scopes.py --repo . --ref 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 --seat D5-s<n>` (s1 17, s4 65, s7 1, s10 42 lines).
- Total universe=11158 (11128 comment units + 30 reader cells). Split into 13 contiguous work packets (A01..A13), every unit assigned once.

## Coverage per packet
| packet | seat | universe | rowed | findings | state |
|---|---|---|---|---|---|
| A01 | D5-s1 | 30 | 30 | 6 | summary present |
| A02 | D5-s4 | 910 | 910 | 3 | summary present |
| A03 | D5-s4 | 834 | 834 | 2 | summary present |
| A04 | D5-s4 | 815 | 815 | 9 | summary present |
| A05 | D5-s4 | 794 | 794 | 9 | summary present |
| A06 | D5-s4 | 769 | 769 | 10 | summary present |
| A07 | D5-s7 | 1114 | 1114 | 4 | summary present |
| A08 | D5-s7 | 1114 | 1114 | 3 | summary present |
| A09 | D5-s7 | 1114 | 1114 | 3 | summary present |
| A10 | D5-s7 | 1114 | 1114 | 3 | summary present |
| A11 | D5-s10 | 930 | 930 | 3 | summary present |
| A12 | D5-s10 | 1157 | 1157 | 7 | summary present |
| A13 | D5-s10 | 463 | 463 | 7 | summary present |

Findings total: 51. Per-packet ledgers (text_ledger format) and summaries, with non-findings and not_reached lists, are under `ledgers/`; harnesses under `harness/`, each run from the baseline tree root.
Security/privacy (DX0) items: kept local only; count reported below.

## Seat-level notes
- Depth: every unit is rowed with a verdict; most `true` rows rest on reading the unit against the code it sits on plus a mechanical resolution of every named identifier/path at the baseline, not a per-unit executed check. Each filed finding has its own executed harness and perturbation (both readings quoted in the finding). Rows marked false/stale but not filed (one finding per file) stay in the packet ledgers.
- Issue references (#NNN) in comments were not resolved: finder seats may not read GitHub.
- C4 (history ratio) was judged by reading, not measured mechanically, in most packets.
- Instrument note (A02): `text_ledger.py` unit line numbers drift from the real source line in the card JS (off by 1 from line 6783, by 8 by line 19524); ledgers keep the tool's line, findings cite the real line.
- Leads (outside the seat's cells, no harness): `coordinator.py:3560` `_tail_freeze` docstring names reason `supply_hold`, the emitted string is `supply_held` (owner seat D5-s3).
- Exposure: incidental grep output named round-3/round-11 audit files (not opened or used); docs/ read by the s1 reader-path packet.
- Process disclosures: packet A13 ran `session-start.sh --self-test` in the baseline worktree, which installs merge drivers into the shared repo git config (the claim driver was already configured at session start) and wrote role-pack files under the worktree's git dir. Packet A11 ran one read-only `git ls-remote origin` to confirm a branch name; its ledger relies on a local check instead.
- Lead (D7): `tools/policy/agreement_py.py` `SEARCH` lists `tools/seat`, which does not exist.
- Lead (D3/s9, tests/README.md): `tests/README.md:4-5` lists test dependencies without `threadpoolctl`; `tests/features.py:7269` imports it unguarded (module-level call at :7322), so the suite stops with ModuleNotFoundError where only the listed dependencies are installed.
- Executed (A01): the documented developer command `PYTHONPATH=tests/hastub python tests/features.py` at the baseline: rc=0, "ALL 6488 FEATURE CHECKS PASSED", 36m55s wall at load1 5-34 on 4 cores (provisional).
- For D6 (claims met, not judged here): README:584 "84 entities"; heat-curve.md:107 "eleven settings" (page has 14 fields); heat-curve.md:134-137 "topics configured at setup" vs :108-110; README:362-366 Marketplace replaces HACS in 2026.11; "29 options pages" (configuration.md:9, :343, setup.md:322); README:186-187 "requires-python >=3.13.2"; tests/features.py:3448 four-domain stove/flue claim (held).

## Final assembly
- 63 packet findings merged to **51** findings, one per file (D5.md step 4 / D6.md step 3): same-file findings (card JS; sysid, services, pump_arbiter, store; tests/features.py from four packets) are combined, each keeping its component harnesses, readings and `source_id`s.
- Harness convention: `$H` is a checkout of this ref; run every harness command from the root of a baseline tree (`git worktree add --detach <dir> 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`). All 69 component harness commands were re-run at the baseline at assembly: 69/69 printed RESULT lines, 0 timeouts. Perturbation readings are the packets' own (both readings quoted in each finding).
- Severity: all 51 low, class hygiene (comment and doc text; no behaviour defect).
- Ledger closure: every packet's ledger passed `text_ledger.py check --dim D5` over its rows (unrowed 0 within its packet, orphan 0, malformed 0; `--plant` refused the planted unit). Rows: s4 4122/4122, s7 4456/4456, s10 2550/2550, s1 30/30 reader cells. not_reached: 0.
- Verdict totals over comment units (packet summaries): false and stale rows not filed as separate findings are folded into each file's finding or listed in the packet ledgers.
- DX0 (security/privacy) items: **1**, kept in a local owner-only file, never pushed.

