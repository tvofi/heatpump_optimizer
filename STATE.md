# State of the R13-STEP-INPUT trial, 2 January 2027, 01:38Z
- Old tree: the speed branch at 10b2321257fb. New tree: the same with `step_input_move.py` run on it. The new tree is trial code and is not
  published; the script makes it again.
- To run it again on a later head: check the head out into a clean folder, run `python3 step_input_move.py <tree>` (standard library only), and
  work through its ANCHOR and HAND lines.
- To compare: in each tree's own folder `python3 <path>/same.py run <out.json> --houses 12` (needs numpy and the package's test stubs, which are
  in the tree), then `python3 same.py diff <old.json> <new.json>`. A third file, a second run of the old tree, leaves out fields such as times.
  `--nudge 1e-12` in the old tree is the control: it has to move.
- What is left: the last line of RESULT.md.
