Fix review: merge 90939dd0922f6ba5515c8f9c0aa18dfbed133a51

bus-nonce: rev4031-1796253068
pending-ci: gate

## Evidence

- Round: first (packet: `Review scope: full (first round: no --reviewed-head)`). Roles drift since merge base: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Head: PR head SHA read from the API is 90939dd0922f6ba5515c8f9c0aa18dfbed133a51, and that's what I measured. The body records it as an automatic main merge over `aec299d` with no resolution. Three-dot diff: 4 files (`CLAUDE.md`, decision 0011, `RULINGS.md`, `delivery/4031.md`), +25/-7, no `custom_components/`, no `tests/`, no tool code.
- Merge with main: `git merge-tree --write-tree origin/main <head>` rc=0, no conflict (`ev/merge-tree.txt`).
- Step 5: `VERSION`, the manifest version, `RELEASE_NOTES.md` and `tests/golden` are untouched (three-dot diff over them is empty). Step 4: no claim file or golden fixture moves.
- Step 1 (mutation): nothing executes the added sentences, so there is no production line to mutate, which matches the body's n/a. The only instrument the diff moves is `policy_lint.mjs --budgets` (`CLAUDE.md` per-file cap), and I treat that as step 14.
- Step 14 / null control, re-derived at base 7c9ffb6 (`ev/null-control.txt`): unmodified `CLAUDE.md` reads 3616 against cap 3616. With the two added clauses and no payment it reads 3650, over the cap. At the head it reads 3610, under. Without the payments the movement goes away, so the three cuts are what brings the file under the cap and the drop is earned. Each cut restates text present elsewhere at the head: decision 0011 lines 1/50 "The retired account makes no GitHub write"; `orchestrator.md` line 183 "a fallback chain rather than a menu". No policy or structure budget file is changed.
- Figures re-derived at the head (`ev/budgets-head.txt`, `ev/checks-head.txt`): CLAUDE.md ~3610 cap 3616; always-loaded ~3610 (3349+500); corpus ~72257 (72206+500); role fixer ~6289, record ~7236, policy ~10015, all matching the body. `ALL 2851 ENTITY CHECKS PASSED`; `STRUCTURE RATCHET PASSED`; `TOTAL: 0 error(s) across 58 policy file(s)`; `RULES-SYNC ok`; `brief_lint.mjs` exit 0. `closure.py select` prints `MODE: SCOPED -- 1 script(s) run, 37 scoped out` at this head. The body's 36 was measured before the main merge, which explains the gap.
- Step 6 (class): enumerated other policy statements of the DX0 routing and authorship rules (`git grep` for owner-direct, advisory, `DX0`, `security-and-privacy` over `dev/governance`, `.claude/skills`, `tools/audit/briefs`, `CLAUDE.md`). Found `DX0.md:13-14` and `COMMON.md:32`, both dispositioned below. No other authorship-rule statement names an exception route.
- Steps 2/3/9: this is a policy PR with no finder's harness (packet: `Finder's harness: none named`). Step 16 is n/a: there's no actuator path.
- carry_audit at head (packet): `CARRY-AUDIT: 0 finding item(s)`.
- Red checks: `governance / policy-docs`, which the body answers as inherited, is `success` at this head. `tests / nightly-status` is red but outside the `owed-reds` set, so it is owed nothing. One `gate` check-run (id 143866712978) failed with `FAIL run(s) [46985103473] at this head are still being judged; their gate decides`, which is interim, and classify decides. CI state: see the `pending-ci` line or the last classify line.

## Findings

- Note: figure: the body's pre-payment figure "CLAUDE.md ~3659" does not reproduce. Adding the two clauses unpaid to the base file reads 3650. The direction (over cap 3616) and the conclusion hold. Carry: dismissed: the pre-payment draft is not in the tree and the over-cap direction is reproduced
- Note: class: `DX0.md:13-14` ("none enters a tree, ref, issue, body, comment, verdict, register, carry, roster line or commit") and `COMMON.md:32` ("written nowhere") are not amended by this diff. Both bind the audit stage's evidence (finders, judge's owner report). The new exception covers a fix the owner has decided to make, at a later stage, and only in the advisory's separate private fork, not origin. So I read no contradiction at this head. Carry: dismissed: the two seams bind audit evidence, not the owner-decided fix the ruling routes
- Last classify line: `WAIT 90939dd0922f6ba5515c8f9c0aa18dfbed133a51 pending: gate red: none` (rc=3, polled 23:16-23:46Z).
