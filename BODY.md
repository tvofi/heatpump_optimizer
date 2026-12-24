R12-OWNER-HOME-PATH, second part: the names a push publishes are read, as its content is. Follow-up to #4899, under the same owner order of 2026-12-23, so exempt from the round's instrument freeze.

- **`tools/audit/seat/content_guard.py`:** the name of every path a commit adds is judged, whatever the file holds. The pre-push hook also judges the name of every ref it writes. A deletion is let through.
- **`tools/audit/seat/origin_scan.py`:** the name of every ref on origin is judged at each pass, whether its commit is new or not. Beat row `origin-scan` raises the line.
- **What it prints:** a refused ref name is never spelled. The hook prints `REF-NAME <class> (name withheld)`; the scan names the commit instead.
- **Instrument pages** of both files say the same.

No code-owned path, no production code, no test script, no budget row and no claim file is touched.

## Head

`2396ff814826cb22fe12169d346436bae00ce485` is the reviewed `8b28613ae1c6eda72b93ee61b5413ad1635576ae` with one merge of origin/main `4230235afbe0edc4e69dd97d00a50e8d09b10683`, which holds #4899. No hunk was resolved by hand. The diff against main is, byte for byte, the reviewed commit's own diff, so the review verdict carries.

## Mutation proof

Each line taken out in an export of this head; the self-test named reads it, and the unedited head passes both.

- the names of added files not read: `content_guard.py --self-test` fails `name: a leaking name on content main holds` and `name: the second name of one new blob`.
- the name of a pushed ref not refused in the hook: `content_guard.py --self-test` fails `hook: a ref whose own name is the finding is refused, and the name is not in what the hook says` and `hook: one such name among plain ones`.
- the names of origin's refs not read: `origin_scan.py --self-test` fails `a ref whose own name is the finding is named by its commit, never spelled, though that commit was judged before`.

## Null control

Each case has its plain-named twin in the same self-test: the same blob, the same empty file, the same merge, the same root commit and the same push under a plain name all pass. A commit on top of a published name is not charged for it. Each control pushes only to a bare repository it makes, with `GIT_ALLOW_PROTOCOL=file`.

## Figures

At `2396ff81`, on macOS, 2026-12-24, each rc=0:

- `python3 tools/audit/seat/content_guard.py --self-test`
- `python3 tools/audit/seat/origin_scan.py --self-test`
- `python3 tools/audit/seat/ref_privacy.py --check` (37 files with a push site, 0 refused)

CI has not run on this head, and `prepr.sh` is the opener's.

## Red checks

n/a: no check has run on this head, `gate` included, so none is red.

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
