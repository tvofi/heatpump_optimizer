# Token & Capacity Usage Plan (02 Jan 15:45Z → 06 Jan 00:00Z)

Status: **Recommended Option C** (front-loaded critical path + tapered tail). Basis tags: **`[M]`** measured / given fact, **`[E]`** derived from `[M]` by arithmetic, **`[G]`** guess / uncalibrated assumption.

## Baseline & Hard Limits (`02 Jan 15:45Z`)

- **Antigravity**: `86%` weekly left (`14%` used), reset `Sun 03 Jan 20:45Z` (`29.00 h`) `[M]`; level burn = `2.97%/h` `[E]`. This seat cannot read live `%` directly: Claude relays owner screen readings at `20:00Z` and `00:00Z` (`seats running`, `results/h` tracked instead). Calibration assumption: `1 Pro seat-h ≈ 0.59%`, `1 cheap seat-h ≈ 0.29%` (2:1 Pro:cheap weight) `[G]`.
- **Claude Account A**: `44%` used at `15:24Z`, reset `09 Jan 02:00Z`; targets `57%` `Sat 20Z` (`+13 pts / 4.60 h = 2.83 pts/h`), `84%` `Mon 00Z` (`+27 pts / 28.00 h = 0.96 pts/h`), `97%` `Wed 00Z` (`+13 pts / 48.00 h = 0.27 pts/h`), then Account B `100%` `[M/E]`. Opus seat-h ≈ `0.16 pts`, lead ≈ `0.25–0.40 pts/h`, today's total `2.6–2.9 pts/h` `[M]`.
- **Non-token limits**: GitHub PR `~75 min`, `2–3` concurrent = `1.60–2.40 PR/h` (`46.4–69.6 PR / 29 h` ceiling) `[M/E]`; max `20` open; batch cap `≤45` product files and `≤3,500` changed product lines `[M]`. Pump/valve control decisions require a Claude Opus verdict before merge; only the lead opens, approves, merges, and releases `[M]`.
- **Machines**: `cloud` (4c; no `features.py`/`features_plan.py` mutants); `hpo-burst` (16c, 62 GB, last new job `Mon 09Z`, deleted `12:14Z`, max `4–6` heavy); `hpo-burst2` (16c, 31 GB, no long job >`16:30Z`, fetch results by `18:00Z`, stop `19:05Z`, max `4`); `hpo-burst3` (12c, 23 GB, same hours, max `2`); `hpo-workers` (CT121, 8c shared, `/dev/shm` only, free after `19Z`, max `2`).
- **Milestones**: `v12.1.0` `Sat 19Z`; `v12.2 beta 1` `Mon 4` (calc core); `beta 2` `Tue 5` (house card, honest saving, notices); `v12.2` `Wed 6`; `v12.3 beta` `Thu 7`; `v12.3` `Fri 8`; `v13.0` betas `12`/`14`, release `Sun 17 Jan` `[M]`.
- **Snapshot**: `93` open rows in `open-groups-0102.md` (`22` approved/merge-ready, `26` at Antigravity, `9` in review, `3` design review owed, `5` building/repairing, `15` waiting plan approval, `13` round-end/other) `[M]`; D3 backlog `925` open (`61` survived owing `1,452` script checks + `864` not run; `6,078` already settled) `[M]`.
- **Excluded / frozen**: new instruments frozen (local overlay + proposal only); no out-of-plan groups; off-limits: private/owner-only, real homes' diagnostics, `D15`, `R13-SENSOR-PLACEMENT`, `R13-PRICE-SOURCES`, `R13-FAMILY-VIEW`, `R13-FINDER-RECORDS`, `R13-HELD-OUT`, policy-text approval. Anything marked "waits for the lead" stays parked.

---

## 1. Hour-by-Hour Schedule — Option C (`Sat 02 Jan 15:45Z` → `Sun 03 Jan 20:45Z`, `29.00 h`)

Models: **Pro** = pump/valve control, design, adversarial reviews; **Cheap** = joins, pins, text/doc prep, D3 runner lots. Checkpoints show `[G]` cumulative `%` (vs linear `2.97%/h` in parentheses). Total: **`99.75` Pro + `93.25` cheap = `146.38` weighted seat-h** `[E]`; zero waits, repeats, or doubled seats.

| UTC | h | Primary jobs (no repeats) | Pro/Chp | Machine | Expected output / h | Cum % `[G]` |
|---|---:|---|:---:|---|---|---:|
| `15:45–16:00` | 0.25 | Start G42, G38, G41, G32, G46; queue b2/b3 drain | 5/3 | b, b2, b3, cloud | Jobs running, b2/b3 inventory | 15.0% |
| `16:00–17:00` | 1.00 | G42 p1, G38, G41, G32, G45-F/G; G16, G18, G21, G22 on `joined2` | 5/4 | b, b2/b3→drain, cloud | b2/b3 clear of long jobs; 2–3 joins | 19.1% |
| `17:00–18:00` | 1.00 | G42 p2 join, G38 delta, G41, G43, G45-F/G; G23–G25, G27, G31 | 5/4 | b, b2/b3 fetch, cloud | b2/b3 fetched off; 3–4 joins | 23.2% |
| `18:00–19:00` | 1.00 | G32 finish, G43, G45-A/B/C/D/E; G26, G29, G30; final b2/b3 pull | 5/4 | b, cloud | Critical repairs frozen; G45 A–E pushed | 27.3% |
| **`19:00–20:00`** | 1.00 | Watch `v12.1.0`; G35, G36, G37, G44; Batch-1 build on `joined2` | 5/3 | b, w, cloud | Batch-1 green; G44 pins running | **31.1%** (`26.6%`) |
| `20:00–21:00` | 1.00 | **Screen read #1**; `NZONE-ACTUATION` base+p1; G35/G36; Batch-1/2 verify | 4/4 | b, w, cloud | Base merged; Batch-1/2 `BODY.md` | 34.7% |
| `21:00–22:00` | 1.00 | `NZONE-ACTUATION` p2; `LOOK-BACK` build (post-E); `WHAT-IF` design; D3-s | 4/4 | b, w, cloud | p2 commit; ~80 D3 checks | 38.2% |
| `22:00–23:00` | 1.00 | `NZONE-ACTUATION` p3; `CARD-HOUSE-ZONES`; `MESSAGE-FORM`; D3-s | 4/4 | b, w, cloud | p3 commit; UI/msg builds start | 41.7% |
| **`23:00–00:00`** | 1.00 | `NZONE-ACTUATION` p4 (no thermostat); `ALL-WELL`/`SAVING-HOUSE`; D3-s | 4/3 | b, w, cloud | p4 commit; ~150 D3-s cumulative | **44.9%** (`38.5%`) |
| `00:00–01:00` | 1.00 | **Screen read #2**; `NZONE-ACTUATION` p5+tests; `STEP-INPUT` & `HUB-SPLIT` notes | 4/3 | b, w, cloud | Design notes drafted; p5 tests | 48.1% |
| `01:00–02:00` | 1.00 | `NZONE-ACTUATION` whole checks+pins; `CARD-HOUSE-ZONES`, `LOOK-BACK`; D3-s | 4/3 | b, w, cloud | Checks/pins running; 1 build done | 51.4% |
| `02:00–03:00` | 1.00 | `NZONE-ACTUATION` self-audit; `MESSAGE-FORM`, `WHAT-IF` rev; D3-s | 4/3 | b, w, cloud | `NZONE-ACTUATION` ready minus therm. | 54.6% |
| `03:00–04:00` | 1.00 | Beta-1 calc-core rehearsal (`STEP-KERNEL`..`HOT-WATER-STEP`); 2nd-rev w1; D3 | 3/4 | b, w, cloud | Rehearsal log; 1–2 verdicts | 57.5% |
| `04:00–05:00` | 1.00 | Beta-1 rehearsal + pins; 2nd-rev pump-ctrl (`STEP-PASS`, `POWER-LOOP`); D3 | 3/4 | b, w, cloud | 2 verdicts; Beta-1 delta list | 60.5% |
| **`05:00–06:00`** | 1.00 | 2nd-rev (`TIMED-WISH`, `HOLD-LEDGER`); Beta-1 checks; D3-s finish | 3/4 | b, w, cloud | 2 verdicts; ~61 survived triaged | **63.4%** (`56.3%`) |
| `06:00–07:00` | 1.00 | Beta-2 pre-join (`CARD-HOUSE`, `HONEST-SAVING`, `NOTICES`); `BARE-VALVES` | 3/4 | b, w, cloud | Beta-2 conflict map; 1 review | 66.3% |
| `07:00–08:00` | 1.00 | Beta-2 checks; 2nd-rev (`FREQ-SPLIT`, `SAFE-STOP`); D3 not-run lot 1 | 3/4 | b, w, cloud | 2 verdicts; Beta-2 suite green | 69.3% |
| `08:00–09:00` | 1.00 | Sun heavy suites (`ACTUATION` & Beta-1/2 deltas); sync D3 refs | 3/3 | b, w, cloud | Rebase/suite logs; D3 synced | 71.9% |
| `09:00–10:00` | 1.00 | `STEP-INPUT`/`HUB-SPLIT` notes polish; `hpo-burst` D3 lot 2 | 3/3 | b, w, cloud | 2 design notes finalized | 74.6% |
| `10:00–11:00` | 1.00 | `NZONE-FORM` prep/design; `BARE-VALVES` vs `ACTUATION` diff check | 3/3 | b, w, cloud | Rebase risk list + `NZONE-FORM` note | 77.2% |
| **`11:00–12:00`** | 1.00 | `ONE-FACT-ONE-OWNER` prep; `NZONE-VALVE-HOUSES` check; D3 gap tests 1 | 3/3 | b, w, cloud | Prep notes; first confirmed-gap tests | **79.9%** (`74.1%`) |
| `12:00–13:00` | 1.00 | D3 confirmed-gap failing tests (batch 1); doc/text discrepancy audit | 3/3 | b, w, cloud | New failing tests + claim table | 82.5% |
| `13:00–14:00` | 1.00 | D3 confirmed-gap tests (batch 2); 2nd-rev delta follow-ups | 3/3 | b, w, cloud | Tests pushed; deltas closed | 85.1% |
| `14:00–15:00` | 1.00 | `NZONE-ACTUATION` thermostat seam stub check + interface doc | 3/3 | b, w, cloud | Clean 1-commit handoff seam | 87.8% |
| `15:00–16:00` | 1.00 | Batch-3 assembly (wave-2 approved) + conflict matrix vs `joined2` | 3/2 | b, w, cloud | Batch-3 candidate (`≤45f/3,500L`) | 90.1% |
| `16:00–17:00` | 1.00 | Batch-3 whole checks on `hpo-burst`; `R12-TEXT-product-strings` pre-audit | 3/2 | b, w, cloud | Check logs; string inventory | 92.5% |
| **`17:00–18:00`** | 1.00 | 2nd-rev sweep on fresh fixes; `R13-TEXT-DOCS` change inventory | 3/2 | b, w, cloud | Sweep verdicts; doc inventory | **94.9%** (`91.8%`) |
| `18:00–19:00` | 1.00 | Beta-1 rebase dry-runs on latest `main`; D3 final ledger push | 2/3 | b, w, cloud | Dry-run diffs; D3 ledger current | 96.9% |
| `19:00–20:00` | 1.00 | Handover pack, receipt audit, queue Mon `00–09Z` `hpo-burst` runs | 2/2 | b, w, cloud | Clean refs, Mon `hpo-burst` queued | 98.7% |
| **`20:00–20:45`** | 0.75 | Final receipts + closeout before `20:45Z` reset | 2/2 | b, w, cloud | Reset-ready at `~100%` | **100.0%** (`100.0%`) |

*(Machine keys: `b`=`hpo-burst`, `b2`/`b3`=`hpo-burst2/3`, `w`=`hpo-workers` CT121 `/dev/shm`.)* **Recalibration rule**: if owner screen read at `20:00Z` shows `<26%` (under-burning), add 1–2 D3/2nd-review/design seats from the Sun tail; if `>36%` (over-burning), drop 1 D3/text seat while protecting critical path and `NZONE-ACTUATION`.

---

## 2. Priority Order (By Value Bought)

1. **Critical path** (unlocks `v13.0` core): `HOLD-LEDGER` (lead merges) → `STEP-PASS` (G42) → `POWER-LOOP` (G38) → `TIMED-WISH` (G32) → `ROOM-LAW` typing (G34, G45-C) → `THERMOSTAT` (Claude build on `398e8a007299`) → `NZONE-ACTUATION` → `NZONE-FORM` → `BARE-VALVES` (G45-G) → `BARE-FORM` → texts → close-out.
2. **Beta enablers**: *Beta 1 (`Mon 4`, calc core)*: `STEP-KERNEL`, `SPEED`, `SOLVE-RECORD`, `ONE-ENGINE-END`, `SEAM-PINS`, `HOT-WATER-STEP`, `QUICK-SOLVE` (G30), `SYSID-ONE-FIT` (G44, G45-D), `SEAM-OBJECTIVE`. *Beta 2 (`Tue 5`, house card/saving/notices)*: `CARD-HOUSE`, `HONEST-SAVING`, `SEAM-NOTICES` (G25), `MESSAGE-PATH` (G23), `LOOK-BACK` (G33, G45-E), `ALL-WELL` (G37), `BACKUP-HEATER` (G45-F), `SAVING-HOUSE` (G43).
3. **Merge-ready batches on `refs/heads/handoff-wip/r13-hold-ledger-joined2` (`2f84075bd919`)**: join G16 (`BLUEPRINTS`), G18 (`LEARNER-LAWS`), G21 (`NZONE-PUBLISH`), G22 (`LEARN-EVIDENCE`), G23 (`MESSAGE-PATH`), G24 (`COP-LEARNER`), G25 (`NOTICES`), G27 (`SETTINGS-TABLE`), G31 (`FREQ-SPLIT`) onto `joined2` (NOT older write door). Group into **≤45 product files / ≤3,500 changed product lines** `[M]` batches of approved members only (candidate split: *Batch 1* core/learning/settings: `LEARNER-LAWS`, `NUMBER-DOOR`, `LEARN-EVIDENCE`, `COP-LEARNER`, `SETTINGS-TABLE`, `BLUEPRINTS`; *Batch 2* surface/notices/publish: `NOTICES`, `MESSAGE-PATH`, `NZONE-PUBLISH`, `MEASURES-HONEST`, `FROST-LEG`, `AWAY-TIME`, `COMFORT-MONEY`, `CARD-HELPERS`, `CARD-DRAWINGS`, `SOLVE-INPUTS`; *Batch 3* wave-2 approvals + `BETA-CHANNEL` tooling bundle). Exact file/line counts MUST be measured at join time (`Not measured here`) and split before opening if over cap; one merge commit per member, verdict SHA named in `BODY.md`.
4. **Second independent reviews (approved pump-control)**: fresh `Pro` seats, code-first, adversarial (`fix-review.md`): G45-F (`BACKUP-HEATER`), G45-G (`NZONE-BARE-VALVES`), then `STEP-PASS`, `POWER-LOOP`, `TIMED-WISH`, `HOLD-LEDGER`, `FREQ-SPLIT`, `SAFE-STOP`.
5. **D3 test-gap search & new tests (G20)**: `61` survived (`1,452` checks) first, then `864` not run, `nice 19` behind builds/joins; add failing tests only for confirmed gaps (zero surviving scripts).

---

## 3. Build Ahead Without Likely Rework (`R13-NZONE-ACTUATION` Above All)

| Group | Joined base | Builder | Waits for (do NOT build early) | Safe to build now |
|---|---|---|---|---|
| **`R13-NZONE-ACTUATION`** | `joined2` (`2f84075bd919`) + `ROOM-LAW` typed (`d54587cec616`) + G42 + G38 + G32 | Antigravity **Pro** (high effort), **1 commit/part** | **`R13-THERMOSTAT` coupling seam** (Claude builds on `TIMED-WISH 398e8a007299`, owner answer A) | Actuator/valve dispatch, every limit + red-without-limit test, zero-zone bit-identical null control, restart/clock/short-forecast guards, clean stub interface for thermostat |
| `R13-LOOK-BACK`, `R13-CARD-HOUSE-ZONES`, `R13-MESSAGE-FORM`, `R13-WHAT-IF-PAGE` | House card `1cc8529dce74` + `NZONE-PUBLISH`; joined `SETTINGS-TABLE`+`MESSAGE-PATH` | Antigravity Pro/Cheap | `LOOK-BACK` waits G45-E approve; `WHAT-IF` design only | UI/forms/revised design; minimal overlap with `THERMOSTAT` |
| `R13-STEP-INPUT`, `R13-HUB-SPLIT` | `joined2` (read-only analysis) | Antigravity Pro | Owner/plan code go-ahead | Design notes only (owner module, moves, order, archscore delta) |
| `R13-PAUSE` (G35), `R13-HOT-WATER-WISH` (G36) | `HOLD-LEDGER`+`TIMED-WISH`; `HOT-WATER-STEP`+`TIMED-WISH` | Antigravity Pro | None (designs approved) | Full build with commit-per-part + pin runs |
| *Hold back (high rework)* | — | — | `NZONE-FORM`, `BARE-FORM`, `TEXT-product-strings`, `TEXT-DOCS`, `CLOSEOUT-CLEANUP` | Wait until `NZONE-ACTUATION`, `BARE-VALVES`, and upstream groups freeze |

---

## 4. Post-Reset Split (`Sun 03 Jan 20:45Z` → `Wed 06 Jan 00:00Z`, `51.25 h`)

`Mon 00Z → Wed 00Z` gives Claude Account A only **`13 pts / 48 h = 0.27 pts/h`** `[E]`. A continuously awake lead (`0.25–0.40 pts/h`) alone burns `12–19 pts` and breaks `97%`. **Batch lead wakes** (e.g., `12` active lead-h = `3.0–4.8 pts`, leaving `8.2–10.0 pts` = **`51–62` Opus seat-h ≈ `34–42` verdicts at `1.5 h` `[G]`**).

- **Antigravity (fresh `100%` week)**: all builds & repairs (`NZONE-ACTUATION` thermostat rebase, `NZONE-FORM`, `BARE-FORM`, `CARD-HOUSE-ZONES`, `MESSAGE-FORM`, `WHAT-IF-PAGE`, `ONE-FACT-ONE-OWNER`), joins & conflict-resolved batches onto latest `main`, non-control reviews (docs/texts/tooling/UI), pin runs, `beta 1/2` rehearsal suites (front-loading heavy `hpo-burst` runs between `Sun 20:45Z` and `Mon 09:00Z` before deletion at `12:14Z`), remaining D3 rows & gap tests.
- **Claude Account A (Account B `100%` at `Wed 00Z`)**: **Opus verdicts on critical-path & pump/valve control branches only**, finishing `R13-THERMOSTAT`, PR open/approve/merge, and release tags (`beta 1 Mon 4`, `beta 2 Tue 5`, `v12.2 Wed 6`). Zero Claude spend on joins, pins, D3, docs, or non-control reviews.

---

## 5. Risks, Opus Verdict Bottleneck & Early-Warning Signals

**Opus verdicts/h at `2.6 pts/h`** (`0.16 pts` / Opus seat-h `[M]`; lead `0.25–0.40 pts/h` `[M]` → **`2.20–2.35 pts/h` = `13.75–14.69` Opus seat-h/h** `[E]`):

| Budget regime | Avail. Opus seat-h/h `[E]` | Delta `0.75 h` `[G]` | Typical `1.5 h` `[G]` | Heavy ctrl `2.5 h` `[G]` |
|---|---:|---:|---:|---:|
| `2.6 pts/h` (Sat low) | `13.75–14.69` | `18.3–19.6 v/h` | `9.2–9.8 v/h` | `5.5–5.9 v/h` |
| `2.9 pts/h` (Sat high) | `15.62–16.56` | `20.8–22.1 v/h` | `10.4–11.0 v/h` | `6.2–6.6 v/h` |
| `0.96 pts/h` (`Sat 20Z→Mon 00Z`) | `3.50–4.44` | `4.7–5.9 v/h` | `2.3–3.0 v/h` | `1.4–1.8 v/h` |
| `0.27 pts/h` (`Mon 00Z→Wed 00Z` avg) | `0.00–0.13` | `0.0–0.2 v/h` | `0.0–0.1 v/h` | `0.0–0.1 v/h` |

*Key asymmetry*: **Saturday's ceiling is GitHub (`1.6–2.4 PR/h`, `20` open, `45f/3,500L` batch cap), NOT Opus tokens**. **Mon–Wed flips to Account A tokens** (`0.27 pts/h` avg forces batched wakes).

| Risk | Early-warning signal | Mitigation |
|---|---|---|
| Ageing branches / silent merge breaks | >6 h unjoined past `main`, or green merge with deleted-helper call | Batch-join daily onto newest `main`; run cross-side deleted-symbol check (`TABLE.tsv`, as in G21) |
| Opus verdict queue starves critical path | >3 critical-path heads awaiting verdict, or review wait >2 h | Send commit-per-part diffs (`NZONE-ACTUATION`); push non-control reviews to Antigravity; cap concurrent Opus seats |
| Account A overspend before `Wed 00Z` | `>57%` `Sat 20Z`, `>84%` `Mon 00Z`, or lead continuously awake Mon–Tue | Pause non-critical Opus reviews; switch lead to 2–3 batched wake windows/day |
| Antigravity blind burn drift | Owner screen read deviates `>±5 pts` from Option C checkpoint | Re-weight Pro/cheap ratio; expand/trim D3/text tail seats at `20:00Z` & `00:00Z` |
| `hpo-burst2/3` (`Sat 18Z`) / `hpo-burst` (`Mon 09Z`) cliff | Long job started >`Sat 16:30Z` on b2/b3, un-fetched results at `Sat 17:30Z`, or new heavy job started >`Mon 09:00Z` | Freeze b2/b3 `16:30Z`, pull off by `18:00Z`; drain `hpo-burst` before `Mon 09:00Z` (then shift to CT121 + cloud) |
| `THERMOSTAT` slip stalls `NZONE-ACTUATION` | `TIMED-WISH` (G32) not frozen by `Sat 20Z` | Build non-thermostat parts against stub interface; apply coupling commit last |
| `BARE-VALVES` drift vs `NZONE-ACTUATION` | G45-G reviews `ab2f7f9fb7d0` (on `ROOM-LAW 74b85c52`) while `ACTUATION` moves | Hold `BARE-VALVES` join until `ACTUATION` interface commits freeze |
| Batch exceeds `45` files / `3,500` lines | Diff stat hits `>40f` or `>3,100L` while adding member | Split into smaller approved batch before running whole suite |
| False reds / timeouts under server load | `TimeoutExpired` / rc `137` / load `>3×cores` / `<8 GB` free | Check `uptime`+`free -g`; re-run single script alone (`nice 10`/`19`) before calling a fail |

---

## 6. Three Options Compared & Recommendation

| Metric | **A. Level 29 h Pace** | **B. Heavy Burst Front-Load** | **C. Critical-Path Front-Load + Taper (Rec.)** |
|---|---|---|---|
| Seat profile (`Pro` / `Cheap` h) `[G]` | `~85 / ~123` (`2.97%/h` flat) | `~115 / ~62` (`5–6%/h` Sat, idle Sun) | **`99.75 / 93.25`** (`4.1→1.8%/h` smooth taper) |
| Checkpoints `20Z/00Z/06Z/12Z/18Z/20:45Z` `[G]` | `27/39/56/74/92/100%` `[E]` | `38/58/79/94/100/100%` | **`31/45/63/80/95/100%`** |
| `hpo-burst` / `b2` / `b3` utilization | Poor (misses early window) | High (risks `>3×cores` false reds) | **Optimal** (`b2/b3` drained pre-`18Z Sat`; `hpo-burst` full to `Mon 09Z`, ≤6 heavy) |
| Critical path & `NZONE-ACTUATION` finish | Late Sun (`+8–12 h` slip `[G]`) | Sat night (high rework/churn) | **Early Sun `~02Z`** (thermostat seam clean) |
| Waste / early-exhaustion risk | Low (misses beta-1 prep) | High (exhausts quota by `15Z Sun`) | **Low** (useful tail absorbs ±10% burn variance) |
| D3 / 2nd-review throughput | High (starves early builds) | Low (runs out before D3 tail) | **Balanced** (61 survived + 2nd-reviews + gap tests) |
| Claude Account A protection | Good | Moderate (floods Opus queue Sat) | **Best** (paces Opus inputs to GitHub/Mon–Wed cap) |

**Adopt Option C.** It turns every expiring server hour (`b2/b3` today, `hpo-burst` to `Mon 09Z`) into critical-path repairs, `NZONE-ACTUATION`, and `joined2` batches, keeps the tail flexible for recalibration against owner screen reads so Antigravity lands cleanly near `100%` at `Sun 20:45Z`, and reserves Claude's scarce `Mon–Wed` `0.27 pts/h` budget exclusively for Opus control verdicts, merges, and releases.
