Fix review: merge 40656e6acd23b24a27e4bed7667192ad3ef4ec81

# review-finder-scope

Head 40656e6acd23b24a27e4bed7667192ad3ef4ec81 on `handoff-wip/r12-finder-full-scope`, base 78159ae753efc3c98bc35ff8166afaafa8f48f9b (an ancestor). Two commits, seven files, 16 lines added and 29 removed, no file under `custom_components/`. First review round. The brief gave no `bus-nonce`. The mutation proof, finder's harness, claim files and D12 matrix do not apply: no production line, golden or version moves.

## 1. The changed texts against the ruling

| text | reads as the ruling? |
|---|---|
| `.claude/workflows/audit-find.js:417` "ground an earlier round covered included"; "FIRST WORK, then the whole of your cells" | yes, and it is the clearest of the seven |
| `D3.md` steps 1 and 3 | yes: killed and triaged sites are in, the cap of six is gone. The dispatcher was not resized to it (note 2) and still time-cuts it (note 3) |
| `D7.md` step 5 | yes: every module, no `<prev>` any more |
| `D14.md` step 2 | yes: every status. Its stop rule still counts `open` classes only (note 6) |
| `D0.md` trap 2 | in part: the tightened stop is raced again, the winner-only polish beside it still only reads "refused" (note 7) |
| `scopes.json` D0, D4, D8 | yes: widened only, nothing removed |
| `COMMON.md:82` "Ground an earlier round covered counts too" | ambiguous: it can be read as the opposite (note 1) |

None says more than the ruling.

## 2. Commands named in the texts, run at the head

| command | printed |
|---|---|
| `enumerate.py d3-sites` (D3) | rc 0, 13491 sites: 12900 killed, 507 triaged, 71 `debt:D3-*`, 13 unrecorded; so killed and triaged ones are printed, as the text says |
| the `jq` line of D14 step 2 | 88 keys: 53 barriered, 28 open, 6 detector, 1 prototype-only. `enumerate.py d14-classes` prints 88 too. The 8 keys left out all start with `_` and are no class |
| the old `jq` line, for comparison | 28 |
| `git ls-files 'custom_components/*.py'` (D7) | 159, equal to `find` |
| `check_scopes.py --seat D0-s1` (finder prompt) | the seat's cells, one line per file |

## 3. The scopes

`check_scopes.py` at the head: rc 0, every dimension ok, `tracked=25790 in_universe=2231 excluded=23559 unclassified=0`. Against the base: D0 14 to 159 files, D4 26 to 28, D8 6 to 7; the D6-s7 unit count moves 3925 to 3926; no other line differs beyond the ref.

- D0, D1, D2, D7, D9, D12, D16, D17: no `.py` module of the package is missing.
- D4: every module that shows a form, menu, abort or entry is in. Missing: the modules that raise a repair issue or register the card (note 8).
- D8: all six platforms of `__init__.py`'s `PLATFORM_LIST` and every entity class are in. Missing: files its step 3 names (note 8).

## 4. Checks, head and base

| check | head rc | base rc |
|---|---|---|
| `rules_sync.mjs --check` | 0 | 0 |
| `policy_lint.mjs` (0 errors, 58 files) | 0 | 0 |
| `policy_lint.mjs --budgets` (every cap held) | 0 | 0 |
| `fragments_sync.mjs` | 0 | 0 |
| `brief_lint.mjs` | 0 | 0 |
| `check-wave-script.mjs` (339 passed, 0 failed) | 0 | 0 |
| `machinery_ratchet.py --self-test` (72 checks, 0 failed) | 0 | 0 |
| `check_scopes.py --self-test` | 0 | 0 |
| `enumerate.py --self-test` | 0 | 0 |
| `tests/structure.py` | 0 | 0 |
| `tests/entities.py` | 0 | 0 |

All green at the head; nothing is red at the base either. `entities.py` prints `ALL 3498 ENTITY CHECKS PASSED` at both ends; the `FAIL` lines inside its log are its own planted controls. A first run of it, beside the other checks, hit my 1500 s limit at both ends and was void; this is the full rerun. `policy_lint.mjs --pr-body` was not run (no pull request), so the red history was not read here. This job ran past its 40 minutes for that rerun.

## Notes: remaining text or code that lets a finder skip ground

Nothing below was repaired. All line numbers are at the head. No roster group owns finder scope for round 13; the carries name the nearest open one, `R12-OWNER-FINDER-PAIRS` (round 13's finder setup). The orchestrator may place them elsewhere.

**Note: wording: 1. `dev/governance/roles/COMMON.md:82` can be read backwards.** "Ground an earlier round covered counts too" stands in the section on how coverage is counted, and decision 0018's round-12 amendment does credit earlier coverage as examined. A finder may take it as "already covered counts as covered". Put there: "Examine again what an earlier round covered: its coverage is not yours (tvofi, 2026-12-31)." Line 101, "a later round is called dry on them", should add ", never excused from them". `COMMON.md` has 53 tokens of room under its cap. This is the one I would fix before the tag; the finder prompt states it correctly, so it is a note.
Carry: R12-OWNER-FINDER-PAIRS

**Note: capacity: 2. D3's universe grew about 160 times and its boxes did not.** `audit-find.js:133-137` sizes D3's boxes as "the mutants to drive over 309" and gives it three (B14 to B16). The old universe (unpinned sites and survivors) is 84 lines of `d3-sites`; the new one is 13491. At 309 a box that is 44 box-runs, before the second finder of each pair. By seat, on step M3's cells: s1 3428, s2 1384, s3 5707, s4 2972. As it stands most of D3 must come back `not_reached`. This is the ruling's cost and an owner's choice: more boxes, a faster pre-screen, or a stated share per round. Words for line 137, if boxes: "so the boxes are the lines `d3-sites` prints in the D3 seats' cells over 309".
Carry: R12-OWNER-FINDER-PAIRS

**Note: skip: 3. `.claude/workflows/audit-find.js:604` and `:618` still cut D3's survivors by time.** The confirmer gates survivors "most consequential first (name in QUIET.md, as not reached, each the window does not get to)", while D3 step 3 now says every survivor. Intake then registers a D3 finding only if its mutant survived the full gate, so an ungated survivor is neither registered nor carried. Put there: "gate every one that survived the pre-screen, most consequential first; the window ends when none is left", and at 618: "a survivor the window did not gate goes to `unfinished` of D3.M3, never rejected".
Carry: R12-OWNER-FINDER-PAIRS

**Note: skip: 4. `.claude/workflows/audit-find.js:216-235` (`denominatorGaps`) accepts any amount of unexamined ground.** A row with `examined` 0 of N passes when `not_reached` is not empty. The only bound is `overdue`, and it cannot fire: `rotation.json` declares no `rotate` entry, so the bound is infinite (`:201`). `COMMON.md:96` allows the same: "what time cut is `not_reached`". Words for `COMMON.md:96`: "what time cut is `not_reached`, and the seat is relaunched on it in this round". In the code: refuse a row with `examined` below `universe` unless the round names that seat's relaunch.
Carry: R12-OWNER-FINDER-PAIRS

**Note: skip: 5. `.claude/workflows/audit-find.js:51` and `:513` (`args.defer`)** let intake pass without named seats; their steps enter the ledger with universe 0 and nothing not reached, so the next round is not handed them. Put there: a deferred seat's steps are recorded as `not_reached: ["the whole step"]`, and the round does not close while one is open.
Carry: R12-OWNER-FINDER-PAIRS

**Note: skip: 6. Three brief lines still narrow a step.**
- `D14.md:31-33`, stop rule: "no `open` class gaining an instance". A barriered class that regresses would not stop it. Put "no class, whatever its status, gaining an instance".
- `D1.md:60-61`: "(#1090 pins ECL110's NaN drop; drive the rest)". Put "(ECL110's NaN drop too, though #1090 pins it)".
- `D9.md:25-26`: gradient cost is reported for two named solves and the DHW loops. Put "for every solve `enumerate.py d9-solves` prints, the default two-zone DHW and the single-zone solve among them".
- Borderline, `D5.md:18-20`: the second reader configures "a specific feature (two-tank storage, ECL110, capacity tariff)". Put "each feature `docs/configuration.md` describes".
Carry: R12-OWNER-FINDER-PAIRS

**Note: wording: 7. `D0.md:65-67`.** Only "a challenger that tightens the stop" is still raced. Put "A challenger that tightens the stop or polishes only the winner is still raced". D0 has 10 tokens of room under its cap.
Carry: R12-OWNER-FINDER-PAIRS

**Note: scope: 8. Product files a brief names, or its subject needs, in no scope of that dimension.**
- D8: `strings.json` and `translations/*.json` (`D8.md:41-44`, step 3 compares them; `d8-cells` is built from them).
- D12: `www/heatpump-optimizer-card.js` and `blueprints/**` (`D12.md:27`, "plus the card and blueprints").
- D10: `hacs.json` (`D10.md:25`), a root file outside its universe.
- D4: `issues.py`, `coordinator.py`, `legionella.py`, `pump_arbiter.py` (they raise repair issues a user reads) and `frontend.py` (it registers the card). The texts themselves are in `strings.json`, which D4 has, so these are the weaker case.
Words: add each to that dimension's `universe`.
Carry: R12-OWNER-FINDER-PAIRS

**Note: skip: 9. Decision 0018 keeps a way to trim a round.** The `coverage` amendment (from line 237) credits unchanged cells "under a trimmed round scope", and `tools/audit/seat/round_metrics.py:76-83` implements it wherever a round holds `sweep_coverage.json`. Lines 365-369 tell the reader to "have rotation carry what was not reached". The credit itself names round 12 only. Put at the head of the amendment: "Round 12 only: no later round is trimmed (tvofi, 2026-12-31)".
Carry: R12-OWNER-FINDER-PAIRS

**Note: record: 10. The ruling is not in `dev/programme/RULINGS.md`** at this head; it is quoted in full only in the commit message. Put it under "Round scope and the objective", beside the 2026-11-13 one.
Carry: R12-OWNER-FINDER-PAIRS

**Note: skip: 11. `.claude/workflows/audit-verify.js:211`**, "Do not include corroborations of open issues": what a finder finds again on old ground leaves the count without a trace. Finders do not skip ground by it, so it is borderline. Put "list each corroboration of an open issue apart, with its number".
Carry: R12-OWNER-FINDER-PAIRS

**Looked at and not findings.** Decision 0012's cadence (D11 and D13 every third round, D5 and D6 alternating): the record is headed "Revoked 2026-10-21", and `audit-find.js:106-110` says every dimension runs every round.
Carry: dismissed: revoked record
D15 reports nothing without a real bundle: there is no ground to examine.
Carry: dismissed: empty universe
