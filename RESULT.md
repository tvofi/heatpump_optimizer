repair-later

Subject: #4992 (a3e096eafd), #5006 (ec6824cd4c), #4993 (84ae521aad), #4999 (15f1fb6415), judged on main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1.
No wrong plan, crash, lost setting or upgrade fault was found. Two findings can wait until after the tag; the rest are notes.

## Findings, worst first

### 1. A refused diagnostics download no longer leads anywhere (#5006)
Carry: #5006
- Where: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:15337` (the signed address is taken as success) and `:15352`.
- What happens: Home Assistant signs a path for any logged-in user, but its diagnostics address is for administrators only. So signing succeeds, the browser download is then refused, and the card never learns of it. Before #5006 the card saw the refusal and opened the integration page.
- Who: every house where someone without administrator rights presses Download diagnostics (401), and any entry whose diagnostics Home Assistant does not serve (404). An administrator is served correctly.
- Number: Chromium, 2 of 6 cases worse than before. 401 and 404: before, the integration page opened; now the download is cancelled and the page does not move. The other 4 cases end as before, except that the file is now named `config_entry-heatpump_optimizer-<entry>.json`, the server's own name.
- The comment at `:15323-15327` and the pull request's fallback claim say the entry's page opens when both paths fail. Main does not hold that for a refusal after signing. `tests/card.mjs` tests a refusal only with signing switched off (`sign=none`), so it stays green.
- See it: `node harness/card_download.cjs <card at ec6824cd4c^1> <card on main>`; output in `out/card_download.txt`. Server answers were modelled on homeassistant 2026.12.4 (`diagnostics/__init__.py`: `require_admin`; `auth/__init__.py`: `ws_require_user`).
- Repair: small. For a user who is not an administrator (`hass.user.is_admin` false), go straight to the page; add that case and a signed 401 to `tests/card.mjs`.

### 2. No test notices when the BLAS pin holds nothing (#4992)
Carry: #4992
- Where: `custom_components/heatpump_optimizer/fd_gradient.py`, `_SYMBOL_PAIRS` and `_bind_handle`; tests `tests/guard_pins.py` `_blas_threads_pins` and `tests/features.py` `_blas_pin_shared_controller`.
- What happens: the tests check the limiter with invented handles, and binding only on its failing side. Remove the two symbol pairs that the numpy and scipy wheels use, or make `_bind_handle` never bind, and both pass while the real controller holds 0 libraries instead of 2. A later change could silently bring back multi-threaded solves (issue 88) on every house.
- Number: 2 of 2 such mutants survive those two test functions; the control mutant (clamp dropped) fails 1 pin. Only these two functions were run against the mutants, not the whole suite.
- The feature itself works on main today; this is a gap in the tests.
- See it: `TPC=<folder with threadpoolctl> python3 harness/blas_mutants.py <scratch worktree>`; output in `out/blas_mutants.txt`.
- Repair: small. One check that `BlasThreadController()` holds every wheel library the process has loaded and that a real count reads 1 inside `limit`.

### Note A. Three library layouts the old package pinned are no longer pinned (#4992)
Carry: dismissed: no supported Home Assistant install is known to use them
- `fd_gradient.py`, `_SYMBOL_PAIRS`, `_LIB_SUBSTRINGS`, `_linux_loaded_libraries`. Compiled stand-ins: OpenBLAS with the `_64` symbol suffix, FlexiBLAS (Fedora's system BLAS), and any library under a path containing a space (`line.split()[5]` cuts it). threadpoolctl binds all 3, the new code 0 of 3. Effect: solves there run unpinned, on all cores.
- The numpy wheel, scipy wheel, plain system OpenBLAS and `64_` names bind in both: 4 of 4. See `out/blas_names.txt`.

### Note B. The new limiter repairs an old fault
Carry: dismissed: improvement, nothing owed
- Two overlapping solves used to leave the whole process on 1 BLAS thread afterwards (before: 4 to 1; merge and main: 4 to 4). In both versions the second solve runs unpinned once the first one ends. See `out/blas_live.txt`.

### Note C. Group instruction not followed, with a stated reason
Carry: dismissed: disclosed in the pull request
- R12-OWNER-PLATINUM-STRICT-TYPING names `tests/typing_budgets.json` for updating. It still lists threadpoolctl, which the pull request explains: `tests/stress.py` reads it for diagnostics. `tests/requirements-ci.txt:6` still says the solve pins its threads through threadpoolctl; that is out of date.

### Note D. #5006 shows no phone evidence
Carry: dismissed: paperwork under rule C5
- Its text shows no download on an iPhone, and the release note says "diagnostics rendering" where the change is the download.

## The four questions
1. Merges: each of the four, and #4992's own merge of main (e82b54a87b), equals git's automatic merge exactly, so no conflict was resolved by hand. Every line they added is still on main, or was replaced on purpose: `_library` to `library` by 84ae521aad; the pragma cap 9 to 8 by 12d111960c; the `features.py` import by #4995, as its release note says; the structure budget re-recorded later. #5006's branch was rewritten from 58476c9d24 to 37198aea0b: the tests are identical, and the card code differs only in form.
2. Behaviour: findings 1 and 2, notes A and B. On this Linux box old and new hold the same two libraries, read 4 before, 1 during and 4 after, and give the same answer to the last digit on a small bowl problem. scipy is imported at the top of `optimizer.py`, before the controller is built. #4999 is an annotation only: the import is under TYPE_CHECKING and the module has postponed annotations. #4993 is a rename only.
3. Tests: `tests/guard_pins.py` 1029 checks pass on main. `tests/card.mjs` 2483 checks pass on main. Two mutants of #5006's code are caught there: anchor not attached fails 1 check, signing request spoiled fails 2 (`harness/card_mutants.py`). The rewritten `_blas_pin_shared_controller` still tests one construction, restore after success and after an error, and the unpinned solve; no check was found loosened apart from the gap in finding 2.
4. Groups: platinum is reached as asked: `platinum_rules.py` gives untyped_requirements=0 and strict-typing=done, and the scale file has no `todo` row. A keyword search of the roster found no group that asks for #5006, #4993 or #4999.

## Not covered
- A real iPhone or the companion app, Safari and Firefox: whether #5006 cures the iOS fault is unproven here. The browser runs used Chromium, with the card's own functions cut out and Home Assistant's answers imitated.
- A real Home Assistant, Alpine (musl) or a Raspberry Pi: library names were imitated with compiled stand-ins. macOS discovery was not run.
- Python 3.13; this box has 3.14.
- mypy, `tests/typing_ruler.py`, `tests/entities.py`, `tests/features.py` as a whole, `tests/stress.py`, `card_drift.mjs`, and the full gate were not run. The 17 mutation records of #4992 were read, not re-run, apart from the clamp one. The CI logs of the four pull requests were not read, so their red-check answers are unverified.
