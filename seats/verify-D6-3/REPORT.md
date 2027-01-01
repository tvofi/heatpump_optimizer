# verify-D6-3

Votes: {'verify': 12, 'weaken': 3}. Counts do not depend on load; V1 ran at load1 1.59 to 3.09, V2 at 0.5 to 1.
V1's thread_factor is printed by the harness (1.08 to 17.58: its check pool is threaded); it bears on no count.

Harness V2 ran on a copy of the baseline without its macOS `._*` files, which crash `enumerate.py d16-writes`.
No git history was read. Evidence lookups were delegated to read-only helpers; every number below is from a run of this seat.

## D6-s7-01: verify, low

- Value: 2
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: work/v1 re-run of claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (own parse/run of the deciding file), plain and --perturb. V3: reading of consumers, seam_rule run.
- V1: 2, perturbed 1
- V2: 2 of 2, perturbed 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Is the grid sentence true at the default plane? regret_oracle.py grid defaults to the price-weather plane, whose 40 cells are all plant 'plain' and do print values; but D0.md step 4 defines the grid as every line of enumerate.py d0-grid, 2400 cells, and 1920 of them (4 of 5 plants) can only print NO-READ. Stands.
  - Are the DHW cells really raced? 7 _CERT_DHW_CELLS, read by the one certifying loop (tests/optimality.py:919). Stands.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.
  - Null control: the finder's rows with verdict true in the same file stay true (V1 output).

## D6-s7-02: verify, low

- Value: 1
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: work/v1 re-run of claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (own parse/run of the deciding file), plain and --perturb. V3: reading of consumers, seam_rule run.
- V1: 1 for the accused unit, perturbed 0 (harness prints 2 and 1; the extra unit needs git history)
- V2: 1 of 1, perturbed 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Could coord.hass be what the sentence means by 'self.hass incl.'? It names the same object for one builder, but the census prints 4 lines, none with self., and omits the self.hass dispatches in _async_update_data, _pipeline, async_simulate and _held_solve.
  - The baseline tree carries no git history, so the harness's history checks fail and print extra units; the accused unit(s) themselves come out contradicted by tree-only checks.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.

## D6-s7-03: verify, low

- Value: 1
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: work/v1 re-run of claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (own parse/run of the deciding file), plain and --perturb. V3: reading of consumers, seam_rule run.
- V1: 1, perturbed 0
- V2: 1 of 1, perturbed 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Could 'not gain' mean only the 20% bar? proposal-triage.md has two bars, a 10% gain to stay and over 20% to add, and says 'exempt from the 20% bar only'; D11.md's blanket 'not gain' drops the first.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.
  - Null control: the finder's rows with verdict true in the same file stay true (V1 output).

## D6-s7-04: verify, low

- Value: 2
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: claimcheck.py and its --fix-unit arm. V2: v2_sentences.py and v2_ua.py (ThermalParameters evaluated at three ratios). V3: reading, seam_rule run.
- V1: 2, perturbed 1
- V2: 2 of 2: wood_share defined only in valve_store.py; effective UA 0.1150 / 0.1500 / 0.1850 kW/C at ratio 0.5 / 1.0 / 1.5 against (U+L) 0.15 at each
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Is 'below effective UA' right at any ratio other than 1? Only above 1; at 0.5 (U+L) is above it. Null control: ratio 1 gives no difference.
  - Does thermal_model.py re-export wood_share? No occurrence.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.

## D6-s7-05: verify, low

- Value: 1
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: work/v1 re-run of claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (own parse/run of the deciding file), plain and --perturb. V3: reading of consumers, seam_rule run.
- V1: 1 for the accused unit, perturbed 0 (harness prints 5 and 4: 3 extra need git history, 1 is a crash on macOS ._*.py files in the baseline tree)
- V2: 1 of 1: 11 services.async_call refs, 10 census lines; coordinator.py:4574 (weather.get_forecasts) missing; perturbed 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Does the omission hide an actuator? No: the one call left out only reads. The sentence is literally false, its consequence close to nil, at the floor of low.
  - enumerate.py crashes on the baseline tree's AppleDouble ._*.py files; measured on a copy without them.
  - The baseline tree carries no git history, so the harness's history checks fail and print extra units; the accused unit(s) themselves come out contradicted by tree-only checks.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.

## D6-s7-06: weaken, low

- Value: 1
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: work/v1 re-run of claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (own parse/run of the deciding file), plain and --perturb. V3: reading of consumers, seam_rule run.
- V1: 1 for the accused unit, perturbed 0 (harness prints 2 and 1; the extra unit needs git history)
- V2: 1 of 1: 4 boxes (B1, B2, B3, B12) hold D5 and D6 seats together and no text in audit-find.js orders them; perturbed 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Is the sentence a claim at all? 'you own truth, run before D5's comment pass' is an instruction on ordering. What is measured is an unimplemented instruction, not a false statement of fact. Weaken: low stays the lowest severity, the finding should read 'an ordering rule nothing enforces'.
  - The baseline tree carries no git history, so the harness's history checks fail and print extra units; the accused unit(s) themselves come out contradicted by tree-only checks.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.

## D6-s7-07: verify, low

- Value: 1
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: work/v1 re-run of claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (own parse/run of the deciding file), plain and --perturb. V3: reading of consumers, seam_rule run.
- V1: 1, perturbed 0
- V2: 1 of 1: 'first hour' (and 'first 60', 'first few hours') in 0 of 16 reader files; perturbed 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Is there a near equivalent? README.md:487 has 'The first days' naming Prediction Accuracy and Input Problem. It is not a first-hour list and the brief does not name it, so the check has no object.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.
  - Null control: the finder's rows with verdict true in the same file stay true (V1 output).

## D6-s7-08: verify, low

- Value: 2
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: work/v1 re-run of claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (own parse/run of the deciding file), plain and --perturb. V3: reading of consumers, seam_rule run.
- V1: 2 for the accused units, perturbed 1 (harness prints 3 and 2; the extra unit needs git history)
- V2: 2 of 2, perturbed 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - B5 half: D9.md's Retained bytes names ru_maxrss and the owner's quote names rss_peak_mb, so the memory half is arguable; it gives no rss_attrib_mb. B1 (solver CPU per cycle) is in none of the 7 metric names, which alone falsifies 'each cost centre is a metric D9.md defines'.
  - Could '(D9.md, Traps)' cite only the BLAS half? Possible reading, but one-core pinning is then stated nowhere in D9.md, COMMON.md or dev/audit/README.md.
  - The baseline tree carries no git history, so the harness's history checks fail and print extra units; the accused unit(s) themselves come out contradicted by tree-only checks.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.

## D6-s7-09: verify, low

- Value: 2
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: work/v1 re-run of claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (own parse/run of the deciding file), plain and --perturb. V3: reading of consumers, seam_rule run.
- V1: 2, perturbed 1
- V2: 2 of 2: 0 scripts in tools/pr or tools/policy name a D12 matrix; highest step 18 against 'steps 1 to 17'; perturbed 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Was step 18 left out on purpose for outside reviewers? Nothing in the file says so, and 'unchanged' suggests the whole list; not provable from the tree.
  - The finder's cause cites commits; not checked, history is outside this seat's measurement.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.
  - Null control: the finder's rows with verdict true in the same file stay true (V1 output).

## D6-s7-10: weaken, low

- Value: 1
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: work/v1 re-run of claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (own parse/run of the deciding file), plain and --perturb. V3: reading of consumers, seam_rule run.
- V1: 1, perturbed 0
- V2: 1 of 1: dev/audit/README.md names 'the over-20% improvement exemption' and points to its files, stating no term; the text is in ratchet-budgets.md; perturbed 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Does a reader who follows the sentence reach the rule? Yes, in two hops (README.md names the exemption and ratchet-budgets.md). The pointer is indirect, not dead, so the harm is less than the title says.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.
  - Null control: the finder's rows with verdict true in the same file stay true (V1 output).

## D6-s7-11: verify, low

- Value: 2
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: work/v1 re-run of claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (own parse/run of the deciding file), plain and --perturb. V3: reading of consumers, seam_rule run.
- V1: 2, perturbed 1
- V2: 2 of 2: no model tier or queue class in queue_pre_flight.py; 0 mentions of C8 in dispatch() and review_gate(), 2 of C4; perturbed 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Does dispatch refuse on readiness under another name? Yes: review_gate() runs classify --stage review and can refuse. That is the review stage; the C8 rule is the verdict stage in post_verdict.
  - orchestrator.md:85 says this seat is retired into beat rows, so fewer seats read it; that lowers the reach, not the truth.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.

## D6-s7-12: verify, low

- Value: 3
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (merge_fastpath.file_class called, preflight.sh run with empty stdin), plain and --perturb. V3: reading, seam_rule run.
- V1: 3, perturbed 2
- V2: 3 of 3: policy files have train class None (budget and claim files serial); merge_pr.sh has no --merge option; preflight.sh on empty stdin prints 2 lines, rc 0; perturbed 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Policy heads do stop without a mandate: the train posts an approval only under --mandate. The sentence is false for the mandated case, which is the one the code describes ('a policy head batches like any other').
  - 'merge_pr.sh --merge' may loosely name the gh flag the script passes; as an invocation it does not exist.
  - orchestrator.md:85 says this seat is retired into beat rows, which lowers the reach.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.

## D6-s7-13: verify, low

- Value: 1
- Metric: named sentences of the file that the deciding code, run or parsed in the tree, contradicts
- Method: V1: work/v1 re-run of claimcheck.py and its --fix-unit arm. V2: v2_sentences.py (own parse/run of the deciding file), plain and --perturb. V3: reading of consumers, seam_rule run.
- V1: 1, perturbed 0
- V2: 1 of 1: 45 findings of 3 seats give 3 verifiers through audit-verify.js's own shardsFor at SHARD_SIZE 15; with the size raised, 1
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file.
- Attacks:
  - Is the sentence true per shard? No, it says 'your dimension's one verifier'. CLAUDE.md's index row says the same. Null control: 45 findings under a size of 10^6 give one verifier.
  - The finder's perturbation drops the sentence, so the count falls by construction whatever the truth is; my perturbation repairs the deciding side instead and my count fell to 0.

## D6-s7-14: weaken, low

- Value: 78
- Metric: units of the plan file among the finder's 144 that tree-only evidence contradicts (finder's history-free checks, or my own sentence-to-tree rules)
- Method: v2_plan.py: part A re-runs the finder's history-free checks; part B applies own rules; part C counts distinct truths. --perturb empties the tree side.
- V1: 144 NOT reproduced: without git history the harness prints 1357 (1279 mismatches), perturbed 1356. Of the 144, 75 have checks needing no history; all 75 are confirmed
- V2: 35 units by 15 rules of my own, 30 of them in the finder's list; 78 of the 144 confirmed by either method; rules with the tree side emptied: 0
- Reach: Developer-only: the sentence misdirects a seat that follows this brief; a Home Assistant household never meets it (no production code reads the file).
- Class: I5
- Seam rule: Partly: run, it prints this file's sentences, but it greps the finder's own recorded verdicts (checks.jsonl), so it cannot find a new or unlisted seam in another file. It also needs a git repository to print 144.
- Attacks:
  - 66 of the 144 rest on git history, which this seat may not compare with; I asked whether the harness may read it and had no answer. They are unmeasured, not refuted.
  - The count holds repeats: 134 distinct stated truths, e.g. the same sentence at L516 to L519 counted 4 times, the handover cap about 8.
  - The list is not consistent: '34 items' is false at L177, L1067 and L1069 but true in the ledger at L508, L620 and L623.
  - Much of it is dated record ('row written before the merge'); the file freezes its table, yet line 151 calls it 'the truth', so stale status words do mislead.
  - The perturbation of the finder drops a sentence; true by construction.

## D6-s7-15: verify, low

- Value: 3
- Metric: D15.md replay commands on the synthetic bundle that end in a traceback (V1); store-bearing replay arms that crash (V2)
- Method: V1: replay_bundle.py plain and --fix. V2: v2_replay.py, three arms on a 6 h window. V3: reading of both callers, seam_rule run.
- V1: 3 of 5 commands crash, with --fix 0
- V2: 1 of 1 store-bearing replay crashes (AttributeError on add_done_callback); null control, same bundle with its stores emptied: 0; one line repaired in a throwaway copy: 0
- Reach: Developer instrument only: D15 seats running tools/replay/debug_replay.py --bundle. Not reachable in Home Assistant.
- Class: I4 (nearest: the harness's task double and debug_replay.py's own one disagree); the finder gave 'new'
- Seam rule: Yes with noise: run, it prints 4 lines, the faulty one (debug_replay.py:164) and 3 in tests/ that are not this path; it does not name install_replay.py, which calls the same function.
- Attacks:
  - Is it only the synthetic bundle? The swap turns on whenever stores are present, whatever the bundle; no real bundle was replayed here.
  - Is the fault in production? No: entry_tasks.py:55 rightly expects a task, as real Home Assistant returns one; the instrument's double returns None.
  - install_replay.py:323 calls the same swap; by reading it is exposed too, not run.
  - Severity: steps 5 and 8 of D15 cannot run on a store-bearing bundle; the failure is loud and no household meets it.

## Ledger sample: seat D6-s7, 30 of 2123 rows with verdict true (random.Random(13))

Miss rate: **4 of 30 false or stale (13 %)**, against the tree as it stands. Rows, drawn by `ledger_sample.py`:

| draw | unit | line | why |
|---|---|---|---|
| 4 | plan-2026-09-open-issues.md#3b21c4ebeb | L539 | 'the identity is the owner's step': CLAUDE.md (Identity, 0011) has hpo-author and hpo-approver in use; the finder marks its sibling at L535 stale for the same reason |
| 5 | plan-2026-09-open-issues.md#0e59897835 | L116 | #1655 'Stays open; F1.7's PR closes it': wave-r9-groups.json has R9-F1.7 at stage done, merged as #1788 |
| 14 | roles/standing-dispatch.md#d48d5f1a6b | L3 | 'Standing seat ... haiku low': orchestrator.md:85 says it is retired into beat rows; the check never tests the model |
| 17 | plan-2026-09-open-issues.md#2452a54111 | L115 | #1777 'scheduled, startable now': R9-F7.5 is done, merged as #1781 and the issue closed |

Supported by the tree: draws 8, 9, 12, 15, 18, 22 (6).
Not decidable here, they state what a past commit or pull request held: draws 1, 2, 3, 6, 7, 10, 11, 13, 16, 19, 20, 21, 23 to 30 (20).
So 4 of the 10 rows this seat could decide are false or stale; 4 of 30 is a lower bound.
Of those 20, draw 19's recorded check does not test its claim ('never by raising the cap').

## Leads (not findings)

- The four rows above.
- '34 items' is also at L508, L620 and L623 of the plan file, rowed true.
- CLAUDE.md's index row for verifier.md repeats 'the one verifier per dimension'.
- CLAUDE.md lists standing-merge.md and standing-dispatch.md as live; orchestrator.md:85 calls them retired.
