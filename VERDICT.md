Fix review: merge b8963a19393ac46c2e278f73382180e6fb99d134

bus-nonce: d812b445785734f4d54e8ebcdce136f2

Round 1 (full review, no prior reviewed head).

## Evidence

- RESULT scope: three-dot diff vs merge base 578ebe43 touches only tests/requirements-coverage.txt, tests/requirements-typing.txt and dev/programme/delivery/4176.md; no custom_components/ or www/ path, so the D12 matrix is not reached.
- RESULT hold: the habluetooth block at the head is byte-identical to the merge base's (md5 a73f649f both ends; Dependabot head 12668d42 differs, 7.2.2 sdist-only). Diff 12668d42..head over both lock files changes only the habluetooth block, so every other bump of the group is kept.
- RESULT mutation proof (re-run by me, CI's install line, python3.14 venv, --require-hashes --no-deps --build-constraint tests/requirements-build.txt): head exit 0, habluetooth 7.1.3 installed; mutant = Dependabot head 12668d42 exit 1 with "Failed to build 'habluetooth' when installing build dependencies" and "In --require-hashes mode, all requirements must have their versions pinned with ==" (ev/install-*).
- RESULT typing: head venv, tests/typing_ruler.py --mypy: ALL 9 typing-ruler checks PASSED. pip check on head venv: 12 lines, none naming habluetooth (matches body).
- RESULT structure: STRUCTURE RATCHET PASSED.
- RESULT closure select in a clean worktree at the head: MODE: SCOPED -- 2 script(s) run, 38 scoped out (matches body). In the primary checkout it printed FULL because of a stray untracked directory left in the container, not because of the diff.
- RESULT vacuous probe: VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0.
- RESULT version: VERSION, the manifest and RELEASE_NOTES.md are untouched.
- RESULT merge: git merge-tree --write-tree origin/main head exits 0 (clean).
- RESULT roles: the role files have not changed on main since the merge base (empty diff).
- RESULT CI: merge_train.py classify: GREEN b8963a19393ac46c2e278f73382180e6fb99d134 pending: none red: none. Live PR head re-read: b8963a19393ac46c2e278f73382180e6fb99d134. tests / nightly-status (red in the packet digest) is not in the owed-reds set, so it is not answered here.
- RESULT claims: no golden or claim file is touched, so there is no drift to compare. No budget, closure or ledger number moves.
- Figures not re-derived: the body's entities count (ALL 2896 ENTITY CHECKS PASSED). My local run hit its 230 s cap, so I rely on the green CI tests lanes for it.
