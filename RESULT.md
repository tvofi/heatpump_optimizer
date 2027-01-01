Fix review: request_changes 5ce30743b18ed94128e6546605964264c73648b7 architecture-unsound: the record branches share a name with a branch main rewrites each night; one reader finding sent to the dispatcher; step 4 is not approved

Round 1, group R13-GATE-test-box. Judged: the eight commits after dce92da203c5. Nothing decides a merge by a record at this head; that claim holds.
Docs: none owed.

**Must change**
1. **The name `record/` is taken.** `nightly.yml` on main force-pushes `record/autofix` each night (lines 1198 and 1319), and that branch is on origin now. The GitHub rule this change asks for, no update and no deletion on `record/**`, would make that job fail; without the rule every record is refused. Give the records a name of their own. `testbox/<pr>/<head>/<n>` is free: no branch or tag on origin, no text on main outside dev/audit. Tried in a copy by changing `place`: a record under the old name only is refused as `none`, one under the new name is taken. Wanted: that change, a self-test case for a true record under another name, and the new name in the module text, the push registry and the body.
Carry: R13-GATE-test-box
2. **One fault in the reader**, sent to the dispatcher and not described here. The repair is one line with one self-test case; tried in a copy, it holds.
Carry: R13-GATE-test-box
3. **The writer publishes more of the box than it says.** `leak` stops home paths, temp roots, mail addresses, tokens and a private key. In my run it published a log with the machine's host name, a path under /root or /srv, a `NAME=value` line of the environment, and a commit whose author name held the user and host. The same rule forbids deleting a record, so a leak stays. Wanted: refuse the host name, the writer's own folders and the key's path; fix the commit's author and committer name; say in the text that environment values are the box service's to keep out.
Carry: R13-GATE-test-box
4. **It may not merge before step 4 is approved.** It decides nothing, so it is safe. But nothing calls it, its design is at `revise`, and a changed or dropped step 4 would leave about 760 lines without a use (362 program, 399 self-test). By the brief's own condition that is not sound to merge now. Building it on a branch is fine: it is two files, one step, one registry entry and one table entry. Wanted: the body says "merge only after `Design review: approve` of step 4, with R13-GATE-one-door", not only "just before" it.
Carry: R13-GATE-one-door
5. **Who sets it up.** The body and module text say the owner puts the key and the rule in place. By the dispatcher's word the lead does both for the owner, and only once step 4 is approved. Where the private key lives is open. Wanted: the text says these three things.
Carry: R13-GATE-one-door

**Run by me** (throwaway keys, real branches in a throwaway origin)
- Who calls it: only its self-test, the workflow step, the push registry and the read-set table name the program.
- Key absent, empty, malformed, a private key, or brought by the head: refused. Two keys in the file: only the first counts. Key taken away and put back: refused, then taken.
- Refused: a true record at another head, after a change of base branch, and under a second number; a cut log under a true signature; a link; a submodule; 15 odd spellings of the JSON (double key, NaN, Infinity, 4,000 and 5,000 digits, BOM, UTF-16, deep nesting, look-alike letters); signatures over a SHA-256 or SHA-512 digest, Ed25519ph, one byte more, zeros, and the shifted-S form.
- Two true records with their own numbers: the newest counts. No time is held in a record, so a wrong clock changes nothing.
- Self-test at this head: 131 checks, 0 failed, on macOS with OpenSSL 4.1.0 and on Linux with 3.5.10 (36 s there). It fails on each of my four planted faults: update rule not asked, zero checks green, base anywhere, privacy not asked.
- `selftest_wiring.py --check`: 187 of 187 wired. The step runs in `instrument-self-tests` on `pull_request`, and neither the step nor the call from ci.yml passes it a secret.
- `prepr.sh --body-check` at this head: 0 errors. Joins main at 33fe6194ce6a without a conflict.

**Notes**
- Note: macOS's own openssl (LibreSSL 3.3.6) cannot make the key, so the self-test ends in a traceback there, not in a sentence. Carry: R13-GATE-test-box
- Note: the key is read from the pull request's base branch, which need not be main; the text says main. Have `read` refuse any base but main, or say why not. Carry: R13-GATE-one-door

Not run: the whole suite, the mutation table, the step in Actions. The 192 of 196 mutants are the fixer's count, not re-derived.
