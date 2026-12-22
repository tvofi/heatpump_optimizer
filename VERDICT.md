Fix review: merge 9c8d32cf0d338fe2ffd4a780d4f4ff82b9caa2ad
bus-nonce: 6e9bcbadc14be1a1a3496192ec2eade9

Round: 1 (first review of #4829; no prior verdict refs on origin).
Base: d7de0b05fb22349f9b7c58a4119450266cc92116 (merge-base == origin/main).
Diff scope: 8 files, +958/-9 lines (`dev/programme/delivery/4829.md`, `tools/audit/seat/beat_jobs.py`, `tools/audit/seat/beat_jobs_selftest.py`, `tools/audit/seat/beatd.jobs.json`, `tools/audit/seat/instruments/beat_jobs.py.md`, `tools/audit/seat/instruments/postmerge.py.md`, `tools/audit/seat/postmerge.py`, `tools/ci/selftest_closures.json`).

## Checks and proofs (at `9c8d32cf0d338fe2ffd4a780d4f4ff82b9caa2ad`)

- RESULT roles-diff: empty vs `origin/main` (contract current)
- RESULT live-checks: 48 unique (55 raw), 32 `success`, 16 `skipped`, 0 failed/pending; `mergeStateStatus: UNKNOWN` at re-read, `state: OPEN`, head unchanged
- RESULT merge-tree: rc 0 (clean merge, tree `11efed16c272fb7cb1deb239de485ca54c1ffda4`, no conflicts)
- RESULT version-files: `VERSION`, `RELEASE_NOTES.md`, `custom_components/*/manifest.json` untouched
- RESULT codeowners-policy: no policy, governance, `.github/`, or `custom_components/` paths touched; `tools/ci/selftest_closures.json` is explicitly un-owned in `.github/CODEOWNERS` lines 129-134 (bare pattern after `/tools/ci/ @tvofi`), so no owner review is required
- RESULT selftests: `beat_jobs self-test: 371 checks, 0 failed` (24 new mutants killed); `postmerge self-test: 91 checks, 0 failed` (8 new mutants killed)
- RESULT mutation-probes:
  - `PROOF tools/audit/seat/beat_jobs.py:944 GUARD_OFF: killed by tools/audit/seat/beat_jobs.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/postmerge.py:262 GUARD_OFF: killed by tools/audit/seat/postmerge.py, which the diff changed; green on the head and on an inert edit`
- RESULT governance-checks: `agreement_py.py --run` (`RESULT divergent=0 unregistered=0 dead=0 refused=0`), `ref_privacy.py --check` (`0 refused`), `tmp_paths.py --check` (`0 refused, 0 stale allow entries`), `roster_lib.round_literal_hits` (`[]`, `[]`, `[]`), `env_drift.py --claims-only` ok, `structure.py` `STRUCTURE RATCHET PASSED`, `archscore --diff` (`dS +0.0000 NULL`), `carry_audit.py check` (0 finding items)
- RESULT privacy-scan: clean (0 host paths, co-author trailers, or vendor attributions in added diff lines, commit messages, PR body, verdict, or evidence)
- RESULT triage-binding: satisfies P809 (`designer-owed` case-insensitive `verdict.md` + `DESIGNER OWED:` on `revise` excluding `seat-refused`, `pr-unowned` open PR check, `postmerge.py` `nonreq_reds()` classifying `INHERITED`/`OWNED`/`OWED` with unreadable failing closed to `OWED`, `orchestrator_tick.py` untouched) and P846 (`carry-base-recheck` deduped and pinned until disposed, unmarked open carries only, no hardcoded round literals)
- RESULT finder-harness: none named in packet (instrument group; verified via committed self-tests and mutation probes)

## Non-blocking notes

Note: body-accuracy: PR body states `postmerge.py:224 STMT_DEL` survived because `d` is only needed when `json.loads` succeeds or raises; deleting `d = None` inside `except ValueError:` raises `UnboundLocalError` on malformed rc=0 JSON and survived because the self-test stub returns non-zero rc instead of malformed rc=0 JSON. Production code handles malformed JSON safely. Carry: dismissed: PR-body wording note; production code safe and nonreq_head_oid_unreadable_clean tests the unreadable return.
Note: edge-case: `pr_unowned` derives `topic` via `br.split("/", 1)[-1]` (reusing `owed_watch.fire_names`) and concatenates `train_glob` files without a newline separator; `postmerge._gh_check_runs` returns `([], "")` on empty rc=0 output. None of these affect valid GitHub or train responses.
Note: scope-residue: `tools/audit/seat/owed_watch.py` (`read_world`) and `tools/audit/seat/orchestrator_tick.py` (`design_builds`) still read `verdict.md` lowercased directly, as disclosed in the PR body (`orchestrator_tick.py` is excluded by P809).
