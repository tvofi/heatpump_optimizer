VERDICT: FAIL
reason: SETUP MISMATCH -- d2_late/form.sh builds its head worktree from bf246c6a573ff12f8b6a61006daf6d11ece947f5 (its slow3 part runs on t=head), but the brief names the head as a8e8a5affec7e1242a9c6b999de79f34e189c3b4. bf246c6a is a descendant of a8e8a5af (it adds a combi-store cap repair). Running the script would time a different tree under the label "head", so nothing was measured.

# ciproxy-d2-form-slow3 -- result

Command the brief names: `bash d2_late/form.sh slow3` (from the repository root, detached). NOT RUN.

Planned commands and state:
- setup: fetch of probe/job-d2-once, probe/d2-form, probe/d2-form-twice, main, unshallow -- done
- detached checkout of 168c198177999547156df0a8c75491bbf1d3a355 -- done
- presence of the three named commits: a8e8a5af present, 60ce2fd6 present, ab7f45c2 present -- done
- `bash d2_late/form.sh slow3` -- NOT RUN (head mismatch above)

Environment: python 3.14.7, numpy 2.5.5. Script not edited; no measurement made, so d2_late/out is empty, no slow3-head.trace.txt exists, and no table.txt or suite.txt exists.

Decision for the owner: the script's head must be a8e8a5af (as the brief says) or the brief must name bf246c6a. The same mismatch applies to ciproxy-d2-form-once-0 and ciproxy-d2-form-once-1, which both published FAIL.
