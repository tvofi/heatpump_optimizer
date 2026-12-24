# `agy_dispatch_brief.py`

- `agy_dispatch_brief.py` — verifies the cited `PROMPT.md` commit SHA in `fires-pending/*.json` seat payloads via git before rendering `inspect`, `subagent`, or `trigger` output. Requires `--repo` / `HPO_REPO_DIR` (`HPO_REPO`), and `--state-dir` / `HPO_STATE_DIR` for `--mode trigger`; fails closed when unset or when `PROMPT.md` cannot be read at the cited commit, and emits zero host paths in subagent briefs. `--self-test` drives unset-env refusals, SHA extraction, git verification, host-path hygiene, and missing-commit null controls offline.
