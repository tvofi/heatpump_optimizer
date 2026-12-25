VERDICT: PASS

head=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
harness=aa0e51b8b3fc74d85c560e8f30d735a1b4bd0057
command: bash d12_no_worse/side.sh 88b4b39842505cf7c2b084d1c38ee3a5de9623ee 0/2 python3
rc=0
seconds: about 2h20m wall clock (started 08:32 UTC, finished about 11:05 UTC on 25 Dec 2026); plans phase 409 s, days-after phase 884 s, cycle phase the rest
cores: 4 (x86_64), python 3.14.7, numpy 2.5.5, scipy 1.18.1 (match tests/requirements-ci.txt pins)
side.txt ends: COMPLETE
plans kept: 264 (4 x 66 rows of again.json); days after kept: 264; cycle houses: see side.txt

Published under d12_no_worse/out-side-0: plans.jsonl.gz, after.jsonl.gz, cycle.jsonl.gz, side.txt.
Also at the top level: command-output.txt (the command's full output, rc=0).

Notes (not failures of this job):
- requirements-ci.txt pins PyYAML 6.0.5 while its header says 6.0.3; not resolved here.
- Packages pulp, highspy, pytest, pandas were not pinned by requirements-ci.txt and were not installed on the box; the run completed without them.
- The box was not a CI-hashed install; the pins that matter for numerics (numpy, scipy) match.
- boxlint: in place, nothing to do.
