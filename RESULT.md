INCOMPLETE

NEW HEAD d80588f0e958218565f31c69e6af301c52c4386d on refs/heads/handoff-wip/r13-step-speed (supersedes the reviewed 4d2b45880f).

Remedy of review 8f3e52c43f applied: stamp taken before the deep copy; assignment renews the stamp instead of removing it, only where one exists (a token on every construction broke the guard pin that rebuilds parameters from __dict__). One guard pin each, red without its line. Stray blank line removed.
guard_pins 1204 pass; structure passes; mutation_table --max 0 passes. golden.py (the gate's one failure, strict mode): its output is byte-identical between base and the first head (56 of 57 differ on both, this box's build), and drift mode passes on both.
Still running: features_model, bit identity at the new head, the profile of sysid_estimator_frontier.py.
