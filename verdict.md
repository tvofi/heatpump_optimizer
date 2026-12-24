Fix review: merge 9033feddf21fa6bd98c722fcf04b669869e7abe8

bus-nonce: cbf96a1cc5bc94576e3a6c218212f510
pending-ci: gate

Delta review of d9816a94a5bb..9033feddf21f, the repair of this reviewer's block at d9816a94 (`probe/pre-4888-d9816a94-local2`). The delta is one file, `tests/harness_headers.py`, 27 lines added and 6 removed. What stood at d9816a94 is carried.

## The block is resolved (`ev/delta.txt`)

- **The null control of `inline_walk_line` passes again.** The same small tree and the same call give rc 0 at this head and rc 1 with the blocked head's file.
- **The refusal beside it works for the right reason again.** A drifted copy in that tree gives rc 1 and names the file.
- On the whole tree the scan is rc 0.

## How it decides

- A tree with no `.git` counts as a partial copy: a missing exempted file or an empty corpus is not refused there. A checkout still refuses both.
- **A linked worktree keeps the strict check.** Its `.git` is a file, and the code asks whether it exists, not whether it is a directory. Driven in a real worktree and on a planted one.
- Defects in the files that are present are still refused in either kind of tree.
- Six mutants of the new lines: five are caught by the two new self-checks. The sixth is the note `worktree-unpinned` below.
- `tests/comment_ratchet.py` and `closure.py no-copies` pass at this head. GitHub's `governance / policy-docs` passed at this head too; run here, `policy_lint` found 0 errors in 58 files and then ended rc 1, because a timing fixture of its own timed out on this loaded machine. It merges with main f9d635d9 without a conflict.
- GitHub's checks at this head: none has concluded red but `gate`, which says that no run had judged the head yet. The others shown as failed are cancelled runs.

## Not run

- `prepr.sh --self-test` as a whole, `tests/harness_headers.py` in full, `tests/entities.py` and the gate. No cloud run exists on this tree. pending-ci: gate
- The closures run (`ciproxy/batch-r12-w2b-a19c1343-f`) had no result when this was written. This change makes `tests/harness_headers.py` read 1772 Python files under `dev/audit/` from a child process, where its recorded closure holds 242. Whether the recording stands is for that run, or GitHub's closures job, to say. pending-ci: closures

## Findings

- Note: silent-skip: on a tree without `.git` the scan skips two of its refusals and prints nothing, so an export with no harness at all reads as a pass. No gate runs on such a tree. One printed line would tell the two apart. Carry: R12-GOV-scan-coverage
- Note: worktree-unpinned: the self-checks plant `.git` as a directory only. Asking for a directory instead of existence leaves both green, and a linked worktree would then lose the strict check. Carry: R12-GOV-scan-coverage
- Note: split-literal, from the earlier verdict: the repair before this one splits one exemption key; a later one of that shape turns the check red again. Carry: dismissed: it fails loudly, with the remedy beside the table
- Note: contract-scan-gap, from the earlier verdict: thread pins set after a numeric import pass when that import sits in a module-level `try:` or goes through `importlib`. Carry: R12-GOV-scan-coverage
