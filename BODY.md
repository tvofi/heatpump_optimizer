Part A's freshness refusal from the approved design of R11-CARRY-TOOLCHAIN (design/r11-carry-toolchain at 19ccdd8060, approved by design-verdict/r11-carry-toolchain at c33c356248), carry 0 of R11-TOOLCHAIN-FRESHNESS (PC-1113-10's first addendum: nothing refused a train or relay launched from a checkout far behind main).

- **One rule.** `toolchain.py behind --bound N` prints `STALE CHECKOUT <head> behind toolchain/stable <ref> by <n> commit(s) touching <SEAT_PATHS>` and exits 1 when the checkout lacks more than N of the promoted ref's seat-path commits; `HPO_ALLOW_STALE_TOOLS` turns it into a NOTICE and exit 0; an absent ref refuses with the init command. `behind` now counts the seat paths top-relative (`:/`), so a `<dir>` below the checkout's root counts the same as the root.
- **The launchers.** `pr_args.sh`'s `pr_tools_fresh` (open_pr, update_pr, train, remerge_main) calls that rule with `--bound 0 --fetch` in place of its own count against origin/main, which every merge moved; `PR_FRESH_PATHS` is retired for `toolchain.py SEAT_PATHS`. A reply it cannot read refuses (`could not judge ...`), never passes.
- **The relay.** `cloud_relay.sh pass` judges its own checkout by the same rule before any arm (`relay_fresh`): stale, it prints one `cloud_relay: RELAY-STALE <why>` line and runs no arm, and a `--loop` goes on to the next pass. `tools_level` checks the relay's update trees out at `origin/toolchain/stable`, the ref the rule reads.
- **Wording.** beatd.py, cloud_relay.sh.md, open_driver_selftest.py and remerge_main_selftest.py name toolchain/stable where they named the old origin/main rule; `tools/ci/selftest_closures.json`'s `train-launcher` step is re-recorded (`python3 tools/ci/selftest_scope.py record --step train-launcher`) because `checkout_fresh` now runs toolchain.py.

Alternatives. (1) Keep the count against origin/main and raise its bound: lost, every merge to main still stales every seat, and a bound picks an arbitrary lag rather than the one promoted ref the design names. (2) Have the relay exit when stale: lost, a `--loop` that exits leaves no relay running until a human restarts it; one RELAY-STALE line per pass is seen by tick_loop's restart and costs nothing. (3) A second freshness reader inside cloud_relay.sh: lost, two rules drift; the relay calls the one in toolchain.py.

## Head

`466d22f48bdaac0af9061c17c9dbcd12799d18cc`, on merge base `004f30d3f57ac9e9c82076b3eeba6d30821c2e62` (origin/main at the time of measurement; `git merge-tree --write-tree origin/main HEAD` clean, so not merged).

## Mutation proof

Each edit applied by hand to the head, the named self-test run, the file restored:

- toolchain.py `if n <= bound:  # mut:bound` -> `if n < bound:`: `python3 -I tools/audit/seat/toolchain.py --self-test` rc 1, `FAIL behind --bound N: n = N passes silently, n = N + 1 refuses`, `FAIL null: a checkout at the ref passes --bound 0`, `FAIL null: a checkout at main, ahead of the ref, passes --bound 0`, `FAIL behind --bound --fetch reads a promotion ...`.
- toolchain.py `(f":/{p}" for p in SEAT_PATHS)  # mut:toprel` -> `(f"{p}" ...)`: rc 1, `FAIL behind from a subdirectory of the checkout counts the seat paths from the top, as from the root: got (0, 2), want (2, 2)`; `50 checks, 1 failed`.
- cloud_relay.sh `if relay_fresh; then  # mut:relayfresh` -> `if true; then`: `bash tools/audit/seat/cloud_relay.sh --self-test` rc 1, `FAIL a promotion of a seat path past the relay's checkout: one RELAY-STALE line naming STALE CHECKOUT, and no arm runs`, `FAIL a stale --loop never exits on it`, `FAIL HPO_ALLOW_STALE_TOOLS=1: the NOTICE is printed and every arm runs`, `FAIL an absent toolchain/stable is RELAY-STALE naming the init command, never a pass`.
- train.sh `# mut:trainfresh` line deleted: `bash tools/audit/seat/train.sh --self-test` rc 2, `train.sh: REFUSE: self-test: the checkout's freshness misjudged: |stale: 0 ran ...|add: 0 ran ...` (the stale launch and `add` run the child instead of refusing).
- pr_args.sh `# mut:stale` line deleted: the pr_args self-test's own mutant arm, `mutant mut:stale (its line deleted): the stale tools still refuse (fail closed), unnamed, by the unreadable arm` (the fall-through arm refuses, so the mutant is caught by the refusal losing its name, not by a pass).

## Null control

Each refusal has its null beside it, green at the head: a checkout at the ref, and one at main ahead of the ref, pass `--bound 0` (toolchain self-test); origin/main ahead under a seat path with no promotion is no refusal for open_pr (pr_args self-test), remerge_main (`null control: origin/main ahead under tools/pr with no promotion is no refusal; the remerge pushes`) and the relay (`null control: main moving past the relay's checkout with no promotion stales nothing; every arm runs`); a promotion only under docs/ is no refusal. The unmodified tree at 004f30d3f5: `pr_tools_fresh` counts `HEAD..origin/main` (`git grep -c 'rev-list --count HEAD..origin/main' 004f30d3f5 -- tools/audit/seat/pr_args.sh` 1, at the head 0), so any merge under the tool directories stales every launcher; `cloud_relay.sh` has no freshness read (`git grep -c relay_fresh 004f30d3f5 -- tools/audit/seat/cloud_relay.sh` 0, at the head 3).

## Figures

- Self-tests at 466d22f48b: `python3 -I tools/audit/seat/toolchain.py --self-test` 50 checks 0 failed; `python3 -I tools/audit/seat/remerge_main_selftest.py` 11 checks 0 failed; `python3 -I tools/audit/seat/open_driver.py --self-test` 114 checks 0 failed; `bash tools/audit/seat/train.sh --self-test` ok; `bash tools/audit/seat/cloud_relay.sh --self-test` 564 checks 0 failed; `bash tools/audit/seat/pr_args.sh --self-test` 299 checks 0 failed.
- `git grep -- '--bound 0' HEAD -- tools/audit/seat/` names 6 files, at 004f30d3f5 none.

## Red checks

none

## Forward-carry

- Carry 1 (items 3a999745): the section 3 freshness sites are built here (pr_args.sh, train.sh, remerge_main.sh, open_pr.sh, cloud_relay.sh, beatd.py's wording). Not built: the `merge_train.py` main mirror (notes dr14-dr18), the prune guard, `tools/audit/seat/merge_pr.sh`'s site, and a beat row for `tools/pr/cancel_superseded.py main`, which is still run by hand. Carry: R11-TOOLCHAIN-FRESHNESS (items 3a999745)
- Part B of the brief, the product and machinery pair of `tools/ci/gate.py status` read by `tools/audit/seat/scorecard.py` and `tools/release/stamp.py`, is not built here: this head is part A alone. Carry: R11-TOOLCHAIN-FRESHNESS
- Carry 2 (items 927492ae, TRAIN-NO-RECARRY-AFTER-RED-FIX): `merges_as_is` in `tools/audit/seat/merge_train.py` is not touched here; not re-measured at this base. Its own failing test (the PR 3329 shape), null controls and single mutant stand. Carry: R11-TOOLCHAIN-FRESHNESS (items 927492ae)
- Carry 3: the no-copies check at merge (the design's evidence row D, a composed pair in the train's self-test repo, merge_train.py) is not measured here, and merge_pr.sh's exit at UNSTABLE is not re-measured. Carry: R11-TOOLCHAIN-FRESHNESS
- Carry 4 (item 51f57968): the three in-process `classify_at` readers of merge_train.py (`classify_cmd`'s legacy word, `pre_approval_refusal`, `rejoin`) and `Train.admit`/`policy_refusal` taking red and wait from the stage-train answer are not built here; merge_train.py is not in this diff. Carry: R11-TOOLCHAIN-FRESHNESS (items 51f57968)

## Friction

- prepr-full-oom: cost: the seat's second full `tools/pr/prepr.sh` run was killed (exit 137) and the session ended; the handoff ran prepr with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` on the orchestrator's instruction, the first full run's ci_predict output standing and CI authoritative (closures-autofix covers the pull request).; `node tools/policy/policy_lint_mutants.mjs`, which that skip leaves out, was run standalone at the head: rc 0, `MUTANTS ok`. Carry: dismissed: environment memory limit, recorded for the orchestrator

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
