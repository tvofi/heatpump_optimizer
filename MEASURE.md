# tick-speed — measurements (cloud seat instr-r11-tick-speed-cloud, 2026-12-06)

Base: origin/main f119b826. Host: cloud container, Linux, GNU bash 5.2.21, git over the agent proxy.
The local seat's scratch (bus.sh.new, orchestrator_tick.py v3) did not travel; both patches were
rebuilt here from RESUME.md's description and re-measured. Evidence files are under `evidence/`.

## 1. bus.sh orphans (bus-tick-speed.patch)

Frozen state: a bare copy of origin's main, handoff/* (584), handoff-body/* (419) and fix/* (59) as of
this run, plus the null-control ref; the merged-PR listing frozen to a file (200 newest merged heads,
read over REST because `gh pr list` is GraphQL and refused in a cloud session) and fed to both copies
through `HPO_BUS_MERGED`. Both copies run `orphans --min-age-h 0` against it (`HPO_BUS_REMOTE`).

| run                                              | unpatched | patched | output                     |
|--------------------------------------------------|----------:|--------:|----------------------------|
| default arms                                     |     181 s |     4 s | identical modulo age column |
| --no-content                                     |      68 s |     2 s | identical modulo age column |
| --no-ancestry --no-content                       |      57 s |     8 s | identical modulo age column |
| --no-body --no-content                           |      84 s |    12 s | identical modulo age column |
| --exclude-topic r11-tick-speed-nullctl --no-content |   70 s |     1 s | identical modulo age column |

Default summary, both: `orphans: 11 stranded, 0 superseded; skipped no-body=176 named=44 ancestor=353
young=0 merged-pr=1`. "Modulo age" = the `N.Nh` column with the runs minutes apart; every other byte
matches (`evidence/eq-*.txt`, `evidence/eqv-*.txt`).

NULL CONTROL: a planted handoff + handoff-body `r11-tick-speed-nullctl` (commit 6a0eb65a, parent main,
committed 3 h before the run, not on main or any fix head) is reported by both copies as
`ORPHAN r11-tick-speed-nullctl 6a0eb65a... 3.0h uncovered=1 repair=opener`, and is dropped by both
under `--exclude-topic`. It was planted only in the scratch frozen copy, never on origin or in
refs/hpo-orphans of a shared checkout.

The local seat measured 2912 s -> 105-113 s on the Mac (live tree, under load); the cloud ratio
(181 s -> 4 s) is the same order. The cloud is faster in absolute terms: one `git fetch` by a local
sha costs 0.35-0.46 s here against the 15-20 s RESUME.md records on the seat Mac.

## 2. Self-tests (null control for "28 bus self-test failures")

| suite                     | unpatched (origin/main) | patched        |
|---------------------------|-------------------------|----------------|
| bus.sh --self-test        | 261 checks, 0 failed    | 261 checks, 0 failed |
| orchestrator_tick --self-test | 424 checks, 0 failed | 436 checks, 0 failed (12 new) |

On Linux/bash 5.2 the unpatched copy has no failures and the patch adds none. RESUME.md's 28 failures
(adopt/dispatch/push-verdict, none in orphans) were seen on the Mac's bash 3.2 copy; whether they also
fail there UNPATCHED is still unsettled -- a bash 3.2 build could not be made in this container. The
Mac seat owes: `bash tools/audit/seat/bus.sh --self-test` on an unpatched origin/main checkout under
/bin/bash 3.2, compare FAIL sets with the patched run.

Mutants (each reverts one patch arm, the new checks must fail):
- fetch skip disabled -> 3 FAIL (`evidence/mutant-tick-noskip.txt`);
- early orphans read ignored -> 1 FAIL (`evidence/mutant-tick-noearly.txt`).
`tests/structure.py`: rc 0 with the patch. vacuous_probe (round note): PASS, 0 production files.

## 3. Full tick

NOT measurable in a cloud session: the tick's PRS read uses `gh pr list --json
mergeStateStatus,reviewDecision,...` and `gh api graphql` (closingIssuesReferences), all GraphQL,
refused here. The last full-tick measurement remains the local seat's: 855 s patched (prs 496 s,
replan 162 s incl. orphans 113 s, state 85 s, plan 41 s, main 11 s, mandate 10 s) against an
unpatched PRS alone of 3512 s and orphans alone of 2912 s.

Projection for the overlap added here (orphans read started at the pass's start, joined by REPLAN):
REPLAN's wall time loses the orphans read whenever the sections before it outlast it, i.e. 855 s
less ~105-113 s = ~745 s. UNMEASURED; the Mac seat owes `scratch/prof.sh` on this patch.
