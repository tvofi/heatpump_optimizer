Fix review: merge fea8c79dcf64129c41f027abb0e9efe1a55b0ae7

bus-nonce: 7e748f7ba4d6194836f5046f155eb1e7

Delta only, against the block at 0dfab8833791a5e0c431bde246871562edd01acf (probe/pre-4862-r5-0dfab883): a merge of main 29be5a78490e575a46c17cc2798f3d868a6f12c8 (8bd50f1ff1) and one commit on it.

## The block: cleared

`dev/audit/config/scopes.json` is main's file byte for byte and has left the diff. `check_scopes.py --repo .` at this head: rc 0, every D5 seat is under its cap of 4500 (highest s2, 4489).

## The merge

`git show --remerge-diff` shows one hand change, taking main's `scopes.json`. The other 12 files keep their patch id against main, so the counter code is the code reviewed before.

## The new commit

Three rows in `tests/arch_score.py` and one sentence in `ABOUT.md`; no counter code.

- The namespace row answers the surviving mutant. With the `SimpleNamespace` role built without `common.built`, a hub two namespaces deep goes from 1 to 0, and so does one three deep. One namespace deep stays 1.
- The other two rows read as they say: a store one attribute deep 1, two deep 0. All my programs read 0 with a plain object.

## Not run

`tests/arch_score.py` stored and whole, `tests/entities.py`, `check_scopes.py --self-test` (stopped at a time limit), the suites, the body's mutant sweeps. pending-ci: gate

## Notes

Note: any-depth: `ABOUT.md` now says a store through a name for the inner object is followed. One form is not: `k = _Keep(_Keep(None)); i = k.cb; i.cb = HUB; k.cb.cb.x = 1` reads 0. Read back through `i`, or with `i` named before it is put into `k`, it reads 1. It is the two-deep residue the same sentence names.
Carry: dismissed: a narrow form of residue the sentence already names

Note: harness: D5 seat s2 stands at 4489 of 4500 units, so a merge of main that adds a few files to it can turn `check_scopes.py` red. A new head needs that check again.
Carry: dismissed: passes at this head, and the check is run on every head

Note: code-owned: `expected.json` still moves `rt_11_params_kwargs_bag` from NULL to WORSENS, as disclosed in the body. Accepting it is the code owner's decision.
Carry: dismissed: disclosed in the body for the code owner
