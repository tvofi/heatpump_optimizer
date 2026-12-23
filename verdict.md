Fix review: blocked 553bac3081c7490540637dc43bfebc8ce7971623 class-open: bus.sh append_commit, origin_scan.py amended ref, content_guard.py stale tracking ref
pending-ci: gate

Round 1, full, of PR #4899 (R12-OWNER-HOME-PATH), at the head above; authored code head 760bd7e07932b439063ba5199f3bc133231ad121. The head had not moved when this was written. The brief gave no bus nonce. The probes under ev/ are the reviewer's own; the group has no finder's harness. Each pushes only to a local bare repository, and every home path in them is made up.

## Blocking

1. **`bus.sh` does not read what it publishes.** `append_commit` (tools/audit/seat/bus.sh:550) calls the guard with `--ref` and `--message` only, never `--commits`, so the evidence tree is not opened. The body says "each guarded script reads content", the root-cause record says "every guarded script reads content" and names the bus evidence trees as the first gap, and instruments/content_guard.py.md lists `bus.sh` as a content caller. ref_privacy.py's own "WHAT IT DOES NOT CATCH" says the opposite. Measured with the head's own `append_commit` (ev/bus_arm.sh): with no hook in the clone the planted line is SENT; with the hook installed it is refused; with the hook installed but a checkout older than this PR it is SENT. Control: the guard with `--commits --strict` refuses such a tree, rc 3. Where the hook does run it is not strict, so an address or an archive in evidence is not read either. Repair: pass `--commits "$c" --strict` there. By reading only, `ci_probe.py`, `cloud_dispatch.py` (both of its pushes), `stamp.py` and `prepr_receipt.py` are also `guarded` in PUSHERS and do not call content_guard.py; the body names no enumeration rule, so each needs the read or a stated disposition.
   Carry: R12-OWNER-HOME-PATH
2. **`origin_scan.py` clears a leak that is still published.** A finding is kept only if the OLD TIP is an ancestor of the new one, and the old tip is also passed as known. Measured (ev/probe.out, S1 and S2): a branch holds a leaking commit and a clean commit on top, and is reported. Amend the top commit and force-push, or move the branch back to the leaking commit: the next pass prints nothing and exits 0, while the leaking commit is still reachable on the remote. A scan with fresh state reports both cases. The contract in instruments/origin_scan.py.md is that a line stands until the ref is gone, is rebuilt without the text, or is accepted. Repair: when the new tip does not descend from the old one, judge it against main alone; add both cases to the self-test.
   Carry: R12-OWNER-HOME-PATH
3. **The hook lets a rebuilt branch's old commits go out again.** `tracked()` checks that the remote still has a branch of that name, not that it still holds the tracked commit. Measured (ev/probe.out, last line): the remote branch was replaced by a clean commit, this clone's tracking ref still names the leaking one, and pushing the leak to a new branch is SENT. Rebuilding the branch is the remedy the hook itself prints, so stale tracking refs in other clones are the expected state after a cleanup. This is the case the PR closes for tags. The module text says it charges what "no ref of that remote holds". `ls-remote` already returns the live shas. Repair: let a tracking ref vouch only if its commit is the live tip or an ancestor of a live tip this clone has.
   Carry: R12-OWNER-HOME-PATH
4. **One listed word in a file exempts every listed word there, untested.** `charge` drops each `listed-word` hit in a file that held any listed word at the commit the push builds on. Measured (ev/probe.out, W): adding a second, different listed word gives no hit; the same file without the earlier version gives 2. The scan uses the same function, so a file on main that holds one word is exempt in both. The module text says a new line is charged. Two mutants survive: removing the exemption, and applying it to every file whenever there is any earlier version. Repair: compare by word, or document the exemption; test either way.
   Carry: R12-OWNER-HOME-PATH

## Notes

- Note: mutation: three more reviewer's mutants of content_guard.py survive its self-test: the pushed ref's remote sha not used as known, file names not judged, and a refused path echoed instead of withheld. The last would print the private value in the refusal.
   Carry: R12-OWNER-HOME-PATH
- Note: refusal-text: a line with a NUL byte that matches a class makes `git grep -f` fail, so the refusal reads `CONTENT unreadable git grep` and names no path. It fails closed. A CRLF line main already holds is charged again when its file is edited, because `on_main` compares with the carriage return; also closed, but a false refusal.
   Carry: R12-OWNER-HOME-PATH
- Note: hook-install: session-start.sh discards the installer's output, so a clone with a foreign pre-push hook gets no guard and nobody is told.
   Carry: R12-OWNER-HOME-PATH

## Confirmed

- Mutation proof: all eight edits named in the body turn the named check red (ev/mutants.out for seven; the ref_privacy.py one was run in a second worktree: 164 checks, 1 failed, the named one).
- Self-tests at the head pass: content_guard, origin_scan, ref_privacy (164 checks), state_docs, beat_jobs (376), roster_edit (327). `ref_privacy.py --check`: 0 refused.
- UTF-16, CRLF, URL-encoded and gzip content, a symlink target, a push by URL and a push from a subdirectory are all read.
- VERSION, the manifest, the notes heading, the claim files, the goldens and the budgets are untouched. The head merges cleanly into origin/main.

## Not done

- `env_drift.py --all` had not finished; no result is claimed. The diff touches no production file, fixture or claim file.
- CI: only `prelude` and `cancel-superseded` were listed, both queued.

RESULT blocked: 4 blocking items, 3 notes
