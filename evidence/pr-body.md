# R11-HOTFIX-CODEQL-REDOS-74: bare-template rule without a nested quantifier

Owner order (tvofi, 2026-12-12): fix open code-scanning alert CodeQL #74, `py/redos`, severity error, at `tests/features_surface.py` `_SP_ONLY_SLOTS`:
`^[\s\W]*(\{\w+\}[\s\W]*)+$`. `{` and `}` are in `\W`, so the query reads `[\s\W]*` and the `\{\w+\}` group as overlapping under a nested `(...)+`. The regex arrived with #4222's bare-template rule (#3798); its one reader is `_sp_bare_templates`.

The regex is replaced by `_sp_only_slots(text)`: `_SP_SLOT = \{\w+\}` occurs at least once, and `\w` does not occur in `_SP_SLOT.sub("", text)`. One `sub` and one `search`, no nested quantifier. `_sp_bare_templates` calls it in place of `_SP_ONLY_SLOTS.match`.

Measured at the base, the alert's backtracking does not occur in CPython's `re` on the inputs tried: `"{{0}}" * 5000` matched in 0.0011 s and `"{{0}}" * 5000 + "x"` failed in 0.0010 s; six repeat shapes at n = 1000…8000 grew linearly (largest 0.0022 s); a random fuzz of 200 000 strings of length 1–30 over `{}0 x` peaked at 8.3e-05 s. A placeholder's `\w+` can never be read by `[\s\W]`, so the decomposition is unique. The timing check this PR adds therefore passes at the base too: it bounds future rewrites and is not the failing test. The predicate checks below are what the new code is pinned by.

Equivalence (old regex `.match` vs new predicate), the equivalence command in Figures:
- every string of every `custom_components/heatpump_optimizer/translations/*.json` plus `strings.json` (7 files, 11 830 strings): old flags `[]`, new flags `[]`; equal. `_sp_bare_templates(_SP_DOCS)` is `[]` at base and head (the rule's existing check passes at both).
- exhaustive: every string of length 0–7 over the alphabet `{ } a _ space : é \n`, 2 396 745 strings, 0 mismatches.
- proof of equivalence beyond the corpus: `\{\w+\}` occurrences cannot overlap (a brace is not `\w`), and none can lie inside a `[\s\W]*` run (it holds `\w`), so the regex matches exactly when every placeholder occurrence is a slot of the decomposition and the rest is non-word: what the predicate tests.

## Head

`6dc14ad891ec7ecaf1a8dd8756d500773fac6617` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4259.md`. The authored code head is `bd20407e4a42649f438beedbcde330096dd37eac`.

`afb0fdc502416140aa90719f3c9ed36af2502638` merges origin/main `cd983524fb` into the authored code head `bd20407e4a42649f438beedbcde330096dd37eac` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

bd20407e4a42649f438beedbcde330096dd37eac, measured on merge base a794834e32ad205bc95611cf3a17ce553baccaa5 (origin/main at 2026-12-12T20:25Z).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --spec mutants.json --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'`, spec: `drop_placeholder_arm` (`return not _sp_re.search(r"\w", _SP_SLOT.sub("", text))`) and `drop_no_word_arm` (`return bool(_SP_SLOT.search(text))`):

```
PROOF drop_placeholder_arm: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF drop_no_word_arm: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
```
The probe also printed `ADVISORY ... rule C: the mutant edits no line the diff added` for both, although the mutated `return` line is added by this diff (`git diff a794834e32ad205bc95611cf3a17ce553baccaa5...HEAD` shows it as `+`).

The checks each mutant turns red (same mutants applied by hand to a `git archive` copy, `PYTHONPATH=tests/hastub python3 tests/features_surface.py`):
- `drop_placeholder_arm`: 1 of 658 FAILED: `the bare-template predicate needs a {name} placeholder and no word character outside every one: ...` (`""`, `" — :"`, `"{}"` read as bare).
- `drop_no_word_arm`: 3 of 658 FAILED: `no template of a translation but en is only placeholders, prose spliced whole into it (#3798)`, the predicate check, and `the bare-template rule answers 5000 nested placeholders ... (CodeQL #74)` (the `x`-tail input flagged).

`python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (no production line in the diff).

## Null control

- Base `a794834e32ad205bc95611cf3a17ce553baccaa5`: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` with only the timing check added: `ALL 657 FEATURE CHECKS (surface) PASSED`, the timing check `ok` (see above: no backtracking at the base).
- Head: `ALL 658 FEATURE CHECKS (surface) PASSED`, including the existing `null control: the bare-template rule refuses a restored {violations} template` and `null control: ... bare comfort_band_contradiction in each translation the package ships`.
- Equivalence harness null control: the same script with the predicate's placeholder arm dropped reports 97 656 mismatches, with its no-word arm dropped 75 447, over the same 2 396 745 strings.

## Figures

- `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh`: `MODE: SCOPED -- 3 script(s) run, 38 scoped out`; `7 TEST SCRIPT(S) PASSED; 36 SCOPED OUT AND NOT RUN` (features_surface, entities, doc_claims plus run_always).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Equivalence: a script compiling `^[\s\W]*(\{\w+\}[\s\W]*)+$` and `_sp_only_slots`'s body, comparing them over all JSON strings of the 7 catalogue files and over `itertools.product("{}a_ :é\n", repeat=L)` for L in 0..7: 0 mismatches over 2 396 745 strings; catalogue flags `[]` and `[]`. Not landed in the tree: it would carry the flagged regex back into a scanned path.
- Base timing: `re.compile(r"^[\s\W]*(\{\w+\}[\s\W]*)+$").match` on `"{{0}}"*5000` 0.0011 s, `+"x"` 0.0010 s.

## Red checks

- code-scanning alert 74 (py/redos): the regex it flags is removed by this diff. The cheapest detector is the CodeQL analysis that raised it; it is not in the local gate. No cheaper detector is built.

## Forward-carry

none

## Friction

- brief-source: stale: the brief's step 1 states the regex backtracks exponentially on `"{{0}}"` repeated; at the base it matches 25 000 characters in about 1 ms, so the timing test cannot fail first and the arms' predicate check carries the proof. Carry: dismissed: the alert is cleared by this diff; the measurement is recorded above.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

