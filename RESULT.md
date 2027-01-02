INCOMPLETE

Looked at 75133833ceb49e8eefe526025ab5723472bdf314 whole. The branch is now at bbb2e9ca3c84d99cba4f392d061e64f53918ae99: one comment in tests/stress.py more, read, no fault in it. No blocking finding is open. The fixer has not frozen a head.

Settled
- The two dropped heating days: closed. With each descent stopping later (heat_evals.py) the rows that came back move 3.07x (zone groups) and 3.89x (wood tank) in evaluations, their kinds about 2.3x and 2.2x in time, over 1.414x. Once on main, taking a row out is a raise to budget_raise_gate.
- The 216: honest. Recorded sums 3372.7 to 3589.0; the four rows that came back are 225 and took 4.9 s of solve CPU here, the fixer says about 6. Against the base the sweep grows 2612.9 to 3589.0, 37 %: the 25 new rows take 22.8 of 80.3 s of solve CPU.
- All five blocking findings are closed by my own runs, FOUND.tsv.
- Finders' harnesses at both ends: combi rows missed 36 at the base, 0 at 50a33d7c0bf; shape_2x samples and flags zones, valve hold and wood coil 0 at the base, 3, 1 and 2 at 5a72a6300d3; family_cpu_2x fires nothing for tariff, pv and cycle at the base, the kind and every scenario at 5a72a6300d3, and nothing at 1x.
- Mutants at 75133833ceb, 15 lines broken one at a time (mutants.py): 10 red, unbroken 0 red.
- No product file, VERSION, claim file or workflow changes; the structure ratchet passes; h7_memory_gate.py prints the 80 its header states.

Notes, not blocking
- Body, Seconds added and Null control: runs of 67 to 69 scenarios; the head has 80. Give those of the frozen head, and 2612.9 to 3589.0. The quick table still names the 6 h rows that went.
- tests/stress.py, the two timing_check calls behind judge_kind_time and judge_solve_cpu: with True in place of `not _slow_kinds` or `not _slow_solves` every self-check stays green. The other three quiet mutants: the budget filter in _walked, work_budget not handed to the solve, the two shoulder rows out.
- summer/1z/space/valve goes red against its recorded ratio on an unchanged tree on one server (5.0x against 4.6x; 110 ms at base and head). Row and rule are the base's own.
- Eight kinds have no heating day solved whole; the new comment names them, the body only the small tanks.

Left before a verdict
- Null control at the head's 80 rows: not finished after 50 minutes, no output yet.
- For comparison at 5a72a6300d3 (69 rows): 154 of 155, the one red is the recorded ratio above, whole sweep 1.026x.
- tests/closures.json does not list tools/audit/enumerate.py for tests/stress.py, which now runs it: a recording is owed.
- The scoped gate at the frozen head, then the verdict.
