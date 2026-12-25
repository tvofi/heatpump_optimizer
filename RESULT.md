VERDICT: FAIL -- d2_late/descents.sh exited with rc 1 before any solve; the log holds no output and no traceback.

Command: bash d2_late/descents.sh d636bcd7f13c142bc393c34a5f111fd8f45c24b4 python3 -- rc 1 (run once, detached)
head: 2ef664b117f3664601024309b67bdb602fcc9e03 (detached checkout)
join: 4a44a6f34277cbe03b5208247b718418bf136c6e
python: 3.14.7
numpy: 2.5.5

What was checked by hand after the failure (not a second run of the command):
- both commits exist in the clone (git cat-file -t: commit)
- git archive of custom_components and tests from each commit returns rc 0
- the script's first lines (cwd, mktemp, mkdir of d2_late/out) are the only steps before the archive loop; no solve was reached

Cause: not found. The script writes nothing before its first failing step, and the failure left no message, so the run log is one line: EXIT=1.
Not re-run: the brief says to push the log at once when a run stops with an error.
