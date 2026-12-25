Fix review: merge bfaf0b2ea6ccdf432a0a68cfd57d4fe8470a619c

bus-nonce: 34bc5fb7234b5c1abf645298bb4c93d9

pending-ci: gate

Delta only, against the merge verdict at fea8c79dcf64129c41f027abb0e9efe1a55b0ae7: a merge of main 4c8394524d74a8aa1228baface554ea3921ca99e (8ac90ec13689cdc9dd9f2adb99d9c4f187c30f2d) and one commit on it. No production file.

## The merge

The pull request holds the same 12 files, and each keeps its patch id against main.

## The commit

- `tests/arch_score.py`: a clause that asked for `ast.Num` inside a loop over the ast module goes. I ran the loop with and without it. On Python 3.12.14 and 3.13.15 the old form stops with "dictionary changed size during iteration" at its first read, which is what the closures job met; read a second time in the same process it gives the same 27 classes as the new form. On 3.14.7 both give 29. So the clause left nothing out, and the check is as strict as before.
- `tests/closure.py` and `tests/closures.json`: `tools/audit/archscore/ABOUT.md` is no longer inert and stands in the closure of `tests/arch_score.py`. That is right: the check "ABOUT.md prints the reach table" reads the file. It is the only Markdown file in that folder. A change to it now selects `tests/arch_score.py` alone, no tracked file is left unclassified, and a control under `tools/audit/seat/` is still inert.

## Not run

I ran `tests/arch_score.py --smoke` on Python 3.13: exit 0. When this was signed GitHub's checks on this head showed no red, with `tests / fast (3.14)` still running.

Not run by me: `tests/arch_score.py` whole, `tests/closure.py` selftest and its check over a recording, `tests/entities.py`, the suites. `check_scopes.py` did not finish here within its limit; the governance job that runs it passed at 8ac90ec13689cdc9dd9f2adb99d9c4f187c30f2d, and this commit adds no file. pending-ci: gate

## Notes

Note: code-owned: `expected.json` still moves `rt_11_params_kwargs_bag` from NULL to WORSENS, as the body says. Accepting it is the code owner's decision.
Carry: dismissed: disclosed in the body for the code owner
