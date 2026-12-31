Archscore: calibrate 0, vector 0 at a639bc9d88

Tree: a639bc9d88b98c987119ad7bdfc177822b78a46e (refs/heads/handoff-wip/r13-trial-baseline)
- `git rev-parse HEAD:custom_components HEAD:tools/audit/archscore HEAD:tests/structure.py` gives 088d9f8cda4c6f46280f27cb5ece9aa630a0ace7, f637341ab36f84ce5c933f27ec8c822603b2b60b, 035bc1667f42ddbe7779f79b5588549186a170c5.

Command 1: `python3 tools/audit/archscore/calibrate.py` (cwd: the tree). rc=0, 717 s. Full log: calibrate.log.
Command 2: `python3 tools/audit/archscore/vector.py .` (the tree root, per the orchestrator NOTE; the package folder gives rc 1). rc=0, 49 s. Vector: vector.json; stderr: vector.err (empty).

Calibrate headline: CALIBRATION 108/137 labelled cases classify as their label says; RED TEAM 114/114 attempts read NULL or inadmissible, IMPROVES: none; KNOWN-OPEN 15 attempts the counters do not close.
Caveat printed by calibrate.py: planted and red-team cases are built on the calibration pin 7952d8f9e (cases.PINNED), not on this tree; each is scored against the pin's vector unless its case names another base. weights.json sha256 2891a874ad476d7d761743ae7c47bae9779e150190aaf65f9a82e06ddd867978.

Setup: the clone was shallow, so calibrate.py first failed (rc 1, pinned commit 7952d8f9 missing). After `git fetch --unshallow origin` both commands were rerun; the results above are from the rerun. Python 3.14.7 with numpy 2.5.5 on the box; the tests.yml pip install step was not run, and calibrate.py needed no extra package here.
calibrate.py wrote no files into the tree (worktree clean apart from the logs kept outside it).
