R12-OWNER-HOME-PATH, second part: the names a push publishes are read, as its content is. Follow-up to #4899, under the same owner order of 2026-12-23, so exempt from the round's instrument freeze.

- **`tools/audit/seat/content_guard.py`:** the name of every path a commit adds is judged, whatever the file holds. The pre-push hook also judges the name of every ref it writes. A deletion is let through.
- **`tools/audit/seat/origin_scan.py`:** the name of every ref on origin is judged at each pass, whether its commit is new or not. Beat row `origin-scan` raises the line.
- **What it prints:** a refused ref name is never spelled. The hook prints `REF-NAME <class> (name withheld)`; the scan names the commit instead.
- **Instrument pages** of both files say the same.
- **`tools/pr/app_push.sh`, self-test only:** its stub `git` answers the guard's two new reads (`rev-list --stdin` and `diff-tree --stdin`), as it does the older ones: the commits add no file name to judge.

No code-owned path, no production code, no budget row and no claim file is touched.

## Head

`a1fdb7079a810a81877428e714ab34aaaf2d9582` is `2396ff814826cb22fe12169d346436bae00ce485` and one commit on top, which changes the stub `git` in `tools/pr/app_push.sh --self-test` and nothing else. The guard, the scan and both instrument pages are byte for byte those of the reviewed `8b28613ae1c6eda72b93ee61b5413ad1635576ae`.

## Mutation proof

Each line taken out in an export of `2396ff81`, whose guard and scan this head holds unchanged; the self-test named reads it, and the unedited head passes both.

- the names of added files not read: `content_guard.py --self-test` fails `name: a leaking name on content main holds` and `name: the second name of one new blob`.
- the name of a pushed ref not refused in the hook: `content_guard.py --self-test` fails `hook: a ref whose own name is the finding is refused, and the name is not in what the hook says` and `hook: one such name among plain ones`.
- the names of origin's refs not read: `origin_scan.py --self-test` fails `a ref whose own name is the finding is named by its commit, never spelled, though that commit was judged before`.

The commit on top is proved by the test that was red. `bash tools/pr/app_push.sh --self-test`, 238 checks:

- without it, as at `2396ff81`: 101 failed, first `a passing body, a clean tip and no open pull request: pushed and created`.
- with it: 0 failed.
- with only the `diff-tree --stdin` answer: 101 failed.
- with only the `rev-list --stdin` answer: 101 failed.

## Null control

Each case has its plain-named twin in the same self-test: the same blob, the same empty file, the same merge, the same root commit and the same push under a plain name all pass. A commit on top of a published name is not charged for it. Each control pushes only to a bare repository it makes, with `GIT_ALLOW_PROTOCOL=file`.

## Figures

At `a1fdb707`, on Linux, 2026-12-24, each rc=0:

- `bash tools/pr/app_push.sh --self-test` (238 checks, 0 failed)
- `python3 -I tools/audit/seat/content_guard.py --self-test`
- `python3 -I tools/audit/seat/origin_scan.py --self-test`
- `python3 -I tools/audit/seat/ref_privacy.py --self-test` and `--check`
- each self-test step of the job `instrument-self-tests`, the five it starts in the background included

## Red checks

At `2396ff81`:

- `governance / instrument-self-tests`: this change's own. The guard makes two `git` calls it did not make before; the stub `git` of the App push self-test exits 9 on a call it does not know, so the guard refused each push the test expects. The cheaper detector is `bash tools/pr/app_push.sh --self-test`, about one minute, run before the handoff.
- `tests / nightly-status`: not this change. It reads the scheduled nightly run 51476353030 at main `f9d635d`, whose `slow` job failed. The cheaper detector: none exists, the check only reports that run.

## Known limits

- `origin_scan.py accept` accepts a ref's name and its content findings at once, at that commit.
- The `standing` count that `seed` and `accept` print counts content findings only; the lines on the board hold both.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

