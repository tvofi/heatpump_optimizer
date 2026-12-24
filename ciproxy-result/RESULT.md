# ciproxy-job-solver-tank-credit-why: result

VERDICT: JOB-COMPLETE (rc 0; the job judges nothing beyond rc 0)

- Checkout: abe0a04bf4d4e8bdfc97631916758e00552135ff (pinned; detached; full history)
- Command: bash tank_credit_why/run.sh dd1dca674eabdcb598bede81871003fedc4747a1 <venv>/bin/python
  (run with PYTHONPATH=tests/hastub; interpreter Python 3.13.18 in a venv built from tests/requirements-ci.txt)
- Exit code of run.sh: 0
- FAILED lines: 0. Tracebacks: 0.
- Console: ciproxy-result/console.txt (whole console, 648 lines)

Note on an earlier launch: the first launch used /usr/local/bin/python3.13 without voluptuous, so every solve
failed at import (155 tracebacks, each ModuleNotFoundError: voluptuous). That run's output is not published; the
venv setup installed tests/requirements-ci.txt and the run was relaunched. The rc of that failed run was also 0,
which is run.sh's own exit code and says nothing about solve success.
