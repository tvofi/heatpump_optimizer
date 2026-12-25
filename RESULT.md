VERDICT: INCOMPLETE (exit codes not captured)

head=0229c03f56e05197b6543d8afb7fc044b45f9b87
topic=ciproxy-d2-late-0229c03f-null3
python=3.14.7 (system python3, no -- PY argument)
refs fetched: probe/r12-d2-late-jobs9, 88b4b39842505cf7c2b084d1c38ee3a5de9623ee, ded178cfbf4693fe8a5efe4aa1b6f86ba8e72397, 4a44a6f34277cbe03b5208247b718418bf136c6e, 5b3849d4adf67e2b28244bf2f596b2a112cb62be
checkout: detached at head, identity hpo-fixer

Planned commands:
1. bash d2_late/run.sh null3 -- RAN. Detached run; done marker written. Wall time about 9 minutes (started 13:18, done marker by 13:27 to 13:31). Per-command seconds not recorded.
   1a. n5.py joined -> out/n5-old.txt, final line "done 36". Ran to completion.
   1b. n6.py head -> out/null3.txt, final line "done 36". Ran to completion.
   Exit code of run.sh was not captured by the detached wrapper: rc is UNRECORDED. The run ended with the done marker; the log shows no traceback.

FAIL lines: none in the output (out/null3.txt, out/n5-old.txt, run-null3.log).
Planted controls `FAIL a<N>:` and `FAIL hb:`: none printed. n5.py and n6.py print no FAIL lines, so the controls are absent from this run, not checked as passing.
Traceback: none.

Why INCOMPLETE: rc of run.sh is not recorded, so the run cannot be called PASS. Output is complete and free of errors on reading; a rerun with a recorded rc would settle it.

Files published: d2_late/out/ (n5-old.json, n5-old.txt, n6-new.json, null3.txt) and d2_late/out/run-null3.log.
