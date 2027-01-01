Fix done: 622f26324e742902cf99f57f342de660d9579a85

Written at this line on the coordinator's order, with these still open:

- **Accepted by the coordinator as known, no more work on the rule:** the limit on the highest set-point fails in 24 of the 780 attack cells, worst 52 against 45; it is lower than main's in 208. `BODY.md` items 5 and 6 carry what is left to the design of round 13.
- **The one-hour limit holds:** at most 1 start more than main in any one hour, in 33 of 780 cells; the limit is 2.
- **The limit of 12 starts a day** holds over three days: worst 9 to 44 in three days, 11.7 a day.
- **Pins:** the run over 32 sites goes on; they come as one commit on top.
- **`tests/features_actuation.py` in full:** running. Its section for this change, with what it needs of the file, is green (18 checks), and so is `tests/structure.py`.
- **Scoped gate:** `assistant`, `block_duty`, `arch_score_head` and `boost_duration` green so far; the rest runs on GitHub. The big houses grid was not run on this head.
- `cells-over.tsv` and `gate-272447d1.txt` of the earlier record belong to an older shape and are removed here.
