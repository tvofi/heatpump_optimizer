head=797a89912b9883bb65dfe0b0d90d90f064c17640
target=797a89912b9883bb65dfe0b0d90d90f064c17640
main=00464f7d189530109b083af32c4485c156c2e817
merged-tree=ddfff8ac1b608c9679ca9bf5ef2f7b0f39e46d31
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: .github/workflows/tests.yml changes the gate itself); "1 TEST SCRIPT(S) FAILED": tests/entities.py (999s)
selftests rc=1 85 selected steps (selftest_scope.py select --base 187d6b2c --head 797a89912b9883bb65dfe0b0d90d90f064c17640), 86 run incl. launch; failed: corpus-mirror (rc 1)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (printed only; log not included)
VERDICT: FAIL

Notes (seat, not CI):
- entities.py failed on hb:positive_control (try 3 of 3): "sampler rc=0 names it: False", py-spy "timed out after 0.5 seconds". That is a wall-clock sampler timing check; this seat ran the 85 self-tests and the gate concurrently on 4 cores, so load is a plausible cause. NOT re-run in isolation.
- corpus-mirror failed on "mutant token bucket waited" (a timing mutant), same concurrent-load caveat. NOT re-run in isolation.
- The self-test steps were run by a seat-written runner from the workflow's run: text; step-level env: entries are not carried.

--- last 60 lines of tests/entities.py failure region (run.log 12525-12535) ---
  ..   hb:positive_control|   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 707, in run_until_complete
  ..   hb:positive_control|   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 678, in run_forever
  ..   hb:positive_control|   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 2057, in _run_once
  ..   hb:positive_control|   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/events.py", line 94, in _run
  ..   hb:positive_control|   File "/tmp/wt4179/tests/nightly_ha.py", line 2022, in _hb_spin
  ..   hb:positive_control| sampler did not run: TimeoutExpired: Command '['/tmp/tmpbobh546h/py-spy', '13537']' timed out after 0.5 seconds
  FAIL hb:positive_control  [a 600 ms spin read as 742.1 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  ..   hb:positive_control| stall >= 216 ms; loop thread:
  ..   hb:positive_control|   File "/tmp/wt4179/tests/entities.py", line 20871, in <module>
  ..   hb:positive_control|   File "/tmp/wt4179/tests/entities.py", line 20856, in _hb_spy_run
  ..   hb:positive_control|   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run

--- corpus-mirror log, last 60 lines ---
ok   mutant killed: archive boundary, zipfile's own (by 'its deflate stream is corrupt is recorded as refused')
ok   mutant killed: memory is the host's (by 'memory running out')
ok   mutant killed: unreadable member (by 'a member that cannot be read')
ok   mutant killed: unreadable archive (by 'open as no archive')
ok   mutant killed: host write raised (by 'a write fails with no OSError')
ok   mutant killed: host write not a rule (by 'its file system is full')
ok   mutant killed: partial removed (by 'what was written before it is removed')
ok   mutant killed: partial of a refused removed (by 'a member that cannot be read')
ok   mutant killed: read once (by 'a later pass downloads none of them again')
ok   mutant killed: host failure caught (by 'its file system is full')
ok   mutant killed: memory failure caught (by 'memory running out')
ok   mutant killed: host failure is no answer (by 'its file system is full')
ok   mutant killed: kept answer listed (by 'still lists it not_reached')
ok   mutant killed: an archive of no file (by 'archives null: nested files')
ok   mutant killed: name cap (by 'past the length cap')
ok   mutant killed: name at the cap (by 'one at the cap extracts')
ok   mutant killed: refusal recorded (by 'is recorded as refused')
ok   mutant killed: no answer is asked again (by 'is read again by the next')
ok   mutant killed: an answer is kept (by 'reads no answered unit again')
ok   mutant killed: refused is an answer (by 'a refused archive is an answer')
ok   mutant killed: gone is an answer (by 'an asset found gone is an answer')
ok   mutant killed: an error is no answer (by 'is read again by the next')
ok   mutant killed: judged whole (by 'nothing of them is extracted')
ok   mutant killed: site prefix (by 'stays on the site's own prefix')
ok   mutant killed: owner-only files (by 'the files are owner-only')
ok   mutant killed: new pass (by 're-reads every list')
ok   mutant killed: pages of a shorter list (by 'counts only the pages this pass')
ok   mutant killed: S2 depth one (by 'one depth-1 fetch of main')
ok   mutant killed: S2 main only (by 'one depth-1 fetch of main')
ok   mutant killed: S2 fetch failure (by 'a fetch of main that fails')
ok   mutant killed: S3 open asked (by 'asks open items only')
ok   mutant killed: S3 closed dropped (by 'asks open items only')
ok   mutant killed: S3 re-read each pass (by 'present state again')
ok   mutant killed: S4 open alerts (by 'ask open alerts only')
ok   mutant killed: zip extracted (by 'extracted once')
ok   mutant killed: scope line (by 'exactly one current state line')
ok   mutant killed: scope cursor (by 'resumes nothing')
ok   mutant killed: scope corpus cleared (by 'resumes nothing')
ok   mutant killed: scope manifest reset (by 'leaves a manifest holding none of them')
ok   mutant killed: wiki depth one (by 'one depth-1 fetch of the wiki's HEAD')
ok   mutant killed: review-thread body (by 'review-thread comment node asks body')
ok   mutant killed: prune after S2 (by 'not the first pass's tip')
ok   mutant killed: prune run (by 'followed by a gc --prune=now')
ok   mutant killed: prune failure reported (by 'a gc that fails is exactly one not_reached line')
ok   mutant killed: prune exit code read (by 'a gc that succeeds is none')
ok   mutant killed: wiki pruned (by 'then its prune')
ok   mutant killed: assets kept dropped (by 'dropped from the kept answers')
ok   mutant killed: asset files dropped (by 'dropped from the kept answers')
ok   mutant killed: releases drop gated (by 'a failed releases list')
ok   mutant killed: issues drop gated (by 'a failed issue list')
ok   mutant killed: releases kept said (by 'a failed releases list')
ok   mutant killed: issues kept said (by 'a failed issue list')
ok   mutant killed: list failure recorded (by 'a failed releases list')
ok   mutant killed: list failure ends the walk (by 'stays failed on a resume')
ok   mutant killed: list failure read (by 'a failed releases list')
ok   mutant killed: list failure reset (by 'the next whole list drops again')
ok   mutant killed: scope cursor reset (by 'resumes nothing')
corpus_mirror self-test: FAIL mutant token bucket waited
/tmp/wt4179/tools/audit/seat/corpus_mirror.py:245: UserWarning: Overlapped entries: 'a' (possible zip bomb)
  with zf.open(info) as src:
