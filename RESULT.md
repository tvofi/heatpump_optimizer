head=ac02a02138f9dacc3f7915d7f51e02ffccebf64b
target=HEAD
main=659aa761a9d82437857193287e2270798c9fe431
merged-tree=3afc6195f3151bb2d5e44afb2eaffe55e3cafb2c
scope=closures-only (all other checks at this head are GitHub's: every job GitHub has finished at this head; only tests / closures is asked of you)
closure-scope case=full scripts=full roster (affected.scripts empty; tests/closure.py changes the gate itself, so every closure is re-derived)
derive_closures rc=1
closure-check rc=1
closure-no-copies rc=0
VERDICT: FAIL
Reason: closure check names two selectable scripts with no recording this run: tests/arch_score_head.py and tests/entities.py. Each was recorded in the full run and again alone (`--single`) and each exited 247 (killed by SIGKILL). The kernel logged out-of-memory kills during both runs. In the full run, tests/harness_headers.py also exited 1. The check was not bent and tests/closures.json was not edited.

Notes:
- MAIN is the base the head already contains (HEAD descends from origin/main), so the merge was a no-op and the merged tree equals HEAD's tree.
- GOLDEN_REF was set to MAIN for the recording.
- Setup: strace installed; pinned test deps installed with --require-hashes; host probe ran (23.6 s).
- Full-run recording: the lane runner finished every other script with exit 0 except tests/harness_headers.py (exit 1) and the two above.
- tests/arch_score_head.py log in the single rerun: a 3-line header only, then SIGKILL (exit 247). tests/entities.py log in the single rerun: 47 minutes, then exit 247.
- Failures attributed to the environment: exit 247 on two heavy scripts with kernel OOM kills in the box log. Not proven as a product defect; a rerun on a larger runner or a serial record of these two scripts is the next step.

Log excerpts (rc != 0). Paths are relative to the box and redacted.

closure-check (rc=1):
    closure: selectable script(s) with NO recording this run:
        tests/arch_score_head.py
        tests/entities.py
    No closure can be recorded for a script the lanes never ran,
    so the scoped gate silently runs FULL on every PR until this
    is fixed. Record just it with:
      ./tests/derive_closures.sh --single <script>

derive_closures (rc=1):
    closure: these scripts failed while being recorded, so their
    closure is only what they reached before stopping:
      tests/harness_headers.py (exit 1) -- see the run output
    tests/arch_score_head.py (exit 247)
    tests/entities.py (exit 247)

single rerun, tests/entities.py (rc=1):
    [00:19:19] done   tests/entities.py (exit 247)
