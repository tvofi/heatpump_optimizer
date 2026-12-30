# brc-pins2-4 — RESULT

VERDICT: INCONCLUSIVE — the tool drove no mutant. Baselines are red in tests/typing_ruler.py, tests/guard_pins.py and tests/config_flow_steps.py, so no mutant verdict is valid.

Tree: ff5653914737eb098b188cf9931dfa50e7ae45cc (preview of Batch R + Combi).
Base N: a5b4956115a9a399e00bf0a157b2f22779569653 (`git merge-base origin/main ff5653914737eb098b188cf9931dfa50e7ae45cc`).

Command:

    python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 4/6

rc: 0 — the final line of the log is `rc=0`, written by the wrapper after the tool exited. The tool's own verdict in the log is INCONCLUSIVE (three times), so rc=0 does not mean the table passed.

Counts:
- sites driven: 0
- killed: 0
- surviving: 0
- not run: 26 (the tool's "PIN KILLED -- 26 new unpinned site(s) ... to drive"; none driven because the table stopped at baseline)

Inventory line from the tool: 173 unpinned site(s) of 13363 candidate sites, 13 at the ratchet base; the ledger agrees with the deterministic inventory.

Baseline results, as printed in the log:
- tests/env_drift.py: rc=0 failed=0 (375s)
- null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT: survived every driver
- tests/typing_ruler.py: rc=1 failed=1 (28s). Errors did not grow [recorded 0, measured 2 (+2)]; by_code[no-untyped-call] did not grow [recorded 0, measured 2 (+2)]; the pinned census under HPO_TYPING_PYTHON exited 1.
- tests/guard_pins.py: rc=1 failed=1 (39s). IndexError: tuple index out of range.
- tests/config_flow_steps.py: rc=1 failed=2 (73s). An install from the full initial walk: no untouched page reloads [reloaded ['building']]; null control: one changed value on one page reloads exactly that page [reloaded ['tuning', 'building']].

Verdict lines (verbatim, from the log):

    MUTATION TABLE INCONCLUSIVE
      - the baseline is already red in tests/typing_ruler.py ...
    MUTATION TABLE INCONCLUSIVE
      - the baseline is already red in tests/guard_pins.py ...
    MUTATION TABLE INCONCLUSIVE
      - the baseline is already red in tests/config_flow_steps.py ...

Survivors: none recorded. Sites not run: all 26; the tool did not print their full lines because the run stopped at baseline.

No file was changed by hand. The tool wrote no files under tests/mutation_ledger/ (git status clean after the run).

Full log: ./brc-pins2-4.log (repository-relative).

Carry: the three baseline reds (tests/typing_ruler.py, tests/guard_pins.py, tests/config_flow_steps.py) must be fixed before this shard can produce a table. Whether the frozen head's repairs already cover them is not verified here.
