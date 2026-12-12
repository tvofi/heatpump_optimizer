Fix review: merge 7f5de75d71dff07bf419524f01edbf5227873048

bus-nonce: 21f3b855f4c77f77a62ac11b685adc72
pending-ci: gate

Round 2 (later round over the reviewed head cd4d0b5eb125f4e3d354bbfeabe00fa73c6b63fc; scope delta, per the packet's `## Review scope`).

## Evidence

- RESULT head: PR head read by REST is 7f5de75d71dff07bf419524f01edbf5227873048, the head the body names and the head measured here (ev/HEAD.txt).
- RESULT delta: cd4d0b5eb1..7f5de75d71 holds two branch-only commits: 7d1bf5975d `ci: re-record closures` (github-actions[bot], the closures autofix) and 7f5de75d71, a merge of origin/main dc0facbae7. `review_carry.py` prints FRESH-REVIEW because tests/closures.json is not the reviewed head merged onto main (ev/review_carry.txt). Against the reviewed head's own diff, .github/workflows/tests.yml, tests/replay.py, tests/replay_cost_draws.tsv and dev/programme/delivery/4245.md have identical patch-ids; the PR's own diff (three-dot over dc0facbae7) adds only tests/closures.json, three `seconds` timings (harness_headers.py, optimality.py, stress.py) the bot's re-record measured (ev/delta.txt). No rc value and no closure membership moves in the PR's own diff; the da/fi/nb translation entries the bot added are main's at dc0facbae7. The timings are the instrument's recording, not a figure the body leans on, so step 14 has nothing to earn.
- RESULT production delta: the only custom_components/ change between the heads is main's #4148 (`_zone_setpoints` lower = upper), arriving by the merge, not this PR's diff. This PR's reviewed functionality is the replay cost budget and the replay job's cap, which `tests / replay` exercises at this head in CI, so the delta does not widen the review.
- RESULT previous findings: the previous verdict blocked nothing; its two Findings (softplus plateau cost residual; level_shift_offenders escape follow-up) are unchanged by the delta and keep their dispositions.
- RESULT re-derivation at the head: `derive_cost_classes(cost_draws(), 'owner-2026-10-30-away.json')[2]` reads {'cpu_ratio': 802.1454, 'loop_cpu_ratio': 0.2275}, the body's figure; `controls()` failing list [] (ev/rederive_head.txt).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt). The PR's own diff writes no production line, so step 1's mutants of the previous round (eight, all killed, over unchanged files) stand.
- RESULT structure: `tests/structure.py` STRUCTURE RATCHET PASSED at the head (ev/structure.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 7f5de75d71` exits 0; the head's merge base is origin/main's tip dc0facbae7.
- RESULT step 5: VERSION, the manifest, RELEASE_NOTES.md and both claim files are not in the PR's own diff.
- RESULT CI (step 11): `merge_train.py classify 7f5de75d71 --pr 4245` printed `WAIT 7f5de75d71dff07bf419524f01edbf5227873048 pending: gate red: none` on every poll from 14:14Z to 14:46Z (ev/classify.txt); the check-runs API then reads `gate` completed failure (the interim gate before its run's jobs conclude) with `pr-contract / pr-contract` still queued, every other check concluded. No owed red has concluded at this head, so the verdict carries `pending-ci: gate` for the relay. The body's `## Red checks` answers the `tests / closures` red at cd4d0b5e as UNDER-SCOPED repaired by the closures autofix (ci-autofix.md), which is the trigger answered. `review_packet.py`'s `head-ready` refusal is its GraphQL read of the live head being refused in this environment (HTTP 403); the head was read by REST instead.
- RESULT figures not re-derived this round: the box bisect batches and `peak_cost_batch` timeit figures, as in round 1; they enter no committed number.

## Findings

- Residual: the softplus descent hinge's plateau cost (`tariff.threshold_excess` under `_smooth_topk_sum`), the 1.14x of this raise, carried over unchanged from round 1. Carry: dismissed: the PR body's Residual holds it with its control, and its routing waits on the orchestrator ruling that body names; no live roster group owns the solver seam
- Follow-up: `level_shift_offenders` does not grade a flat-budget fixture, carried over unchanged from round 1. Carry: dismissed: owed to the round's RCA seat by defect-root-cause.md step 2, as the body records
- Note: body: `## Red checks` lists owed-reds as `tests / mutation`, `tests / typing`, `validate / validate-hacs`, while `merge_train.py owed-reds` prints 22 contexts; its conclusion (`tests / replay` is not owed) holds. Carry: dismissed: paperwork, the conclusion stands
