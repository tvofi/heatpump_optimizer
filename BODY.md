Settles the five R11-CARRY-FIXER-CONTRACT carries in `dev/governance/roles/fixer.md`, the cloud fixer brief (`tools/audit/seat/cloud_dispatch.py`) and mutant_run's docs. **Policy:** `fixer.md` is policy, so this merges only on the owner's approving review or under a mandate in force (CLAUDE.md). No budget is raised: `fixer.md` stays under its `policy_budgets.json` caps (`node tools/policy/policy_lint.mjs --budgets`).

What changes, per carry:

- **Carry 0, class-open domain (steps 8 and 18).** Step 8: a predicate the diff adds or changes (guard, classifier, allow-list, scrub) also has its input domain enumerated, because `fix-review.md` step 6 blocks on "a predicate's unguarded domain". The domain is a generated corpus run at the head, with its size in `## Figures`. This absorbs step 2's text-shape spelling-corpus sentence, whose axes it keeps. Step 18: a `class-open` verdict's domain probe is no longer kept in scratch. The repair lands it for step 8's rule. The carry says to build (b) only if its demonstration holds, and it holds (below), so both (a) and (b) are built. The carry's after-merge control, re-measuring the 7-day class-open share two release cycles on, stays in this group's roster brief, where it already stands.
- **Carry 1, mutant_run docs.** `mutant_run.py`'s DIFF MODE docstring and `instruments/mutant_run.py.md` now say that an equivalent `custom_components/` survivor owes a `survivor_triage` record. An equivalent survivor anywhere else is answered under `## Unpinned sites` (fixer.md step 2), because `tests/mutation_table.py`'s `_TRIAGE_KEY` admits no other prefix.
- **Carry 2, the cap residue (step 2).** The mutant step draws only the first 40 mutants, and `CMP_BOUND` moves only the first comparison on a line. Step 2 now says to mutate the rest by hand, with the enumerator `mutant_run.py --diff <base>...HEAD --list`.
- **Carry 3, step 17 against step 14.** The architect-note bullet now reads: a departure is raised, not made; a departure that step 14 forces is made, then raised.
- **Carry 4, step 6 DIRTY arm against the brief.** The fixer brief now reads: merge origin/main only when merge-tree reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6). The reason is that the merge drivers in a seat's clone resolve merges that GitHub's driverless merge cannot. fixer.md is unchanged on this step.

How the payment was found: the additions cost 45 words over a cap with 1 word of headroom. Each cut sentence was checked for a second home in text a fixer already loads:
1. Step 2's spelling corpus moved into step 8, where it is generalised.
2. Step 2's `git archive` sentence is kept in `instruments/mutant_run.py.md` ("`recorded_at` check would fail in a copy"), and step 2 keeps the action (`MUTANT_IN_PLACE=1` for a checkout).
3. Step 3's sliding-window sentence is kept in `writing-for-agents.md`, which `role_pack.py render fixer` loads ("A measurement names its instrument ... never the figure it prints").
4. Step 11's #546 aside was motivation only. The rule "Say where a check encodes a design choice" stays.
5. "Derive the split at your merge base." duplicated the next paragraph's "Let `python3 tests/structure.py` name what moved at your merge base".

Alternatives considered:
- A budget raise. Not taken, because a payment existed.
- Putting the domain rule in step 2 beside the old spelling corpus. Not taken, because the carry and `fix-review.md` step 6 key it to step 8's class enumeration.
- Narrowing fixer.md step 6 to the brief's rule. Not taken, because the driver demonstration below shows the brief's rule alone misses a head that GitHub's merge cannot merge.

## Approval

Owed, not given: `dev/governance/roles/fixer.md` is policy, so this merges on the owner's approving review at its head, or under a mandate in force (CLAUDE.md, decision 0009 step 6). It raises no budget, so `budget-raise-gate` (0013) is not engaged.

## Head

1b5053a7c8d6616279df748bcf3b753238940c87, measured at origin/main 9ad238f10823b13f1b240be891499732e53b0713 (also the merge base), 2026-12-02T04:08Z.

## Mutation proof

- **Brief DIRTY arm.** I restored the old brief sentence in `cloud_dispatch.py`, leaving the check in place. `python3 tools/audit/seat/cloud_dispatch.py --self-test` then printed `FAIL the fixer hands off at its first clean prepr.sh head and re-merges main only on a merge-tree conflict` and `188 checks, 1 failed`. With the sentence back: `188 checks, 0 failed`.
- **Domain rule (carry 0 demonstration, replay).** `python3 dev/audit/harnesses/classify_busy_domain.py --rev 44e0b74b55080d829f199410c2e4861850cd7d99`, at the head blocked by verdict 4ca43a35a5 (#3499 round 3), prints `SEAM` for `frozenset()`, `dict()` and `{}`. These are the verdict's three survivors. It also prints `str()`, `bytes()` and `bytearray()` from the generated arm, which the reviewer's plant never tried. Result: `RESULT seams=12` of `corpus=34`, `false=0`. At the repaired head 3785b0d097bc22410f42eae7ba3129c5fece1c61 it prints `RESULT seams=0`, `false=0`. So the generated corpus would have returned the blocked seams before the review, and also three that a fourth round would have found.
- **Diff mutants.** `python3 tools/audit/seat/mutant_run.py --diff 9ad238f108...HEAD --cmd "python3 tools/audit/seat/cloud_dispatch.py --self-test"` drew 4 mutants: 1 killed (`cloud_dispatch.py:323 STMT_DEL`) and 3 survived (below).

## Unpinned sites

- `tools/audit/seat/cloud_dispatch.py:1532 CMP_BOUND` (`0 <=` to `0 <`) and `CONST_SWAP` (`0` to `1`): equivalent. `fx.find(...)` of a sentence in the middle of the prompt is either -1 or an index far above 1, because the prompt opens with the seat line. The shape is unchanged from main; this diff changed only the quoted string. This is a tools/ site, so it is answered here, not in `survivor_triage` (carry 1).
- `tools/audit/seat/cloud_dispatch.py:1529 STMT_DEL`: deleting the whole `check(...)` statement removes the pin itself, and no self-test meta-checks its own check list. The pin's kill is shown by the brief-text mutation above.

## Null control

Each contradiction, quoted at the merge base 9ad238f108. None of the carries is dismissed, because no pair of texts already agreed:
- Carry 0. `fix-review.md` step 6: "a site or a predicate's unguarded domain". Against that, `git show 9ad238f108:dev/governance/roles/fixer.md | grep -c -i domain` printed `0`. Step 18: "a one-off probe, or a reviewer's driver, stays in scratch or evidence". After this PR, the grep prints matches in steps 8 and 18. The harness's reading arm (`busy`, `self.busy`, `gate_busy(h)`, `busy=h.busy`) is its own null control: `false=0` at both revs, so a predicate that flagged everything would read `false=4`.
- Carry 1. `mutant_run.py` said "an equivalent one still needs a survivor_triage record". The `.md` said "an equivalent one still owes a `survivor_triage` record". `_TRIAGE_KEY.match('tools/audit/seat/x.py:f STMT_DEL deadbeef')` returns `False`; the `custom_components/heatpump_optimizer/` key returns `True`.
- Carry 2. Step 2 said "it draws only the first 40 mutants of added `.py` lines" and named no residue. `prepr.sh` passes `--max-mutants "${MUTANT_MAX:-40}"`. `mutant_run.py`'s `CMP_BOUND` reads "the first of < <= > >= moves one step". At this head, `--list` prints 4 mutants, under the cap.
- Carry 3. Step 17: "a departure is raised, not made". Step 14: "never to add it and note the risk".
- Carry 4. fixer.md step 6: "only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head is `DIRTY`". The brief said "only when `git merge-tree --write-tree origin/main HEAD` reports a conflict". Driver demonstration: two commits off 9ad238f108 each appended a different note line to `tests/golden/claimed_drift.txt`. `git merge-tree --write-tree` returned rc=1 in a `--shared` clone with no `merge.*` config (driverless, as on GitHub) and rc=0 (`MERGE-CLAIM: resolved`) in the seat's clone. One part of the carry did not reproduce: that `body_push.sh`'s predictor refuses such a head. `tools/pr/ci_predict.py` holds no `DIRTY`, `mergeable` or `merge-tree` test, so the brief names the pull request's state, not the predictor.

## Figures

- fixer.md lines and words against caps: `node tools/policy/policy_lint.mjs --budgets` (row `dev/governance/roles/fixer.md`)
- domain probe at the blocked and repaired heads: `python3 dev/audit/harnesses/classify_busy_domain.py --rev 44e0b74b55080d829f199410c2e4861850cd7d99` and `--rev 3785b0d097bc22410f42eae7ba3129c5fece1c61` (corpus 34, seams 12 / 0, false 0 / 0)
- dispatch self-test: `python3 tools/audit/seat/cloud_dispatch.py --self-test`
- diff mutants: `python3 tools/audit/seat/mutant_run.py --diff 9ad238f108...HEAD --list` (4, under the 40 cap)
- gate scope: `python3 tests/closure.py select --diff 9ad238f108 --workdir "$D"` printed `MODE: SCOPED -- 2 script(s) run`. Its runs, `tests/doc_claims.py` and `tests/entities.py`, both pass. `python3 tests/structure.py` passes.
- predictor: `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` predicted one closures red (INERT READS for the new harness), repaired by `--apply-inert` in the second commit; it now predicts none.

## Red checks

none

## Forward-carry

none

## Friction

none
