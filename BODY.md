The merge-main bot pushed `ci: merge main` onto a head that held a merge verdict, which moved the head off its verdict. #4224's verdict is at 0954f066 and the bot's 97e37098 landed on it twelve minutes later (`gh api repos/tvofi/heatpump_optimizer/pulls/4224/commits`). The bot now reads the merge verdict at each head the way the train's queue admission reads it (`merge_train.py posted-verdict`). A head that holds one is left untouched (`skip-verdict-held comment <id>`) and absorbs main at its merge turn instead. An unread verdict also leaves the head alone (`skip-verdict-unread`). A head with no merge verdict, or with one at an older head, merges exactly as before.

Brief item (2) already held at the base: the workflow's "Install main's merge drivers" step runs `ledger_merge.py --install` and `env_drift.py --install-merge-driver` before `merge_main_bot.py run`, and `plan_one` merges with them (`merge_tree` with no `text_only`). This diff changes neither.

Brief item (3) already held at the base, for the push paths the bot has. `decide` pushes only when git's text merge conflicts, every conflict is on a driver path, and the drivers resolve all of them. GitHub's DIRTY alone, with no text conflict, gives `skip-no-text-conflict` (self-test row "a DIRTY head git's text merge does not conflict on"). The bot has no "red main fixed" push path, and this diff adds none, because adding one would mean more absorbs. That reading is raised on this seat's stop channel.

Brief item (4), the blast-rank batch order in `merge_train.py`, is NOT in this diff. The prototype it ports (r11/proto/merge-order/merge_order.py and its replay) is in the orchestrator's state directory. It is on no origin ref (`git ls-remote origin | grep -i merge-order` prints nothing), so this seat cannot read the blast-rank rule to port it. That is this seat's stop question.

## Head

ac7794bbed4a87273d67d48de0c2287ec3729d31, cut from 06ec32cd4eb813ca492a43e1ff22a73c467993b7; origin/main 06ec32cd4eb813ca492a43e1ff22a73c467993b7 at 2026-12-12T18:09Z.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 06ec32cd4eb813ca492a43e1ff22a73c467993b7...HEAD --mutant 'tools/pr/merge_main_bot.py:249 LINE_REVERT' --cmd 'python3 tools/pr/merge_main_bot.py --self-test'` (plan_one's signature reverted to the base's, with no `verdict` read):
PROOF tools/pr/merge_main_bot.py:249 LINE_REVERT: killed by tools/pr/merge_main_bot.py, which the diff changed; green on the head and on an inert edit

Failing test first: the self-test rows were committed against the base's `decide`, which reddened with `TypeError: decide() got an unexpected keyword argument 'verdict'`.

The full draw (`mutant_run.py --diff 06ec32cd...HEAD --path tools/pr/merge_main_bot.py --cmd '<self-test>'`) leaves two survivors on production lines:
- `merge_main_bot.py:243 RETURN_DEL` (merge_verdict's final `return None`): an equivalent mutant, because the function then returns None implicitly. The unread rows of the self-test (rc 2, a traceback, unreadable comments or bus, an undecidable stale verdict, rc 0 with no VERDICT line) pin the value.
- `merge_main_bot.py:296 CONST_SWAP` (`fetch: bool = True`): an existing default, not changed here. It is drawn only because `run=None` was appended to the line.

The other survivors are on the self-test's own lines (a `check(...)` call deleted, or a fixture constant changed).

## Unpinned sites

`merge_main_bot.py:243 RETURN_DEL`: equivalent (implicit None), no killing check exists. `merge_main_bot.py:296 CONST_SWAP`: an existing default, the value unchanged by this diff.

## Null control

- Self-test: `decide(**base, verdict="")` is `merge`, as `decide(**base)` was at the base. In `plan_pr`, the same settled head with a verdict at another head (`VERDICT <m1> ...`) is `merge`, while the same head with its verdict at that head is `skip-verdict-held comment 7612009375`.
- Live, over every open pull request (`merge_verdict` per `pulls?state=open` head; command in Figures): every head reads `''` (no verdict held), so none is skipped today and none reads unread. #4224 reads `''` at its head ccb62e64 because its verdict names 0954f066. The same read at 0954f066 is `comment 7612009375`, which is the push the bot would have refused.

## Figures

- `python3 tools/pr/merge_main_bot.py --self-test`: 72 checks, 0 failed at ac7794bbed4a87273d67d48de0c2287ec3729d31 (base: rows absent; the first verdict row raises TypeError).
- `python3 -c "import sys; sys.path.insert(0,'tools/pr'); import merge_main_bot as b, json, subprocess; [print(p['number'], repr(b.merge_verdict('tvofi/heatpump_optimizer', p['number'], p['head']['sha']))) for p in json.loads(subprocess.run(['gh','api','repos/tvofi/heatpump_optimizer/pulls?state=open&per_page=100'],capture_output=True,text=True).stdout)]"`: 22 open pull requests, 22 read `''`, 0 held, 0 unread (null control: the same read at #4224's head 0954f066 is `comment 7612009375`).
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D`: `MODE: SCOPED -- 0 script(s) run, 41 scoped out`. The changed file's check is its own `--self-test` (instrument-self-tests).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.

## Red checks

none

## Forward-carry

- Brief item (4), blast-rank batch ordering in `tools/audit/seat/merge_train.py` ported from the merge-order prototype, is unbuilt here because the prototype is not on origin. It waits for the orchestrator's ruling, asked on this seat's stop channel. Carry: R11-TRAIN-THROUGHPUT-P2

## Friction

- brief-source: unclear: the brief's item (4) cites a prototype kept outside the tree and on no origin ref, so a cloud seat cannot read the rule it is to port. Carry: R11-TRAIN-THROUGHPUT-P2

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
