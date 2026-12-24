# Appendix: runs that finished after the table was fixed

The table (`TABLE-FINAL.json`) was fixed at `cbd2c6537505c5302a924ea640eb4b98b41f27ef` and has not changed since. Neither run contradicts it.

- **Behaviour.** `tests/features_plan.py` passes on PIN and on the gamed tree, 377 checks each. The gamed tree is PIN with all eight paying games.
- **The structure ratchet on the `**more` game alone.** It refuses nothing. It exits 1 only because it asks for two improvements to be recorded (`class_excess_loc` and `module_excess_loc`, 23 lower each).

Still not run: the three counters over the labelled corpus; `shape_copies` and `card_rule_copies` evasions under #4862.
