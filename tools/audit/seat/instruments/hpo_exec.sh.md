# `hpo_exec.sh`

- `hpo_exec.sh` — Antigravity seat-environment bash wrapper configuring `PYTHON`, `HPO_TYPING_PYTHON`, `PATH` (`$HOME/.local/state/hpo/bin` + `$HPO_STATE_DIR/venv-ci/bin`), and `tvofi` noreply git author/committer identity before running a command under `/bin/bash -c` or `-- <prog>`. Requires `HPO_STATE_DIR` and `HPO_REPO` (or `HPO_REPO_DIR`), failing closed rc 2 when unset; `--env-only` prints resolved variables; `--self-test` drives unset-env refusals, `--env-only`, and `--` command execution offline.
