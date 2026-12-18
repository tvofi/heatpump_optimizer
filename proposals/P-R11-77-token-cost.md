# P-R11-77 — token cost of the round: ledger, levers, and whether 30-40% is reachable

Owner request 2026-11-18. This is a measurement only. Nothing in the tree, the settings or the running programme was changed.
Scratch, scripts and raw outputs: `~/hpo-seats/r11/token-study/` (`parse.py`, `ledger.py`, `orch.py`/`orch2.py`, `rt.py`, `fires2.py`, `raw.json`, `ledger.md`, `phases.md`, `review_strength.txt`, `rs_fixer.txt`).

## 0. Units, sources, and what cannot be measured

- **Source.** 1,450 transcripts under `~/.claude/projects/*heatpump*` (8 orchestrator sessions and 1,442 subagent transcripts, workflow subagents included). Usage is read from each assistant record and deduplicated by message id, because a message split into several content records repeats its usage. Rounds are split by timestamp at **2026-11-15T12:40Z**, the end of the round-10 closure session. R10 on this host starts 2026-11-01. R11 runs to 2026-11-18T18:45Z, about 78 h.
- **Two units.** *Raw* is input + cache-read + cache-write + output. *Weighted (w)* is an input-token equivalent at list ratios: input 1, cache-write 1.25, cache-read 0.1, output 5. Raw is 98% cache-read, so it overstates cheap re-reads by about 10x. Every lever below is priced in **w**. Model price is left out of w. Model routing is priced separately in §3, because it changes cost but not tokens.
- **Not measurable from here:**
  1. **Cloud seat tokens.** RemoteTrigger run logs are out of reach. The cloud ledger is therefore *fires × the per-seat mean of the same role and model run locally* (§1.3). It is an estimate with a stated range, not a measurement.
  2. **The scorecard `tokens` read is unread.** `round_metrics.py` returns "tokens unread (no token ledger tokens.tsv; R11-PRE-TOKEN-LEDGER builds it)", and no `tokens.tsv` exists on this host.
  3. **Why cloud seats went quiet.** Re-fire causes cannot be read without run logs.
  4. **Reviewer model in review_strength.** It stratifies by reviewer *kind* (cloud/local) and fixer, not by reviewer model, so first-pass yield by reviewer model has no measurement.
  5. **Fable price.** Fable is counted at opus weight, which is an assumption.

## 1. Ledger

### 1.1 Totals (host-local, measured)

| round | raw tokens | input | cache-read | cache-write | output | weighted (w) |
|---|---|---|---|---|---|---|
| R10 (11-01 .. 11-15T12:40) | 21.29 B | 0.21 M | 20.88 B | 359 M | 50.1 M | 2,788 M |
| R11 so far (78 h) | 5.87 B | 0.05 M | 5.74 B | 113 M | 16.2 M | 795 M |

How w splits across token classes in R11: cache-read 72%, cache-write 18%, output 10%, input ~0. **The cost is context size × number of calls, not new text.**

### 1.2 By model (measured, w)

| model | R10 raw | R10 w | R10 % | R11 raw | R11 w | R11 % |
|---|---|---|---|---|---|---|
| opus | 10.58 B | 1,282 M | 46.0 | 5.06 B | 672 M | 84.4 |
| fable | 6.68 B | 775 M | 27.8 | 0.59 B | 80 M | 10.0 |
| sonnet | 3.96 B | 708 M | 25.4 | 0.18 B | 34 M | 4.3 |
| haiku | 0.08 B | 23 M | 0.8 | 0.04 B | 10 M | 1.2 |

### 1.3 By seat role (local measured + cloud estimated, w in M)

Local seats are classified from their description and first prompt. The cloud estimate is the fire count from the RemoteTrigger `create` calls in transcripts × the local per-seat mean w for that role and model. The per-seat means are: fixer opus 2.01, sonnet 0.57, fable 2.79; reviewer opus 0.95, sonnet 0.26, fable 5.93 (n=4); designer fable 2.27, opus 1.28; finder opus 3.31; design-reviewer opus 0.66; verifier opus 1.01. A cloud finder box runs several seats, so it is taken as 4 finder seats.

| role | R10 local | R10 cloud fires | R10 cloud est | R11 local | R11 cloud fires (f/o/s) | R11 cloud est |
|---|---|---|---|---|---|---|
| orchestrator | **1,599** (57% of local) | – | – | **395** (50%) | – | – |
| standing dispatch | 389 | – | – | 27 | – | – |
| standing merge | 184 | – | – | 1 | – | – |
| fixer | 172 | 967 | ~1,360 | 53 | 211 (19/170/22) | ~410 |
| reviewer | 34 | 864 | ~1,020 | 13 | 182 (11/166/5) | ~225 |
| triage | 135 | 16 | ~16 | 7 | – | – |
| mechanical (body/record/land/stamp) | 103 | 17 | ~7 | 20 | – | – |
| root-cause | 45 | 44 | ~37 | 7 | 4 | ~5 |
| read/diagnose + other | 73 | 119 | ~120 | 22 | 60 | ~60 |
| designer | 9 | 112 | ~200 | 3 | 48 (19/29/0) | ~80 |
| design-reviewer | 5 | 78 | ~65 | 2 | 29 | ~23 |
| finder | 3 | 13 | ~43 | **140** | 48 (34 boxes) | ~485 |
| verifier | 17 | 14 | ~14 | 40 | 10 | ~10 |
| judge | 3 | 4 | ~2 | 2 | 1 | ~0.5 |
| architect / plan-review | 13 | 10 | ~14 | 12 | 11 | ~15 |
| workflow sweep / gather / ingest / records | 3 | – | – | 50 | – | – |
| evaluator | – | – | – | 2 | – | – |
| **total** | **2,788** | ~2,260 | **~2,900** | **795** | ~604 | **~1,310** |

- **Round totals (local + cloud estimate):** R10 ≈ **5.7 B w** (range 4.2–8.6 B if cloud is 0.5–2× the analogue), R11 so far ≈ **2.1 B w** (1.45–3.4 B).
- **Orchestrator share of the round:** 28% in R10 and **19% in R11** (12–27%).
- **Per merge to main:** R10 ≈ 12 M w for each of 464 merges. R11 ≈ 21 M w for each of 98 merges (19 production), but R11 includes its finding phases.

### 1.4 R11 by phase (local measured, w in M)

| R11 phase | hours | orchestrator | finder/verify/judge/sweep | other local seats | local total | cloud fires |
|---|---|---|---|---|---|---|
| pre-finder groups | 30.3 | 196 | 26 | 73 | 295 | 287 |
| finders | 19.8 | 78 | 128 | 17 | 223 | 134 |
| verify + judge | 16.8 | 59 | 70 | 28 | 157 | 75 |
| P3 plan | 3.6 | 18 | 2 | 21 | 40 | 15 |
| fix phase (so far) | 7.7 | 44 | 6 | 31 | 81 | 83 |

### 1.5 Where the orchestrator's tokens go

- **Context per call:**
  - mean 429 k tokens, p90 612 k, in both rounds;
  - each compaction segment starts at a median of **116 k**, reaches **273 k** by call 30 (the corpus re-read and state rebuild), and compacts at **~666 k** (max 671 k);
  - a segment runs a median of 290 calls, and each call costs about 43 k w in cache-read alone.
- **Wakes:** 16,768 in R10 and 2,593 in R11. By trigger, in w:

| trigger | R10 wakes | R10 w | R11 wakes | R11 w |
|---|---|---|---|---|
| "Agent … is waiting on its own background work" | 9,341 | **745 M (47% of orch)** | 288 | 25 M (6%) |
| background command completed (wake.sh: 3,315 / 1,271) | 3,647 | 528 M | 1,648 | **269 M (69%)** |
| agent finished | 1,301 | 141 M | 283 | 35 M |
| human / owner text | 941 | 127 M | 319 | 58 M |

- **Wakes that did nothing:**
  - R10: 6,706 wakes made no tool call (216 M, 13.5% of the orchestrator). 5,213 of them were "waiting on background work" pings.
  - R11: 348 such wakes (11 M, 2.9%).
  - R11 wake.sh wakes whose only tool calls were reading the output and re-arming: **470 of 1,271, 51 M**.
  - Of the 407 wake outputs still on disk for this session, **74 (18%) held only re-emitted owed lines** (UNACTIONED / RECONCILE-UNHELD / OWED). Those are the 30-minute reminders `wake_filtered_r11.sh` re-emits by design.
- **Tool output carried in context until compaction:** 24% of orchestrator w in both rounds. **Corpus reads alone are 12.3% (R10, 196 M) and 13.1% (R11, 52 M).** The corpus is `hook/corpus.txt`: 320 KB, about 133 k tokens, 136 sections, and `instruments/*.md` are ~72% of its lines. Large non-corpus outputs are small: capping every other result at 2 k tokens saves 1.8% of orchestrator w in R10 and 0.6% in R11.

## 2. Quality and throughput evidence used

- **review_strength.py** over the same windows (`review_strength.txt`):

| window | PRs | verdicts | real-catch blocks | bookkeeping blocks | incidence | first-pass |
|---|---|---|---|---|---|---|
| R10 | 427 | 948 | 182 (0.43/PR) | 229 (0.54/PR) | 0.28 | 212/420 |
| R11 | 103 | 174 | 37 (0.36/PR) | 26 (0.25/PR) | 0.28 | 56/100 |

  Cloud and local reviewers have the same incidence (R10: 0.26 vs 0.28).
- **Bookkeeping blocks a mechanical pre-check would have caught before a reviewer fired:**
  - R10 ≈ 100 verdicts: ci-red 61, carry-missing 12, body-stale 6, introduced-red 6, merge-conflict 5, ci-cancelled 4, self-test-red 3, red-checks 2, main-conflict 2, head-moved 2.
  - R11 ≈ 16 verdicts: ci-red 7, merge-conflict 3, introduced-red 2, red-check 2, test-red 1, carry-missing 1.
- **Re-fires:** in R11, 45 of 594 cloud fires repeat a task name already fired (7.6%), and 46 are explicitly marked re-fire, resume or relaunch. 77 fires are repairs and 71 are delta reviews. In the R10 ledger, 38 fixer fires were marked re-fire or quiet, out of 967.
- **Compaction wall time:** a median of 1.8 min from the last call before a compaction to the first after it. A median of 8.4 min from the compaction to the 30th call, which covers the corpus re-read and re-arm.
- **Fixer-model quality:** see §2.1.

## 3. Levers, priced

Percentages are of the **R11 round total, central 2.1 B w**. The figure in brackets is the share of the *measured local* 795 M. "No measured risk" means a mechanism that leaves every seat's reasoning input unchanged, or removes only work whose verdict class is bookkeeping.

| # | lever | R11 saving | % of round (local) | quality risk, with evidence | throughput risk | null control (what would show it costs quality) |
|---|---|---|---|---|---|---|
| L1 | **Orchestrator compacts earlier**: auto-compact at 400 k instead of ~666 k. Simulated from the 24 R11 segments: cache-read 360→247 M, +45 compactions at ~0.35 M w each. At 500 k: −65 M, +15 compactions. | **97 M** (65 M at 500 k) | 4.6% (12%); at 500 k 3.1% (8%) | **Real.** About 3× as many compactions (one every ~70 min). Each compaction is where owed items and working state are lost; the corpus-re-read gate exists because of that. | +45 × ~10 min = ~7.5 h of a 78 h round with the orchestrator rebuilding (~10%); ~2.5 h at 500 k | Owed lines older than 30 min, OWED-ACK misses and FIRE-OWED counts per orchestrator-hour, before against after; plus CP-OWED latency. Any rise voids the lever. |
| L2 | **Corpus re-read trimmed** to CLAUDE.md, the orchestrator contract and rules (~28% of lines); instrument pages read on demand by grep | **37 M** (of 52 M carried) | 1.8% (4.7%) | Conflicts with the owner ruling "read the whole corpus, always, incl. instruments/*.md each compaction". The ruling followed misses; this study does not count how many. | none; re-arm is ~5 min faster | Instrument misuse after compaction: a wrong flag, a hand-rolled loop where an instrument exists, a refused instrument call. Count per compaction before against after. |
| L3 | **Wake churn**: the wake script swallows re-emitted reminders and wakes only on new lines or on a reminder older than N hours; "waiting on its own background work" pings are not delivered to the orchestrator | **≤76 M** (51 M re-arm-only wake.sh wakes + 25 M agent-waiting pings) | ≤3.6% (9.6%) | The reminder half conflicts with the owner ruling that every board line is disposed the turn it appears. The 30-min re-wake is how an undisposed line resurfaces. The agent-waiting pings carry no information (R10: 5,213 of 9,341 drew zero tool calls), so that half (25 M, 1.2%) carries no measured risk. | none | Age distribution of undisposed board lines (stale-line count at each sweep). It must not rise. |
| L4 | **Seat cache expiry**: local seats wait 5–30 min (median gap 10 min) inside the 5-minute cache window, so the next call rewrites the whole prefix. In R11, 315 such rewrites cost 60 M of excess w, and calls that issue sleep or watch loops cost a further 43 M. Fix: 1-hour cache on waiting seats, or waits under 4.5 min, or a seat that ends and is re-fired on the event. A blanket 1-hour cache nets only 22 M, because every write costs 2.0 instead of 1.25. | **30–55 M** | 1.4–2.6% (4–7%) | **None measured.** Cache state does not change what the model reads. | none if the cache is changed. The "end and re-fire" variant adds a ~25 k-token fresh prefix per re-fire. | Seat outcome classes (handoff, verdict mix) unchanged. The cache-write share of seat w should fall from 30% toward its first-call share of ~5%. |
| L5 | **Reviewer pre-check**: fire a reviewer only at green required CI, a mergeable head and a passing carry/body lint (the instruments exist) | **~15 M** (16 × ~0.95 M); R10 ≈ 95 M | 0.7% (1.9%); R10 1.7% | **None.** These verdict classes are bookkeeping, not real catches. Incidence of real blocks is unaffected by construction. | positive: a fix round no longer waits on a reviewer | Real-catch incidence per reviewed PR (0.28) must not fall. Pre-check refusals that a reviewer would have merged count as false positives. |
| L6 | **Re-fires and quiet seats**: 45–46 repeat fires in R11 | ≤70 M upper bound; realistically 20–35 M | ≤3.3%; realistic 1–1.7% | Unknown. A re-fire resumes its predecessor's refs (ruling 11-11), so part of the spend is not lost. The cause of a quiet seat cannot be measured from here. | Removing a re-fire that was needed slows the group | Groups whose re-fire was skipped must not show a longer time to handoff |
| L7 | **Workflow-subagent context floor**: a workflow subagent's first call is 75 k tokens against 25 k for a named seat, and that floor is 26% of its w. A slimmer workflow agent would cut 50 k × ~3,450 calls. | **~17 M** | 0.8% (2.1%) | none (the system prompt and tool list are not task content), if the harness allows the change | none | Verifier and sweep outputs: the same finding counts on a replayed input |
| L8 | Brief and role-pack size: the median brief is ~3 k chars and the role pack 23–43 k chars; the seat floor is 11–15% of seat w | ~7 M | 0.3% | none | none | – |
| L9 | Long non-corpus tool output capped at 2 k tokens | 2 M | 0.1% | – | – | **Refuted as a lever in R11.** It was 1.8% of orchestrator w in R10, mostly `get_run_log`. |
| L10 | Prompt-variation cache misses (mid-session prefix rewrites) | ~6 M | 0.3% | – | – | **Refuted.** 98 orchestrator and 30 seat rewrites. |
| L11 | **Model routing**: S-size fixers to sonnet. In R11, 170 of 211 cloud fixers ran on opus; reviewers run on opus by owner ruling 11-16. | 0 tokens. Price only: up to ~0.4 × the S-fixer share of ~410 M | – | **Measured risk (§2.1).** In R10, sonnet-fixed PRs had real-catch incidence 0.49 against 0.25 for opus, and first-pass 27% against 47%. Reviewers are bound by "all reviewers on opus" and reviewer ≥ fixer. **Not recommended.** | more review rounds per PR | First-pass rate and real-catch incidence on sonnet-fixed PRs against opus-fixed PRs at the same size |
| L12 | Duplicate seats on one task | inside L6 | – | – | – | Three cases in R11 ("verify box" ×6, reviewer 3685 ×3) |
| – | **Already taken between R10 and R11**: standing dispatch and merge seats retired into beat rows (R10: 573 M of seat w plus 745 M of orchestrator "waiting" wakes ≈ **1.3 B, ~23% of R10**) | – | – | – | – | Orchestrator w per hour did not fall (R10 4.6 M/h, R11 5.1 M/h): calls per wake rose from 1.7 to 3.4 |

Output and thinking tokens are 10% of local w in R11 (81 M). They are not priced as a lever, because effort is set per turn by owner ruling 11-15.

### 2.1 Fixer model against review outcome

This is `review_strength.py --by fixer` with the R10 roster (`rs_fixer.txt`). R11 PRs have no roster fixer model yet; all 103 fall under "none".

| fixer model (R10) | PRs | verdicts | real blocks/PR | real incidence | bookkeeping/PR | first-pass |
|---|---|---|---|---|---|---|
| opus | 96 | 237 | 0.39 | 0.25 | 0.68 | 44/93 (47%) |
| sonnet | 82 | 211 | 0.73 | **0.49** | 0.70 | **21/79 (27%)** |

- **Sonnet-fixed PRs drew twice the real-catch incidence and passed first review much less often.** Each extra round costs a repair fixer plus a delta reviewer (~1.5–3 M w).
- **The task mix is not controlled.** Size is not crossed with model here, and sonnet got the groups the roster rated lighter. Even so, that bias runs against sonnet looking worse, so the gap cannot be read as a mix artefact.
- **This measurement is against L11.** Moving fixers down to sonnet carries a measured quality risk and probably costs tokens, not saves them.

## 4. Verdict on 30–40%

- **Not reachable without risk.** The levers with no measured quality or throughput risk are:
  - L4 seat cache, 1.4–2.6%;
  - L5 reviewer pre-check, 0.7%;
  - the agent-waiting half of L3, 1.2%;
  - L7 workflow floor, 0.8% (if the harness permits it);
  - L8–L10 together, ~0.7%.

  Together they come to **~5–6% of the R11 round** (about **13–15% of the measured host ledger**).
- **Adding every lever that carries risk** brings the total to **~13–18% of the round** (10–23% across the cloud-estimate range), and about 40% of the host ledger. Those levers are L1 at 400 k (4.6%), L2 (1.8%), the reminder half of L3 (2.4%) and L6 (1–1.7%). Two of them, L2 and L3, change standing owner rulings. L1 costs about 10% of orchestrator time in compaction and rebuild.
- **Why 30–40% is out of reach.**
  - The round's remaining weight is cloud fixers, reviewers, designers and finder boxes, an estimated 62% of R11.
  - Their token use is set by scope ("dimensions check everything, full scope"), by reviewer rounds that are real catches (0.36–0.43 per PR), and by model rulings.
  - None of these has a lever in this data that leaves quality unchanged.
  - The one large waste class, polling standing seats and the "waiting" wakes they caused, was already removed between R10 and R11. It was about 23% of R10.
- **The 30–40% figure holds only for the host ledger,** and only by taking L1, L2 and L3 in full, which needs two owner rulings changed.
- **Recommended combination with no measured risk:** L4 + L5 + the agent-waiting half of L3 + L7. It saves ~4–5% of the round now. Run L1 at 500 k as a trial gated on its null control (stale owed-line age and OWED-ACK misses per hour), for a further ~3%.
- **Before any further pricing,** build the token ledger (`tokens.tsv`, R11-PRE-TOKEN-LEDGER) so that cloud seats are measured rather than estimated. The cloud estimate's 0.5–2× range is the largest uncertainty in this report.

## Owner ruling 2026-11-18
"Safe cuts, trial context cut": L4, L5, the agent-waiting half of L3 and L7 accepted now; L1 trialled at 500k, gated on owed-line age, OWED-ACK misses and CP-OWED latency. L2 and the reminder half of L3 not accepted.
