Hotfix for the two open security alerts. Closes dependabot alert #148 and code-scanning alert #70.

- `tools/site/package-lock.json`: `dompurify` 3.4.17 -> 3.4.18, the first patched release for GHSA-qm7q-q8h9-jg8q. It is mermaid's transitive dependency (`^3.4.17`), so `package.json` (which pins only `mermaid`) does not change; the lock entry's `version`, `resolved` and `integrity` are the only lines that move. `npm update dompurify --package-lock-only` resolved 3.5.1 and dropped the entry's `license` field; the minimal patched version was taken instead, with the registry's own `dist.integrity`, and `npm ci` over the edited lock left it byte-identical.
- `tests/case_select.py` (`_derive_rows`): the two `derive_closures.sh --cases` shims are made executable with `0o700`, not `0o755` (CodeQL `py/overly-permissive-file`). They are run only by this user from a `mkdtemp` directory, so owner-only is the least mask that keeps behaviour. A new self-test row pins the mode (owner rwx, no group/other bits).
- `dev/audit/harnesses/r11_chmod_census.py` (round 2, for the `class-open` block): the class's enumeration rule as a command. It walks every tracked `*.py` (`git ls-files`) and buckets each call whose callee is an attribute `chmod`/`fchmod`/`lchmod`, or `os.open` with a mode, by what the query's sink matches: the query's `chmod_call`/`open_call` predicates take `os.chmod`/`os.open` with an `IntegerLiteral` mode (github/codeql `python/ql/src/Security/CWE-732/WeakFilePermissions.ql`). INERT by `tests/closure.py`'s `dev/audit/` prefix; nothing in the gate opens it.

The red `CodeQL` check at 06f9548c8530 is not this diff's content: `tools/pr/codeql_scope.py` `decide()` skips the python leg when no changed path is under `custom_components/` or `.github/`, and the uploaded stand-in (the base's analysis) replays base alert #70 onto the PR. It is outside the `merge_train.py owed-reds` set, so no code here; the round-1 review carried the scope rule to O17. Alert #70 closes on the next push to main that analyses python.

Alternatives for the 51 `path` sites: narrowing each to `0o700` was not taken. None raises an alert (outside the query's model), each is a test stub inside a temporary directory or a deliberate wide-mode input, and the edit would touch 24 files including `tests/entities.py` for no alert closed.

## Head

ed132ec5196c29514861500802fed4ed21832d1c, measured on `origin/main` 180261f94a3212996580a1c5b39755ccaf406769 at 2026-12-03T22:00Z (round 2; the round-1 code commit 06f9548c8530839aa0bd146a23e80b8b634f0c87 is unchanged beneath it).

## Mutation proof

Hand mutation (`mutant_run.py --list` draws no mutant: the changed `.py` lines are under `tests/` and `dev/`):

- `tests/case_select.py` `_derive_rows` `os.chmod(q, 0o700)` reverted to `0o755`, then `PYTHONPATH=tests/hastub python3 tests/case_select.py --self-test`:

      FAIL derive shims are owner-only (no group/other bits; CodeQL py/overly-permissive-file)  [['0o755', '0o755']]
      CASE-SELECT SELF-TEST: 1 FAILED (84 checks)

  exit 1. The lock edit's check is `npm audit`; its control is below.
- `r11_chmod_census.py` `sites()`: the `sink` predicate `elif isinstance(mode, ast.Constant):` replaced by `elif True:` (scratch copy), then `--self-test`: `CHMOD-CENSUS SELF-TEST: FAILED ['sink', 'owner_only', 'sink', 'path', 'owner_only', 'unknown', 'sink']`, exit 1 (the planted `0o600 | 0o044` site reads as a sink).

## Null control

- `npm audit` over `origin/main`'s `tools/site/package-lock.json` (copied to scratch with `package.json`) reports `dompurify  <3.4.18` (GHSA-qm7q-q8h9-jg8q), `1 moderate severity vulnerability`; over the head's lock, `found 0 vulnerabilities`.
- At the base the shims are `0o755`, the mode the new row refuses (the mutation above is that tree's line).
- The census run from a detached worktree at the base 180261f94a32 prints `sink tests/case_select.py:1368 0o755` and `RESULT sink=4`; at the head that line is gone, `RESULT sink=3`, `RESULT owner_only=34` -> `35`. Its `--self-test` plants one site of every bucket and passes at the head.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/case_select.py --self-test` at the head: `CASE-SELECT SELF-TEST: PASSED (84 checks)`, exit 0.
- `python3 tests/closure.py select --diff 180261f94a3212996580a1c5b39755ccaf406769 --workdir <tmp>`: `MODE: FULL -- every test script runs, nothing is scoped out.` (reason: `tests/case_select.py changes the gate itself`); left to CI, which is the authority for this hotfix.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `npm ci --ignore-scripts` over the head's `package.json` and lock in scratch: exit 0, `npm ls dompurify` prints `mermaid@12.3.0 -> dompurify@3.4.18`, and the lock after `npm ci` is byte-identical to the committed one (`cmp`).
- Seams of the alert class, by `python3 dev/audit/harnesses/r11_chmod_census.py` at the head (the rule is in its docstring; `--list <bucket>` prints one bucket): `RESULT sites=93`, `owner_only=35`, `sink=3`, `computed=3`, `path=51`, `unknown=1`. Round 1's rule, `git grep -n "os.chmod"`, read one axis and its stated "5 sites" was wrong; it is replaced. Every site outside `owner_only`, against its disposition:
  - `sink` (3), the only bucket CodeQL alerts on: `dev/audit/rounds/round11/D11/s1/seat_selftest_sweep.py:73`, `:88` and `dev/audit/rounds/round8/evidence/D11/s2_release_gate.py:69`, all `0o755`. Recorded round evidence, which stays as written; their alerts #66, #67 and #33 are the ones round 1 read as dismissed (test code). The alert API returns HTTP 403 to this seat, so that state is round 1's read, not re-taken.
  - `computed` (3): `tools/audit/seat/gh_calls.py:456`, `:459`, `:465`, `os.chmod(old_log, 0o600 | 0o044)`. The 0o644 mode is the self-test's input: each line plants an old log the gh shim must tighten to 0600, and the next `check` asserts it did. Already guarded (the shim's own tightening is the property tested); not an `IntegerLiteral`, no alert.
  - `unknown` (1): `tools/audit/seat/prune_refs.py:649`, `os.open(path, ..., mode)` in `_write_stub`, whose one caller passes `STUB_MODE = 0o700` and whose next check asserts `not _wide_bits(...)` on the written stub. Already guarded, owner-only.
  - `path` (51): every `<path>.chmod(...)` with a group/other bit, in 24 files (`--list path`). The query models `os.chmod` and `os.open` only, so none raises an alert. 47 are `0o755` on test or harness stubs; `tools/release/stamp.py:1458`, `:1465`, `:1472`, `:1475` (`0o644`/`0o666`) are the wide-mode inputs its ssh-key self-test must refuse. Residue by that category, left alone (see the alternatives above).

## Red checks

- `code-scanning alert 70 (py/overly-permissive-file)`: the alert this PR closes. Cheaper detector: none standing locally; CodeQL on the pull request is the detector, at no added cost.

## Forward-carry

none

## Friction

none
