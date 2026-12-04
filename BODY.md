Hotfix for main's red `governance / instrument-self-tests`. Its step "Show the pre-PR self-check refusing its own fixtures" fails 11 checks: "this script and these workflows pass the verdict (null control)" and 10 "governance.yml perturbed (...), with step 3e's run present, passes (null control)" checks.

Cause, confirmed: #4058 (326b7dc3ec) added `git show "${GITHUB_SHA}:${f}" > "${RUNNER_TEMP}/legal/${f}"` to `.github/workflows/release.yml`, which writes LICENSE and NOTICE into the release ZIP. 9b76fe6547 (#4062, R11-CARRY-PREDICT carry 8) taught `tools/pr/prepr.sh`'s pin reader that any `git show <ref>:<path> >` restores a file, and that only a classified `PINNED` source classifies it. Read that way, the release job is `unclassified .github/workflows/release.yml:release`, so every check that runs `pinned_verdict` over the real workflows is refused.

The fix is in the reader, because the reader's grammar is what is wrong. Carry 8 is about a ref other than the tree under test: the event base's blob, run under another name. `${GITHUB_SHA}` is the run's own commit, the tree the checkout already holds, so a `git show` of it restores nothing from a pin. Changing release.yml to get past the reader would leave the same false refusal waiting for the next workflow that reads its own commit. The exemption accepts only `${GITHUB_SHA}` or `$GITHUB_SHA`, with the closing quote either before or after the `:<path>`. Any other ref still counts as a mention, including a name that only starts with `GITHUB_SHA`. release.yml is unchanged.

- `tools/pr/prepr.sh`: the `git show` arm of `PIN_AWK` skips a line whose ref is the run's own `GITHUB_SHA`, and two self-test arms are added after the carry-8 fixtures.

## Head

6290ef7733738f8f990360a7ef8ebdede2bf32df. The merge base with origin/main is 53ff7caacbe4b5e1806c0df61f4209735a83f596, which was origin/main when this was measured.

## Mutation proof

Mutant: delete the new clause `&& $0 !~ /git show "?\$(\{GITHUB_SHA\}|GITHUB_SHA)"?:/` from the `git show` arm. Running the self-test's pin-reader block (from `WF=$(mktemp -d)` through "a diff touching only README.md still skips it") at the mutant gives `pass=40 fail=12`. The 12 FAILs are the 11 that main fails plus the new arm "a `git show` of the run's own `${GITHUB_SHA}` writes the tree under test, no pin".

## Null control

- At main (53ff7caacb), the same block gives `pass=39 fail=11`, and those 11 are the checks CI reports red. At the head it gives `pass=52 fail=0`.
- The new arm "and a ref merely prefixed GITHUB_SHA stays unclassified (null control)" passes at the head: `git show "${GITHUB_SHA_BASE}:tests/m.py" >` is still refused as unclassified.
- The carry-8 arms still pass at the head: a non-PINNED base `git show` is unclassified, and a PINNED of a foreign source stays unclassified.
- Running `PIN_AWK` in problems mode over `.github/workflows/*.yml` prints `unclassified .../release.yml:release` at main and nothing at the head.

## Figures

none

## Red checks

- `governance / instrument-self-tests` is red on main. It is not red on this branch's own commit. The red came from merge order, not from either PR alone. #4058 was green at its head 37113759a4, which did not contain the carry-8 reader. #4062 was green at its head e4a72505ae, which did not contain #4058's release.yml line. #4058 merged at 10:37Z and #4062 at 17:44Z, and #4062 was not re-tested against a base that contained #4058. A cheaper detector exists: run the selected self-tests on the merged tree before the merge (the train's re-test of a head whose base moved under a closure input, here `.github/workflows/**` in the `prepr` self-test's closure). Its standing cost is one scoped self-test run per merge whose base moved. That decision belongs to the root-cause seat; see `## Root cause`.

## Root cause

State (d): the process was sound and its preconditions changed underneath it. Each PR was tested against the base it had. The base moved between the test and the merge, and the moved part, `.github/workflows/release.yml`, is an input to the instrument that #4062 changed. Cost-test inputs: the defect cost one red required check on main plus this hotfix. A pre-merge re-test is priced at one `prepr` self-test run per merge whose base moved under that self-test's closure. The countermeasure, or a recorded refusal, is owed by a separate root-cause seat (`defect-root-cause.md`, "In parallel, and in a separate seat"). This fixer builds none.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
