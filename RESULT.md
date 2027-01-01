Judge: build this form: change-first reading (no map)

## For the owner

**What the map would have caught.** I traced 64 false sentences from round 13. Only 25 became false through a later code change; 39 were wrong the day they were written, which no map catches. With careful tags, your map flags 19 of the 25, and a reader then recognises 17.

**What it would cost.** About 180 document parts to re-check per merge. In 148 sampled alarms, not one needed a text change because of that merge. Readers would learn to click "still true". Tagging 5,417 parts costs about 20 million model tokens, and re-checking 120 million or more per 200 merges.

**What I recommend.** Keep your goal, drop the matrix. The reviewer of each code change lists what the change alters for a reader, searches the documents for it, and names every sentence it makes false. Those sentences are corrected in the same change. In a blind test this found 11 of the 25, and 25 of 26 checked reports were right. It costs about 28,000 tokens and half a minute per merge, or 5 million per 200 merges.

**What it does not solve.** It misses more than half of the sentences that go stale, and your map would find more of them. Text that is wrong when written stays with the audit rounds. A separate check of new text caught half in a test, but costs about three times as much per merge.

It changes the reviewer's contract, so it needs your approval.

## Forms compared

Recall is over the 25 sentences a later merge made false (of 64 false ones). Load is the average over the last 200 merges, 2026-12-23 to 2027-01-01. "Needed" is the share of sampled alarms where that merge made the part wrong. Tokens are measured on the reader seats of this job.

| form | recall, of 25 | alarms per merge | needed | tokens per 200 merges |
|---|---|---|---|---|
| 1. As proposed: hand tags at symbol grain, matrix, every pull request | 19 flagged, 17 recognised | 178 (61 user, 117 developer) | 0 of 36 | 121 M or more, plus 20 M to tag and about 6 M upkeep |
| 2. The same, user documents and strings only | 12 of 16 flagged | 61 | 0 of 17 | 41 M or more, plus tagging |
| 3. Parts and links derived by machine, symbol grain | 6 | 38 | 0 of 80 at the near-identical statement grain | 26 M |
| 4. Derived by machine, file grain | 17 | 316 | 0 of 112 | 215 M |
| 5. Form 3 once a round or at the stamp | 6, found late | 1,707 distinct parts per 200 merges | not sampled | 6 M |
| 6. Facts generated from code | about 6, by my reading of the 25 | none | does not apply | none per merge; building not priced |
| 7. An independent read of every new or changed part | 0; 13 of 26 of those wrong from the start | 8 | 3 of 26 random new parts flagged, not verified | 17 M |
| **8. Change-first reading, no map** | **11** | **1 reading** | **25 of 26 reports real** | **4.6 M (164 merges that change code meaning); 2.2 M for the 77 that touch the product** |

Estimated tokens per stale sentence caught: form 1 about 2.1 M, form 8 about 0.12 M. This uses an estimate of 82 sentences made false in the 200 merges (sample weighted by stratum size).

95% intervals (Wilson): 19 of 25 is 57 to 89%; 11 of 25 is 27 to 63%; 0 of 148 is at most 2.5%; 25 of 26 is 81 to 99%. Forms 1 and 8 overlap a little on recall; they do not overlap on needed alarms or cost.

## 1. What exists

| mechanism | catches | leaves open |
|---|---|---|
| `tests/doc_claims.py` (56 `check_*` functions, pull-request gate) | registered shapes: figures, defaults, counts, labels, step numbers, links | every sentence of no registered shape |
| `tools/audit/text_ledger.py` | a finder that skips a sentence | truth, which is the seat's; only its self-test runs in CI |
| `tests/closures.json`, `tests/closure.py` | which test scripts a file can reach | no link from text to code; most document folders are `INERT` |
| `tools/policy/brief_lint.mjs` | citations in rosters and carries | prose |
| `tools/policy/counts.mjs`, `tests/entities.py` | counts in policy text; some labels and module counts | behaviour |
| D5 and D6 briefs | every sentence, once a round | the time between rounds |
| rounds 11 and 12 text groups | repair | prevention |

`dev/governance/roles/fix-review.md` has no step that asks whether a change makes a document false, and the pull-request template has no such heading. In the terms of `defect-root-cause.md` this is state (a): the process did not exist. Bug class I5 is marked barriered by `doc_claims.py`, yet round 13 found the statements below.

## 2. The need

| round | recorded |
|---|---|
| 10 | 39 false or stale rows of 369 in the configuration-flow strings; 3 D5 findings |
| 11 | 20 D6 findings, 19 judged, all verified; their titles state about 67 statements |
| 12 | 164 D6 register rows: 129 verified, 31 weakened, 4 baseline-only. The register holds no sentence count |
| 13 so far | 544 distinct false or stale sentences: 186 in user documents, 106 in user strings, service texts and blueprints, 252 in developer documents. Found, not yet judged; seven of the ten D6 seats had not finished when read |

**Sample.** Every round-13 ledger row with verdict false or stale, in three strata, ordered by a hash of its text, first 26, 20 and 20. Of 66, one was a duplicate sentence and one was not in fact false, leaving 64 (62 clearly false, 2 a matter of reading).

| | user documents | strings | developer documents | all | days it stood, median |
|---|---|---|---|---|---|
| a later merge made it false | 11 | 5 | 9 | 25 | 25 |
| false from its first day | 11 | 15 | 10 | 36 | 87 |
| a rewrite made a true sentence false | 2 | 0 | 1 | 3 | 20 |

One merge, 2ac50c3b08 (the set-up flow), made 5 of the 25 false. Each sentence with its merge and evidence is in `sample_diagnosed.json`. I re-read eight by machine (`tool/spot.py`); all eight held.

## 3. The prototype

`tool/docmap.py` splits documents into paragraphs, table rows and strings, and links them by the file, symbol, setting, entity or screen label they name. Comments, layout and moves are invisible to its symbol grain.

| | parts | linked to a symbol | linked to nothing |
|---|---|---|---|
| user paragraphs | 1,089 | 460 | 618 |
| user table rows | 849 | 684 | 165 |
| user strings | 1,088 | 858 | 230 |
| developer paragraphs | 1,948 | 528 | 1,010 |
| developer table rows | 443 | 100 | 248 |

So 2,271 of 5,417 parts (42%) can only be tagged by a person or a model. This census predates the last table-splitting fix, which changed links and not parts.

**Blind hand tags.** Two readers tagged 57 parts without seeing later history: 25 that later went stale, at the merge just before, and 32 drawn at random. Tags were fresh, so 19 of 25 is a best case.

## 4. The replay (200 merges)

| audience | grain | merges that fire | parts per firing merge: median | 90th percentile | largest |
|---|---|---|---|---|---|
| user | file | 135 | 22 | 1,451 | 1,729 |
| user | symbol | 65 | 24 | 365 | 751 |
| user | statement | 59 | 10 | 249 | 664 |
| user | constant or setting | 44 | 1 | 165 | 600 |
| developer | file | 161 | 63 | 240 | 698 |
| developer | symbol | 106 | 8.5 | 28 | 65 |
| developer | statement | 105 | 9 | 26 | 63 |
| developer | constant or setting | 94 | 8 | 17 | 23 |

Machine-map recall: file 17, symbol 6, statement 5, constant 2, of 25.

**Needed alarms.** 112 machine-map alarms (80 at statement grain, 32 at file grain only), drawn merge first so that one huge merge does not fill the draw: none needed a change, 2 parts were already wrong. 36 hand-tag alarms: none needed a change, 13 were on text already wrong. Needed alarms do exist: the same merge edited 136 of the 5,495 parts that fired at statement grain (2.5%), which fits the upper limit of 2.5% for 0 of 148.

**Are the readers just lenient?** No. The 25 parts known to go stale were mixed unmarked into the same batches, and the readers said "needs a change" for 22.

| null control | file grain, parts fired (user / developer) | symbol grain |
|---|---|---|
| comments only | 1,565 / 77 | 0 |
| layout only | 1,565 / 77 | 0 |
| eight functions moved | 51 / 17 | 0 |
| tests only | 4 / 78 | 0 |
| one default changed (positive control) | 1,316 / 13 | 2 user parts |

**Change-first reading.** Three readers got 25 merges, 21 of them known to have made text false, and no map. They named 66 statements. They found 11 of the 25 sampled sentences; a twelfth was named through another sentence on the same fact and is not counted. A separate reader tried to refute 26 of the 66: 25 were real, 1 was older. On the 4 ordinary merges they named 1 statement.

## 5. Cost

- **Reading:** 3.4 k tokens per alarm in the machine batches, 6.1 k in the control batches. Change-first: 28 k tokens and 24 s per merge, an upper figure because a reviewer has already read the change.
- **Tagging:** 3.8 k tokens per part, about 3 tags each.
- **Stored matrix:** 11 of 25 sampled merges would have changed it, by up to 37 rows, so one large file would often conflict between parallel branches. A map derived on each run avoids this.
- **CI:** the prototype needs about 6 s of processor time per merge when warm, and 23 s for a full cold build.
- **Machinery cap:** a new required check enters only when one retires. Form 8 adds a review step, not a required check.
- **Cost test, in wall-clock:** form 8 is 164 x 24 s, about 1.1 hours per 200 merges, against an estimated 39 stale sentences caught. What a false sentence costs to find and repair in a round is **not recorded**, so that side stays open.

**Does the check show that somebody verified?** "Still true" shows nothing, and with no needed alarm in 148 it would become a habit. In form 8 the reviewer must name the changed facts, the words searched and the sentences found, which can be checked. Known cases can be sent in blind once a round to measure the reviewers.

## 6. Group text for the plan

**Group:** R13-DOCS-CHANGE-FIRST. **Size:** S. **Policy:** yes, owner approval before merging.

**Scope.** In `fix-review.md`, one step for a change that alters the meaning of product or tool code: list the facts a reader could notice (screens, menus, order, lists, counts, defaults, names, what is written when); search `README.md`, `docs/`, `strings.json`, `services.yaml`, `blueprints/` and the tool's own page; name each sentence the change makes false. In user text it blocks; in developer text it is a note with its `Carry:`. The verdict carries `Docs: <facts> | <words searched> | <sentences or none>`.

**Files:** `dev/governance/roles/fix-review.md`, its generated copies if any, `tools/audit/seat/bus.sh` (reads the line), `tools/audit/seat/review_packet.py` (prints the heading), and their self-tests. The contract's size cap must be paid by cutting text there.

**Order:** beside the text repairs; neither waits for the other. Earlier is better, as it stops new stale text while the repairs run.

**Failing tests that prove it detects.**
1. `bus.sh`: a verdict on a product change without the `Docs:` line is accepted today and must be refused. A comment-only, move-only or test-only change needs no line.
2. Blind replay, once a round and not in CI: the 21 merges in `diffread_key.json`. Keep the step while readers find at least 7 of the 25 sentences; below that, withdraw it.

**Untested option.** Giving the reviewer the machine map's symbol-grain hits as hints could raise 11 to at most 14 of 25.

## Limits

- The sample holds only sentences that survived to round 13, so text repaired earlier is missing.
- Each judgement is one model reader's, apart from the checks named above.
- 21 of the 25 change-first merges were chosen because they made text false. On ordinary merges the share of right reports may be lower.
- Hand-tag load comes from 32 random parts, so 178 per merge is rough.
- Two readers noted that some hand-tag alarms quoted text that had since been rewritten. I kept them as not needed.

## Commands

Run from this folder with `R` set to a full clone holding the finder branches. The scripts read and write working files under `$HOME`.

- Sample: `python3 tool/frame.py $R sample_raw.json`, then `tool/packets.py`
- Census and replay: `python3 tool/docmap.py census --repo $R`; `python3 tool/docmap.py replay --repo $R --n 200 --out r200.json`; `python3 tool/stats.py r200.json 200`
- Recall: `tool/recall.py $R`; hand tags: `tool/handin.py $R`, `tool/hand.py $R`
- Null controls: `tool/nulls.py $R`; stored-map churn: `tool/churn.py $R`; write-time load: `tool/load.py $R`
- Reader batches: `tool/draw.py`, `tool/written.py $R`, the briefs `BRIEF*.md`, answers in `readers/`, scores `tool/score.py`
