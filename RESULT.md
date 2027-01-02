Fix review: merge 6b675afc88c9574db2404ba49ac32f318d23734f
Docs: the release note and the body owe two text corrections (F4, F5 below); neither needs a new head.

- Head 6b675afc88, base 4989674191b; merges without a conflict with main at 33fe6194ce. Krona homes: 14 of 14 of my own houses plan the same at both ends, bit for bit.
- Early findings settled, each by my own run or reading: F1 (blocking, a rollback moved a weight typed since) and F2 at d6a6c90442, F3 (docs) at 5c0be48e77.
- F4, note, open: in yen and forint a weight turned up to 8, 10 or 20 also becomes 5; the release note and the body name only a weight turned down.
- F5, note, open: "no euro house is more than 0.010 K h a day further under its floor" holds for the 33 houses measured; one of mine (two floors, level steps, hot water) goes from 0.000 to 0.025.
- Colder or dearer than the design: none found beyond the solver's tolerance. Finder's harness, base to head: cost at a tenth of the money 1.09..1.87 to 0.98..1.05, added breach at 20 times 0.350 to 0.000 K h, clamped starts -20/+15 to +3/+4.
- Designer's 50 houses at the head: median cost 1.000 in all four currencies, most added breach under 0.03 K h (design 0.073). capacity_tariff_15min buys 7 % (euro) and 20 % (Danish krone) more, above the design's highest 1.006 and 1.047, but its whole objective is lower than in krona (72.77, 73.26, 73.52): heat left at the end. Whole objective where I compared it: -1.5 to +1.4 %; the design states -1.1 to +1.5 %.
- Currency table: all 29 rates equal the ECB's list of 15 December 2026.
- Mutants: 15 of my own, all killed; mutation_table.py --scope changed: 8 of 8 killed, 0 unpinned sites.
- Structure ratchet passes with no raise. No golden, claim, VERSION or RELEASE_NOTES change.
- Scoped gate, 43 scripts: every one passed except those named in the next three lines. features, arch_score, boost_drift_replay, optimality, env_drift --all, backtest, edge, validate and some short ones ran at 5c0be48e77, finite_boundary at 28f623414d; after those only docs and the place of one test section changed. The rest ran at the head.
- card.mjs was red at both ends for want of a module in the interpreter it called; with the right one it passes at the head.
- Not finished at the end of my time, for load: features_plan.py, features_model.py, features_surface.py. Of the first two I ran the #5184 sections by themselves at 28f623414d: every check of them passed, and mutants turned them red. The third changes by one line of set-up; it had 1030 checks ok and 1 red when stopped: the bare-template rule's 0.2 s limit (CodeQL #74), right answers in 0.53 and 0.73 s on a machine at load above 60, in code this diff does not touch. The fixer reports all three green, and no production line changed after it ran them; CI must show them green before the merge.
- Not run by me: stress.py and harness_headers.py (they measure the machine, which was overloaded) and typing_ruler.py (no pinned typing tools there). The fixer reports the first two green; CI decides all three. golden.py is replaced by env_drift --all in this mode.
- Before a pull request: the fixer's body says two questions of the design review have no answer from the owner on record (may the update restate a weight; is the exchange rate the yardstick). This verdict covers the code as built and answers neither.
