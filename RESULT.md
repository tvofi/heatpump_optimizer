Fix done: 0edfebe9de8dd5ea08636970ed8f422d0fd0b600

Branch: refs/heads/handoff-wip/r13-headers-machine-speed, base 9fdad610b6dde673db474719a0c1ba8b0383131c.

- The probe explains most of the spread, not all: 12 runs on the current engine cost 127.8 to 352.1 CPU s (2.76 times), 128.5 to 192.0 at reference speed (1.49 times). Over 24 logged runs main refuses the frontier in 5, this head in 0.
- Open for the reviewer: a 1.5 times growth of the frontier from its present cost is refused on the EPYC 7763 only. The brief's null control holds for a harness of 190 reference seconds, the 7763's cost; the other hosts read 128 to 155. On main the EPYC 9V45 and the Xeons let 1.5 times pass too, the slower hosts did not. No limit on this probe separates the two (1.5 x 128.5 = 193, dearest today 192). The body gives the figures per class.
- Two statements of the brief differ from the tree. tests/stress.py does not read HPO_PROBE_S (it times its own reference solve); tests/gate_lock.py and the coverage deadline do, and this fix uses the same function. And the harness did get dearer on some hosts: the 7763 rose from 262-266 s to 351-352 s when the new n-zone engine reached main between 30 and 31 December, while the Xeons stayed flat.
- refs/heads/fix/r13-step-speed is absent; no figure here includes that branch.

Checks at this head: tests/entities.py 3498 pass; tests/harness_headers.py 123 pass with this box's probe (42.359 s); class_ratchet, doc_claims, structure rc 0. Five hand mutants are each refused by a named check.

prepr.sh, scoped, code steps skipped: rc 1 on one line, the unticked box under Contribution licence. It is a statement by whoever opens the pull request, so it is left for them; nothing else is refused. The red history was not read here (boxlint).

The first entities pass ran on shallow history and was stopped; the passing one ran whole on full history.
