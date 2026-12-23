"""Writes VOTES.json and rows.tsv; argv[1] base tree, argv[2] main tree. Asserts each quoted sentence is present."""
import json, re, sys
from pathlib import Path
base, main = Path(sys.argv[1]), Path(sys.argv[2]); OUT = Path(__file__).parent
def norm(s): return " ".join(s.replace("#", " ").split())
def present(root, f, q): return norm(q) in norm((root / f).read_text())
C, S = "tools/audit/classes/", "tools/audit/seat/"
B, M = S + "bus.sh", S + "mutant_run.py"
R = []  # fid, file, line, quote, check, observed, verdict, kind, note
def r(fid, f, line, quote, check, obs, verdict="false", kind="text", note=""):
    R.append([fid, f, line, quote, check, obs, verdict, kind, note])
F="D5-s5-01"
for line,q,c,o,v,k,n in [
 (2,"as KILLED NULL is","spec mode on a red command","prints UNMEASURED NULL; no print emits KILLED NULL","false","text","line-2 unit, stale name"),
 (2,"`if cond:` / `elif cond:` becomes `if False:`","mutate_line","elif False:","unclear","text","pedantic"),
 (2,"(n to n+1, 0.0 to 1.0)","mutate_line on 2.5","5.0","false","text",""),
 (2,"none for a comment-, whitespace- or docstring-only change","CLI --list on a spacing-only diff","LINE_REVERT drawn","false","behaviour",""),
 (2,"reads the ADDED lines of the Python files the three-dot diff touches","CLI --list on a renamed and edited file","empty list, rc 0","false","behaviour",""),
 (268,"until none is left","_kill_family with a member that never dies","returns after 20 rounds","false","text",""),
 (284,"FORKCAP_RC (-2) is the session holding more than FORKCAP[0] processes","run_cmd on SIGINT/SIGHUP deaths","-2 and -1","false","behaviour",""),
 (345,"MUTANT_RUN_TIMEOUT_S, the overlay's","Bound with the env var","9 honoured; 'overlay' undefined","unclear","text","undefined term (C5/C2), not false"),
 (496,"Yield (file, head line numbers added, base texts removed) per -U0 hunk","first _hunks item","4-tuple","false","text","minor"),
 (589,"The names a module defines at its top level","_module_names","def inside if omitted; comprehension variable listed","false","behaviour",""),
 (606,"`module.attr` names in a base line whose module the head file imports from the tree","gone_names three import forms","plain import: []","false","behaviour",""),
 (633,"A comment-, whitespace- or docstring-only change draws none","CLI on same-length string and spacing diffs","string: no revert; spacing: revert","false","behaviour","the medium defect"),
 (681,"file and line order within each rank","diff_mutants two added lines","line order 1,2,1,2","false","text",""),
 (788,"The tracked files the killing command names","cmd_scripts with an untracked file","untracked.py returned","false","behaviour",""),
 (799,"head lines the mutant edits","probe_mutants spec changing line 1 only","[1,2,3]","false","behaviour","")]:
    r(F,M,line,q,c,o,v,k,n)
F="D5-s5-02"
for line,q,c,o,v,k,n in [
 (30,"refuses a head that carries no","dispatch at a rowless head","nonce minted; orphans also calls gh pr list","false","text",""),
 (154,"delivery_row.sh's self-test pins it here","delivery_row --self-test beside a changed ROW_DIR","6 checks, 0 failed","false","text",""),
 (169,"Every subcommand that moves a ref eventually posts through $POSTER","push-design with a recording poster","0 poster calls","false","text",""),
 (206,"pending (3) prints `bus: PENDING` and returns 3","review_gate pending + inherited green tip","REPAIR-OWED rc 5","false","text",""),
 (506,'post_verdict signs "<pr> <tree>"',"declare -f","sign call is in confirm_locked only","false","text","minor"),
 (525,"for every bus ref on the remote","snapshot over six families","design, design-verdict absent","false","behaviour","watch never reports them"),
 (924,"Nothing here reads CI, a row or a packet","dispatch-handoff --pr with stubs","1 gh call, 1 classify call; cloud_relay reads topic: records","false","text",""),
 (1025,"post_verdict refuses this too, but only after append_commit has moved verdict/<pr> off the","append_commit replay of the tip and of an older verdict","tip replay: no move; OLDER replay: ref moves","holds","text","finder tested only the tip replay"),
 (1235,"`open_pr.sh`'s two spellings","read open_pr.sh BR assignment","fix/T and fix/T-pr, never de-prefixed","false","text",""),
 (1283,"`dispatch` now refuses a head without its own $ROW_DIR/<N>.md","rowless dispatch; the fixture loop","mints; loop writes 7..54","false","text",""),
 (1381,"A raw commit on origin","body of raw()","no push; callers push the printed sha","unclear","text","pedantic"),
 (1934,"between append_commit's fetch of the bus ref and its read of the tip","order of git calls in append_commit","ls-remote precedes fetch","false","text",""),
 (2018,"every other call in this self-test sets it","count bus.sh calls without HPO_BUS_POSTER","the waiting-watch call omits it","false","text","trivial"),
 (2048,"a commit adding one top-level file","run mkc and diff","also deletes the parent's file","false","text",""),
 (2053,"a commit adding <dir>/<file>","run mkd and diff","also deletes the parent's file","false","text",""),
 (2215,"The row dispatch requires is the row open_pr.sh and update_pr.sh write","rowless dispatch","no row required","false","text",""),
 (2249,"name-status pairs... -> a check-runs response","positional parameters in chk","none; pairs are read from a file","unclear","text","pedantic"),
 (2314,"exercised on pull request 30 below","line numbers of dispatch 30 arms","all above the comment","false","text",""),
 (2377,"the blocked commits on it are the rounds","blocked_rounds over 5 commits at one head","1","false","text",""),
 (2667,"pushed as the pull ref","bodies of fx and aset","fx does not push; aset does","unclear","text","pedantic")]:
    r(F,B,line,q,c,o,v,k,n)
p2=C+"p2_fact_twice.py"
r("D5-s5-03",p2,36,"positive control: every judged site re-found","ran --control","AssertionError, rc 1",kind="behaviour")
r("D5-s5-03",p2,191,"options rows of a mode-dependent field","count loads of ZONE_ONLY","0; only HOUSE_ONLY examined",kind="behaviour")
r("D5-s5-03",p2,619,"their control re-plants the claim's one-line defect on a temp copy first","ran --control","raises on the D2-s1-01 anchor",kind="behaviour")
r("D5-s5-03",p2,827,"the external-heat reader loses the entry settings","plant anchor count; --perturb --only F02","0; STALE plant",kind="behaviour")
r("D5-s5-04",C+"n_step_grid.py",25,"--perturb-write","ran --perturb-write and --perturb-freq, with and without --no-card","both AssertionError rc 1",kind="behaviour")
p11=C+"p11_write_record.py"
r("D5-s5-05",p11,23,"(None for a non-numeric state)","number_reading on unavailable","object with value None; a guard on it reads ok",kind="behaviour")
r("D5-s5-05",p11,39,"inputs.number_reading: None for a non-numeric (unavailable) state","number_reading","object",kind="behaviour")
r("D5-s5-05",p11,83,"writers: fixed point over bare names","chain of depth 5","3 passes",verdict="unclear",note="the next line states two wrapper levels")
u=C+"n_uncleared_issue.py"
r("D5-s5-06",u,12,"(``restart_gated``: empty in a fresh process, as _clear_worker_fallback)","ran the enumerator","that clear reads restart_gated false")
r("D5-s5-06",u,97,"a local bound from a module global counts too","_restart_gated on the named shape","False (direct global: True)",kind="behaviour")
r("D5-s5-07",C+"n_silent_zero.py",17,"count, n_) published as the literal 0","MEAS.search","n_samples, n_days, n_solves unmatched; D2 also flags an emptiness-checked document",kind="behaviour")
sw=C+"n_swallowed_failure.py"
r("D5-s5-08",sw,8,"one level of package helpers","handler with helper in same vs other module","0 vs 1 seam",kind="behaviour")
r("D5-s5-08",sw,201,"one level of package helpers","same","same file only",kind="behaviour")
r("D5-s5-09",C+"p1_nonfinite_input.py",26,"FLAG when it compares against one bound only","scan_module planted shapes","one bound plus unrelated compare: ok; delegate: flagged; raw['h'] inline: no seam",kind="behaviour")
r("D5-s5-10",C+"n_staleness.py",14,"extended with the keys the package has gained since","real() vs QUIET; const.py at the round-10 commit","12 of 43 missing, those checked absent at round 10")
lf=C+"n_leaf_imports_solver.py"
r("D5-s5-11",lf,14,"over 105 modules","run on archive of 92d38ecb","95 (leaf_seams 0 holds)")
r("D5-s5-11",lf,15,"(store, silent_mode, quiet_windows, legionella)","run on archive of 234087a510^1","7 seams, store not among them")
r("D5-s5-11",lf,22,"imported by 22 modules","archive of 99eb4ec1c3, own regex and tool","15 and 15")
r("D5-s5-11",lf,6,"not a module that reaches the optimizer only through","module importing optimizer and coordinator","counted via_coordinator, leaf_seams 0",kind="behaviour")
fr=C+"n_finally_return.py"
r("D5-s5-12",fr,13,"RESULT runtime_swallowed=1 for the in-memory re-introduction","ran it","keys runtime_swallowed_control/_reintroduced; _async_check_a4 not called")
r("D5-s5-12",fr,66,"a finally that only cleans up, and one whose break stays inside its own loop","count finally blocks in CLEAN","1",verdict="unclear",note="pedantic")
r("D5-s5-12",fr,134,"drive the R9 seam","read main()","runs a synthetic coroutine built from text")
sr=C+"n_solve_recompute.py"
r("D5-s5-13",sr,5,"a coordinator refresh (async_request_refresh / async_refresh","seams() on the package","lists _open_meteo.async_refresh, a data fetch",kind="behaviour")
r("D5-s5-13",sr,50,"passed as an argument: run_in_executor(optimize_in_process, ...)","raise planted in that branch","not taken for an executor call")
r("D5-s5-14",C+"n_stale_step_actuation.py",4,"the action cut once per solve","real _step_writes and real step_gate, 45 one-minute ticks","3 re-cuts with no solve; wiring passes _cut_action")
for x in R: assert present(base, x[1], x[3]), (x[0], x[1], x[3])
# C5
h = json.load(open(OUT.parent / "tmp/c5b.json")); mine = {a[0]: a for a in h}
fl = [l.split() for l in open(OUT.parent / "tmp/c5f.txt")]
over = []
for uid, line in fl:
    if uid in mine: n, v, o = mine[uid][2], "false", "own splitter %d words" % mine[uid][2]
    elif uid.endswith("44f0bd7981"): v, o = "false", "53 words by manual split"
    else: v, o = "holds", "two sentences of 40 words or fewer; finder's splitter merged them"; over.append(uid)
    R.append(["D5-s5-15", uid.split("#")[0], line, uid.split("#")[1], "own splitter", o, v, "text", "quote column holds the unit id"])
missed = sorted(set(mine) - {a for a, _ in fl})
for uid in missed:
    R.append(["D5-s5-15", uid.split("#")[0], mine[uid][1], uid.split("#")[1], "own splitter", "%d words; not in the finder's list" % mine[uid][2], "false", "text", "missed by finder"])
with open(OUT / "rows.tsv", "w") as fh:
    fh.write("finding_id\tfile\tline\tquote\tmy_check\tmy_observed\tverdict\ttrue_at_main_too\tkind\tnote\n")
    for x in R:
        y = "y" if (x[0] == "D5-s5-15" or present(main, x[1], x[3])) else "gone"
        if x[6] != "false": y = "y" if y == "y" else y
        fh.write("\t".join(str(v).replace("\t", " ") for v in x[:7] + [y] + x[7:]) + "\n")
votes = json.load(open(OUT / "medium.json"))
votes[0]["not_checked"] = ["tool --self-test", "history scan is one shape (string swap, masked code equal) on baseline ancestry only"]
votes[0]["rerun"]["seam_rule"] = "ledger_m4.py --only mutant_run.py: 11 false units (one of them, f58b20f91e, under C5)"
json.dump(votes[:1], open(OUT / "medium.json", "w"), indent=1)
BH = "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py "
def v(n, vote, sev, note, fnum, mine_, metric, method, cmd, res, pert, attacks, tot, fals, nc, kind, owner, harness, still=True, notc=()):
    votes.append({"id": "D5-s5-%02d" % n, "seat": "s5", "vote": vote, "severity": sev, "severity_note": note, "finder_number": fnum,
        "my_number": mine_, "metric_definition": metric, "method": method,
        "rerun": {"command": cmd, "result": res, "perturbation_result": pert, "load1": "4.00 base, 5.50 perturbed (behaviour.py runs)", "thread_factor": 1.0},
        "attacks": [{"attack": a, "outcome": o} for a, o in attacks], "sentences_total": tot, "sentences_false": fals,
        "sentences_not_confirmed": nc, "still_at_main": still, "kind": kind, "owner_module": owner, "seam_rule_ok": True,
        "duplicate_of": None, "harness": harness, "not_checked": list(notc)})
def nc(fid): return [{"where": "%s:%s" % (x[1], x[2]), "quote": x[3], "why": x[5] + ("; " + x[8] if x[8] else "")} for x in R if x[0] == fid and x[6] != "false"]
H = ["out/h_rest.py"]
v(2,"weaken","low","seat-script comments; the one behaviour gap is snapshot omitting design refs","20 units; 2 omitted ref families","16 of 20 units contradicted; 030c34dac6 holds; 810e9f3adb, b7c0ed9ba8, bc574fe009 pedantic","units contradicted by an executed or structural check","own temp remote and stubs driving bus.sh and its functions",BH+"bus_refs_omitted [--perturb]","2","0",
 [("replay case in the 1025 comment","replaying an older verdict does move the ref, so the sentence holds"),("harness-only path","bus.sh itself and its functions were run"),("pedantry","three helper comments read correctly in context")],20,16,nc("D5-s5-02"),"both",B,["out/h_02.sh"],notc=["watch --post and app_comment carry sub-sentences of the line-2 unit","bus --self-test ran 262 checks, 1 failed (packet renderer self-test, export has no .git)"])
v(3,"verify","low","documented --control crashes loudly; developer tool","1 stale plant; 4 units","--control rc 1 AssertionError; --perturb on F02, F03, F04, F13: 4 of 4 not +1; 4 of 4 units","documented commands' exit and counts","ran the documented commands",BH+"p2_stale_control_plants [--perturb]","1","0",
 [("file admits the void families","the comment at line 789 does, the header's usage lines do not and say nothing of --control")],4,4,[],"both",p2,["out/h_03.py"],notc=["full --perturb exceeded 190 s; only the four void families were run"])
v(4,"verify","low","two documented perturbation modes crash loudly; the plain --perturb works","2 modes","2 of 2 modes AssertionError before any count; --perturb 3 to 4, --null 0","documented modes raising","ran the documented commands",BH+"step_grid_modes_failed [--perturb]","2","1",
 [("needs Chromium","fails identically with --no-card")],1,1,[],"both",C+"n_step_grid.py",[])
v(5,"weaken","low","one of 24 package seams is marked ok only by the reader rule; heat_curve.write_displace appears to guard it otherwise, so no production miss shown","1; 3 units","2 of 3 units; number_reading(unavailable) is an object","units contradicted","called the real reader and ran the enumerator on fixtures and the package",BH+"p11_guard_misses_unavailable [--perturb]","1","0",
 [("fixed-point sentence in context","the adjacent line states the two-level bound"),("real impact","disabling the reader rule moves flagged 23 to 24")],3,2,nc("D5-s5-05"),"both",p11,H)
v(6,"verify","low","enumerator misses a gated clear; audit tool","1; 2 units","local-from-global shape reads False, direct global True; 2 of 2","restart_gated result","imported _restart_gated; ran the enumerator",BH+"uncleared_local_gate_missed [--perturb]","1","0",[("pedantry","the comment states the exact shape that fails")],2,2,[],"both",u,H,notc=["the $issue_id folding sub-claim only seen in output, not counted"])
v(7,"verify","low","audit enumerator under-matches","3 keys","3 of 3 n_ keys unmatched; D2 flags a checked document","planted keys unmatched","imported MEAS; ran main() on D2 plants",BH+"silent_zero_n_keys_missed [--perturb]","3","0",[("n_ meant literally","a key named exactly n_ is not a plausible intent")],1,1,[],"both",C+"n_silent_zero.py",H)
v(8,"verify","low","over-reports a seam","1; 2 units","other-module helper 1 seam, same-file 0; 2 of 2","seams reported","ran main() on two fixture packages",BH+"swallowed_cross_file_helper [--perturb]","1","0",[("'package helpers' read loosely","the header names self._weather_fetch_failed-style helpers but the lookup is per file only")],2,2,[],"both",sw,H)
v(9,"verify","low","audit enumerator header","1","3 of 3 planted shapes contradict the header rules","planted shapes","imported scan_module",BH+"p1_inline_read_missed [--perturb]","1","0",[("inline subscript is rare","the other two shapes show the window rule wrong on their own")],1,1,[],"both",C+"p1_nonfinite_input.py",H)
v(10,"verify","low","missing keys are flagged unknown by design, so nothing passes unread","12","12 of 43 limits without a QUIET entry","limits without an entry","ran real() and compared; read const.py at the round-10 commit",BH+"staleness_quiet_missing [--perturb]","12","11",[("keys predate round 10","the seven names grepped are absent from const.py at f32a3924e4")],1,1,[],"text",C+"n_staleness.py",H,notc=["round-10 absence grepped for 7 of the 12 in the last pass"])
v(11,"verify","low","stale header figures; the via_coordinator case is a real detector gap","3 figures","105 is 95; 22 is 15 (two methods); store not among 7 pre-fix seams; direct-plus-coordinator importer counted via_coordinator","header sentences differing from a run","archives of the named commits and a fixture tree",BH+"leaf_figures [--perturb] with AUDIT_GIT_CHECKOUT","3","2",[("wrong commit","all three commits are the ones the header names")],4,4,[],"both",lf,["out/h_rest.py"])
v(12,"weaken","low","header only","1 key; 3 units","2 of 3 units","units contradicted","ran the detector",BH+"finally_result_keys [--perturb]","1","0",[("pedantry","the 'two finallys' reading of the CLEAN comment misleads nobody")],3,2,nc("D5-s5-12"),"text",fr,H,notc=["refind_prefix reads n/a in an export"])
v(13,"verify","low","over-reports one seam","1; 2 units","_open_meteo.async_refresh listed; branch not taken; 2 of 2","listed non-solve seams","ran seams() and planted a raise in the branch",BH+"solve_recompute_not_planner [--perturb]","1","0",[("async_refresh of the client solves","its body fetches forecast and observed series only")],2,2,[],"both",sr,H)
v(14,"verify","low","enumerator premise out of date","2 re-cuts (stubbed gate)","3 re-cuts over 45 minutes with the real step_gate","re-cuts with no solve","drove _step_writes with real step_gate",BH+"stale_step_recuts [--perturb]","2","0",[("stubbed gate","unstubbed gate gives the same conclusion"),("recut not wired to the cut","coordinator passes self._cut_action as recut (read)")],1,1,[],"text",C+"n_stale_step_actuation.py",["out/h_14.py"],notc=["a full coordinator run"])
v(15,"verify","low","style hygiene; count holds, membership differs","38 units","38 units, 32 shared with the finder, 6 of theirs merged two sentences, 6 they missed","units with a sentence over 40 words","own splitter over text_ledger's D5 units",  "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/mech.py --list [--split]","38","10",
 [("splitter artefact","6 listed units are over-merged; same total only by coincidence of 6 missed")],38,32,
 [{"where": x.split("#")[0], "quote": x.split("#")[1], "why": "splitter merged two sentences"} for x in over] + [{"where": x.split("#")[0], "quote": x.split("#")[1], "why": "over 40 words and missing from the finder's list"} for x in missed],"text","multiple (bus.sh, mutant_run.py, tools/audit/classes)",["out/h_15.py"],still="partly (main: 37 by own splitter before the same 1 manual addition)",notc=["per-unit comparison at main"])
json.dump(votes, open(OUT / "VOTES.json", "w"), indent=1)
print(len(votes), len(R), len(over), len(missed))
