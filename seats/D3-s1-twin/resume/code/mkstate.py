p="state/STATE.md"; s=open(p).read()
head,rest=s.split("## Where things are",1)
new=head+'''## PAUSED since Fri 2027-01-01 21:25 UTC by the owner's order (both machines serve the fixing phase)
No process of this search runs anywhere. Nothing is half written: every row comes from a run that ended by itself.
- Done 194 of 7,529 sites against their recorded script (173 killed, 21 let live: 9 of those killed by another script,
  12 with the follow-up open). 0 finding candidates. Left: 7,335 sites. 589 further sites have no recorded killer.
- What is left, in order: resume/left.tsv (place in the order, run or follow, scripts, site).
- Seed: resume/order.json is the one random order, Python's random.Random(13) over the sites; do not draw it again.

### To resume, on any Linux machine (resume/ on the s1-twin ref)
1. `git clone` the repository, full history; `git fetch` the four refs. Python 3.14.11 with the packages of the suite's
   venv (requirements as in CI; the two machines used so far had identical versions).
2. Code: resume/code/*. Machine paths are replaced by words; put yours back with one sed: @ROOT@ (bin/, work/, repo/,
   venv-ci), @TREES@ (worker trees w0.., tmp0..), @BOX@ (parent of both), @SECOND@ and @SECONDVENV@ (second machine),
   @FIRSTHOST@/@SECONDHOST@ (ssh names), @SCRATCH@/@OWNER@/@CLONE@ (local folders, a clone to push from), @MAIL@.
3. Data into work/: order.json, sites.json.gz, data.tar.gz (base.jsonl, seatmap, early, ctrace/, trace/, jobs/ with the
   comparison rows), and rows.jsonl = the four parts' seats/D3-sN-twin/rows.jsonl together (the order of lines within a
   part matters, the last row of a (site, script) wins; the parts do not overlap).
4. `bash bin/trees.sh w 0 16` makes the trees; `python bin/pass2.py report`; `python bin/left.py work/left.tsv`.
5. `python bin/pass2.py start 16` (forked runs, needs step "proof" below finished) or `bash bin/start.sh` (plain.py only).
   Move plain.CUT to the new cut first. Push with push_rows.py; hourly2.sh does it every hour.

### Proof of the forked runner: not finished
49 of 49 plain-judged sites equal (18 of them never executed by their script; those count as let live), against plain
10,289 s the fork took 4,903 s; all its null forks clean. Covered: features_actuation, _dhw, _model, _surface,
finite_boundary. Owed before use: at least 60 sites in all, and features (88 plain-judged sites) and features_plan, which
are not covered yet: `bash bin/ckcmpn.sh features 3 4 7 12 13 14`, `bash bin/ckcmpn.sh features_plan 5`, `ckshow.py`.
entities: one self-test is red in any run but `python entities.py`, so a fork that lets a site live there is rerun plain.

### d3memo.py: does not pay yet
It records almost nothing: it takes lazily filled module state for a patch. `__slotnames__` in valve_store is fixed;
`thermal_learning` is the next one it names. Delete memo/ before recording again. Without memo/ready it is not used.

### Second machine: 14 of 16 sites equal
Both differences are features_actuation runs cut off by the time limit (killed on the first machine, over 2,018 s there).
pass2.py now gives it 8 times the limit and no big script. Not proved on 40 sites yet; no row of it is in the data.

### Speed, measured
Old runner, 16 processes: 68 sites an hour. features.py killed 865 s, let live 2,200 to 2,650 s; features_plan 726 s and
2,000 s. The fork is estimated at 690 core-hours for the whole first pass, the plain runs at more than 1,000.

## Where things are'''+rest
open(p,"w").write(new)
