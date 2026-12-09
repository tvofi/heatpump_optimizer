Question: where does the codescan_wait finding go? No receivable roster group owns tools/ci/codescan_wait.py.

Refusing command: PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md (carry step), last lines:
  REFUSE carry  BAD-DEST body item 69fdb79a: R11-GH-READ-PRCONTRACT-WIRE: R11-GH-READ-PRCONTRACT-WIRE is deferred (resume.stage deferred); a carry goes to the live group owning the seam, else the producing group keeps the fix; valid targets: unknown (no --pr-group)

Finding (measured): tools/ci/codescan_wait.py carried_over() on main keys a carried-over codeql job on an absent `steps` key; GitHub's re-run listing now carries `steps: []`. main's settled() over run 48251934155 attempt-4 jobs reads False (legs []); control, same listing with the key removed, reads True; attempt 2 (fresh jobs) reads True. Effect: a re-run of failed jobs fails pr-contract closed after 600 s (attempts 3 and 4), so gate stays red on #4196 until a run that re-runs codeql in the same attempt (re-run all jobs, or a head move).
Owners checked: #2731's groups are R11-GH-READ-PRCONTRACT-WIRE (deferred) and R11-INTAKE-R10-RESIDUE (done); no dev/programme/carries/carry-2731.json. The body answers every red and passes prepr (rc=0) with Friction none; this question routes the finding.
