Read done: 43 of 517

Examined 589 of 589 (SITES.tsv, one line a site), baseline 9b111749abb5.

| ledger says | sites | result |
|---|---|---|
| equivalent | 517 | 471 hold, 43 wrong, 3 undecided |
| gap | 72 | 33 still unguarded, 24 guarded by a present test, 15 cannot be reached or behave the same |

## The wrong ones: 7 findings, one a cause (REPORT.json)

"Wrong" means: with the recorded mutant the program returns, stores, publishes or logs something else on input a home can have. Every site has a script; each
group re-runs with one command, and its control shows no difference.

| finding | sites | cause | no run test fails on |
|---|---|---|---|
| D3-s1-81 | 11 | the reason argues about another mutant than the one recorded | S388, S548 |
| D3-s1-82 | 2 | a store version raised without a migration drops the learned record | S166 |
| D3-s1-83 | 7 | the reason says no caller can pass this; one does | S222, S233, S314, S324 |
| D3-s1-84 | 6 | the reason compared one output, another one changes | S129, S253, S312, S536 |
| D3-s1-85 | 5 | the reason rests on a number premise that does not hold | S255, S293, S294, S485 |
| D3-s1-86 | 5 | only a log line changes | S056, S059, S205, S321, S322 |
| D3-s1-87 | 7 | only a numpy warning is added | S190, S346, S350, S507, S513, S523, S559 |

16 of the 43 are caught by a present test, so there only the ledger row is wrong. 27 are not caught by any test I ran (12 of them change only a log line or a warning).
The ones a home would feel most: S388 (set-up check stops pointing out a wrong sensor), S548 (a burning furnace missing from the wood view), S166 (learned compressor
stops lost at an update), S324 and S314 (heating set-point pass stops or stays put), S255 (wrong savings figure with zone groups).

## How sure

- 18 more rows behave differently but are counted as holding: the row covers several operands, and its own reason says tests catch this one. Each such
  test does fail on it (12 run by this session, S118, S130, S131, S260, S261 and S272 by the one before). Counted the strict way they would make 61 of 517. They are marked "Mixed row" in SITES.tsv.
- Not every test script was run on every surviving mutant. raw/test_runs.log lists what was run; the whole tests/features.py takes more than 28 minutes here,
  so only its matching blocks were run. "No run test fails" is not "no test fails". The five log-only sites were not run; I searched tests/ for their message texts.
- 24 gap rows called guarded: for S007, S010, S052, S053, S152, S161, S211, S219 and S220 the test was read or its call repeated, not run whole.
- The 52 scripts for wrong and undecided sites were all run again by this session, and the notes of the sites that hold were read a second time.
- Undecided: S054 (needs a doubled first forecast stamp and a clock on that exact microsecond), S549 and S550 (need exactly 0.0 s left on a deadline). The
  mutant does differ there; no run reaches it that I could show.

## The unguarded gap rows, by what a home would notice

| a home would notice | sites |
|---|---|
| a missing, incomplete or wrongly priced comparison of plan and result | S004, S008, S009 |
| a monthly receipt that says its split does not add up, exactly at the tolerance | S217, S218 |
| hot-water use learned wrongly, so the tank heats at the wrong hours | S103, S104, S105 |
| a plan that runs the pump more, less or at another level than asked | S018, S155, S242, S243, S249, S251, S252, S363 |
| a heating experiment that ends without a result or is refused more often | S402, S410 |
| one learning interval skipped, or the edge of the irradiance attribute missing | S037, S061, S062 |
| nothing | S006, S012, S157, S245, S246, S247, S263, S400, S412, S422, S528, S562 |

The session before this one looked each gap row up and found no open issue or registered finding that holds one of these (raw/gapreg.tsv). Issues #4717, #4719, #4720 and #4721 hold six gap rows that are guarded now.

Re-run a finding: `HPO_TREE=<checkout of the baseline> python3 dev/audit/rounds/round13/D3/equivalents/run_group.py D3-s1-81`.
