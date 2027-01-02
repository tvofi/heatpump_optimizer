"""Trials of jobs.py on a scratch origin: trial.py [<name>...]; at most two processes at once."""
import collections, json, os, random, re, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import jobs
PY = [sys.executable, "-B", os.path.abspath(__file__)]
ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
os.environ.update(ENV)


def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def world(n=2):
    d = tempfile.mkdtemp(dir=os.path.join(HERE, "..", "scratch"))
    sh("git", "init", "-q", "--bare", d + "/origin.git")
    for i in range(n):
        sh("git", "init", "-q", d + f"/c{i}")
        sh("git", "remote", "add", "origin", d + "/origin.git", cwd=d + f"/c{i}")
    os.chdir(d + "/c0")
    return d


def brief(d, name, **h):
    p = f"{d}/{name}.brief"
    with open(p, "w") as f:
        f.write("".join(f"{k}: {v}\n" for k, v in h.items()) + "\nDo it.\n")
    return p


def folder(d, name, **fs):
    p = f"{d}/{name}"
    os.makedirs(p, exist_ok=True)
    for k, v in fs.items():
        with open(f"{p}/{k}.md", "w") as f:
            f.write(v)
    return p


def refused(f, *a):
    try:
        f(*a)
    except jobs.Refused as e:
        return str(e)
    return None


def two(d, mode, *a):
    ps = [subprocess.Popen([*PY, "--worker", mode, str(i), *map(str, a)], cwd=f"{d}/c{i}", stdout=subprocess.PIPE, text=True) for i in range(2)]
    return [json.loads(p.communicate()[0]) for p in ps]


def worker(mode, i, *a):
    if mode=="race":
        got = []
        while True:
            jid, _ = jobs.take("opus")
            if jid is None:
                open_ = [x for x in jobs.board(0) if x.startswith("OPEN")]
                if not open_:
                    break
                continue
            got.append(jid)
        return got
    if mode=="tell":
        tries = []
        for k in range(int(a[0])):
            t = time.time(); jobs.tell("j", f"{i}-{k}"); tries.append(round(time.time() - t, 3))
        return tries
    if mode=="closerace":
        ok = collections.defaultdict(list)
        for k in range(int(a[0])):
            jid = f"r{k}"
            if i=="0":      # the seat: says until it is told the job is closed
                while not jobs.refs(f"refs/heads/job/{jid}"):
                    c = jobs.commit(jobs.tree({}), f"take {jid} {random.random()}")
                    jobs.push((f"refs/heads/job/{jid}", None, c))
                n = 0
                while True:
                    try:
                        jobs.say(jid, f"word {n}"); ok[jid] = n; n += 1; time.sleep(random.random() / 2)
                    except jobs.Refused:
                        break
            else:           # the lead: closes at the record it has just read
                while not (t := jobs.refs(f"refs/heads/job/{jid}").get(f"refs/heads/job/{jid}")):
                    pass
                time.sleep(random.random() / 5)
                miss = 0
                while True:
                    t = jobs.refs(f"refs/heads/job/{jid}")[f"refs/heads/job/{jid}"]
                    if refused(jobs.close, jid, t, "trial") is None:
                        break
                    miss += 1
                ok[jid] = [t, miss]
        return ok


def t_race():
    d = world()
    for k in range(60):
        jobs.add(f"j{k:03d}", brief(d, "b", Kind="fix", Model="opus"))
    t = time.time(); a, b = two(d, "race")
    both = set(a) & set(b)
    print(f"race: 60 jobs, two seats at once: {len(a)}+{len(b)} claims, held twice {len(both)}, never held {60 - len(set(a) | set(b))}, {time.time() - t:.0f} s")


def t_tell():
    d = world()
    jobs.add("j", brief(d, "b", Kind="fix", Model="opus"))
    a = two(d, "tell", 30)
    have = jobs.read(jobs.files(jobs.refs(jobs.Q)[jobs.Q])["j.say"]).splitlines()
    nums = [int(x.split()[0]) for x in have]
    al = sorted(a[0] + a[1])
    print(f"tell: two writers, 30 messages each: {len(have)} kept, numbers in order {nums==list(range(1, 61))}, each {al[30]:.2f} s in the middle, {al[-1]:.2f} s at most")


def t_closerace():
    d = world(); n = 25
    for k in range(n):
        jobs.add(f"r{k}", brief(d, "b", Kind="fix", Model="opus"))
    seat, lead = two(d, "closerace", n)
    lost = 0
    for k in range(n):
        tip = jobs.show(f"r{k}"); jobs.have(tip)
        last = jobs.git("log", "-1", "--format=%s", tip)
        want = f"word {seat[f'r{k}']}" if f"r{k}" in seat else None
        lost += want is not None and last!=want
    print(f"close against say: {n} jobs, words written {sum(v + 1 for v in seat.values())}, lost {lost}, closes refused and read again {sum(v[1] for v in lead.values())}, left in the queue {len(jobs.files(jobs.refs(jobs.Q)[jobs.Q]))}, job branches left {len(jobs.refs('refs/heads/job/*'))}")


def t_holder():
    d = world(); me = lambda s: os.environ.update(CLAUDE_CODE_REMOTE_SESSION_ID=s)
    ok = dict(Kind="fix", Subject="r13-x", Model="opus")
    me("one"); jobs.add("x", brief(d, "x", **ok)); jobs.take("opus"); jobs.tell("x", "STOP"); me("two")
    res = folder(d, "x", RESULT="Done: " + "a" * 40 + "\n")
    print("another seat's done:", refused(jobs.say, "x", "done", res, True), end=" | "); me("one")
    print("the holder's done with a message unread:", refused(jobs.say, "x", "done", res, True))

    def cut(m):
        raise KeyboardInterrupt
    try:
        jobs.say("x", "a sign of life", out=cut)
    except KeyboardInterrupt:
        pass
    print("a say cut off after its push; the next two show:", jobs.say("x", "again"), jobs.say("x", "again"), end=" | ")
    print("done then:", refused(jobs.say, "x", "done", res, True))
    jobs.say("x", "one more word"); print("a bare say after done:", jobs.board(), end=" | ")
    jobs.say("x", "Result: done", folder(d, "x2", RESULT="Done: " + "b" * 40 + "\n")); print("a say with another result:", jobs.board(), end=" | ")
    me("two"); os.chdir(d + "/c1"); print("a stranger in a new clone:", refused(jobs.say, "x", "hello")); me("one"); os.chdir(d + "/c0")
    bad = ({"Rank": "CP"}, {"Silent": "1h"}, {"Kind": "fixx"}, {"Model": "opsu"}, {"Kind": "fix-review", "Head": "abc"}, {"Kind": "design-review", "Head": "a" * 40})
    print("a wrong header refused at add:", sum(refused(jobs.add, "bad", brief(d, "bad", **{**ok, **h})) is not None for h in bad), "of 6", end=" | ")
    q = jobs.refs(jobs.Q)[jobs.Q]; names = jobs.files(q)
    for n, r in (("bad", "CP"), ("good", "60")):
        names[n + ".md"] = jobs.blob(f"Kind: fix\nModel: opus\nRank: {r}\nSilent: {r}\n\nx\n")
    jobs.push((jobs.Q, q, jobs.commit(jobs.tree(names), "by hand", q)))
    print("one broken brief in the queue:", jobs.board(), "take gives", jobs.take("opus")[0])
    print("the record holds its brief:", "BRIEF.md" in jobs.files(jobs.refs(jobs.JOB + "x")[jobs.JOB + "x"]))


def t_design():
    d = world(3)
    main = jobs.commit(jobs.tree({"x": jobs.blob("x")}), "main")
    tips = {}
    for g in ("r13-a", "r13-b"):
        tips[g] = jobs.commit(jobs.tree({"design.md": jobs.blob(g)}), g, main)
        jobs.push((f"refs/heads/design/{g}", None, tips[g]))
        jobs.add(f"review-{g}", brief(d, g, Kind="design-review", Subject=g, Head=tips[g], Model="opus"))
    os.chdir(d + "/c1")
    for g in tips:
        jid, _ = jobs.take("opus")
        jobs.say(jid, "done", folder(d, "r" + g, RESULT=f"Design review: approve {tips[g]}\n\nfine\n"), True)
    os.chdir(d + "/c0")
    two_ = jobs.board()
    print("board, both returned:"); print("   " + "\n   ".join(two_))
    jobs.close("review-r13-a", jobs.refs("refs/heads/job/review-r13-a")["refs/heads/job/review-r13-a"], "fixer next")
    one = jobs.board()
    print("board, one closed:"); print("   " + "\n   ".join(one))
    dv = jobs.refs("refs/heads/design-verdict/*")
    print("design-verdict written by the close:", sorted(r.split("/", 3)[3] for r in dv), "| the other still owed:", len(one)==1 and "r13-b" in one[0])
    # the design moves under the second review
    moved = jobs.commit(jobs.tree({"design.md": jobs.blob("new")}), "b2", tips["r13-b"])
    jobs.push(("refs/heads/design/r13-b", tips["r13-b"], moved))
    t = jobs.refs("refs/heads/job/review-r13-b")["refs/heads/job/review-r13-b"]
    print("close on a moved design:", refused(jobs.close, "review-r13-b", t, "x"), "| still owed:", len(jobs.board())==1)
    print("the same id again:", refused(jobs.add, "review-r13-a", d + "/r13-a.brief"))
    print("a closed seat speaks:", refused(jobs.say, "review-r13-a", "hello"))
    # a verdict on another head than asked
    jobs.add("review-7", brief(d, "seven", Kind="fix-review", Subject="7", Head=main, Model="opus"))
    jid, _ = jobs.take("opus")
    print("a verdict on another head:", refused(jobs.say, jid, "done", folder(d, "r7", RESULT=f"Fix review: merge {moved}\n"), True))
    # silent, then a message and its read
    now = time.time()
    jobs.tell("review-7", "STOP"); jobs.tell("review-7", "NOTE two")
    print("messages:", jobs.say("review-7", "here"), "then", jobs.say("review-7", "here"))
    print("46 minutes later:", [x for x in jobs.board(now + 47 * 60) if "review-7" in x])
    # an origin that does not answer
    jobs.git("remote", "set-url", "origin", d + "/gone.git")
    r = subprocess.run([sys.executable, "-B", HERE + "/jobs.py", "board"], capture_output=True, text=True)
    print("origin gone: exit", r.returncode, r.stdout.split()[0])


def t_deliver():
    """No verdict leaves the queue unseen: a fix verdict that is not on verdict/<pr>, a void one, a job that stopped, and the ranks."""
    d = world(1); main = jobs.commit(jobs.tree({}), "base")
    tip = lambda j: jobs.refs(jobs.JOB + j)[jobs.JOB + j]
    jobs.add("a-later", brief(d, "a", Kind="fix", Model="opus"))
    jobs.add("b-first", brief(d, "b", Kind="fix-review", Subject="7", Head=main, Model="opus", Rank="1"))
    jid, _ = jobs.take("opus"); print("taken first:", jid)
    jobs.say(jid, "done", folder(d, "v", RESULT=f"Fix review: blocked {main} test-gap: none\n"), True)
    print("close before confirm:", refused(jobs.close, jid, tip(jid), "x"), "| still owed:", any(jid in x for x in jobs.board()))
    c = jobs.commit(jobs.tree({"VERDICT.md": jobs.files(tip(jid))["RESULT.md"]}), "signed verdict")
    assert jobs.push(("refs/heads/verdict/7", None, c))
    print("signed, not posted:", refused(jobs.close, jid, tip(jid), "x"))
    print("close after confirm:", refused(jobs.close, jid, tip(jid), "posted: 4711") or "closed", "| left:", jobs.board())
    jid, _ = jobs.take("opus")
    jobs.say(jid, "done", folder(d, "s", RESULT="Stopped: the base does not build\n"), True)
    print("a job that stopped:", [x.split(" ", 3)[0::3] for x in jobs.board()])
    jobs.close(jid, tip(jid), "a new job follows")
    g = jobs.commit(jobs.tree({"design.md": jobs.blob("one")}), "d1"); assert jobs.push(("refs/heads/design/r13-z", None, g))
    jobs.add("review-z", brief(d, "z", Kind="design-review", Subject="r13-z", Head=g, Model="opus"))
    jid, _ = jobs.take("opus")
    jobs.say(jid, "a draft", folder(d, "z", RESULT=f"Design review: approve {g}\n"))
    print("a draft verdict saved by say: owed", jobs.board(), end=" | ")
    for line in (f"Design review: approve {g} with two notes", f"Design review: revise {g}"):
        assert "outside the grammar" in refused(jobs.say, jid, "done", folder(d, "z", RESULT=line + "\n"), True)
    print("outside the grammar of bus.sh: 2 of 2 refused at done")
    jobs.add("draft", brief(d, "y", Kind="design-review", Subject="r13-z", Head=g, Model="opus")); jid2, _ = jobs.take("opus")
    jobs.say(jid2, "a draft", folder(d, "y", RESULT=f"Design review: approve {g}\n")); jobs.close(jid2, tip(jid2), "silent")
    print("a draft closed as silent: verdict branches", list(jobs.refs("refs/heads/design-verdict/*")))
    jobs.say(jid, "done", folder(d, "z", RESULT=f"Design review: approve {g}\n"), True)
    assert jobs.push(("refs/heads/design/r13-z", g, jobs.commit(jobs.tree({"design.md": jobs.blob("two")}), "d2", g)))
    print("close on a moved design:", refused(jobs.close, jid, tip(jid), "x"))
    print("the same, called void:", refused(jobs.close, jid, tip(jid), "void: the design moved") or "closed", "| verdict branches:", list(jobs.refs("refs/heads/design-verdict/*")), "| board:", jobs.board())
    jobs.add("review-topic", brief(d, "t", Kind="fix-review", Subject="some-topic", Head=main, Model="opus"))
    jid, _ = jobs.take("opus"); work = jobs.commit(jobs.tree({"half.py": jobs.blob("half done")}), "unfinished work")
    jobs.say(jid, "half way", None, False, work); jobs.say(jid, "done", folder(d, "t", RESULT=f"Fix review: merge {main}\n"), True)
    print("asked before its pull request:", refused(jobs.close, jid, tip(jid), "posted: 4712", "8"), end=" | ")
    assert jobs.push(("refs/heads/verdict/8", None, jobs.commit(jobs.tree({"VERDICT.md": jobs.files(tip(jid))["RESULT.md"]}), "signed verdict")))
    print("once signed on verdict/8:", refused(jobs.close, jid, tip(jid), "posted: 4712", "8") or "closed")
    at = jobs.refs("refs/*"); print("unfinished work kept by the archive:", jobs.git("merge-base", "--is-ancestor", work, at[jobs.DONE + jid], ok=True)[0]==0, "| by a branch:", any(jobs.git("merge-base", "--is-ancestor", work, s, ok=True)[0]==0 for r, s in at.items() if r.startswith("refs/heads/")))
    assert jobs.push((jobs.JOB + "late", None, jobs.commit(jobs.tree({}), "take late")))      # a claim that crossed a close
    print("a claim that crossed a close:", jobs.board(), "| the seat:", refused(jobs.say, "late", "here"), end=" | ")
    jobs.close("late", tip("late"), "crossed"); print("closed:", jobs.board(), [r for r in jobs.refs("refs/jobs/*") if "late-stray" in r][0][:25] + "...")
    real, n = jobs.git, []
    def lost(*a, **k):                            # the push is made, its answer is lost
        r = real(*a, **k)
        if a[0]=="push" and not n:
            n.append(1); return 1, "connection reset"
        return r
    jobs.add("once", brief(d, "o", Kind="fix", Model="opus")); jobs.git = lost; jid, _ = jobs.take("opus"); jobs.git = real
    print("a claim whose answer was lost:", jid, "| the board:", jobs.board())
    jobs.git = lambda *a, **k: (1, "denied by a rule") if a[0]=="push" else real(*a, **k)
    try:
        jobs.say("once", "here")
    except jobs.Unread as e:
        print("an origin that takes no push:", e)
    jobs.git = real
    os.environ["CLAUDE_CODE_SESSION_ID"] = "writer"; jobs.add("own", brief(d, "n", Kind="fix-review", Subject="9", Head=main, Model="opus", Not=jobs.seat()))
    first = jobs.take("opus")[1]; os.environ["CLAUDE_CODE_SESSION_ID"] = "another"
    print("the seat that wrote the head asks for work:", first, "| another seat:", jobs.take("opus")[0])
    print("the log:", jobs.git("log", "-1", "--grep=void", "--format=%s", jobs.refs(jobs.Q)[jobs.Q]))


if __name__=="__main__":
    if sys.argv[1:2]==["--worker"]:
        print(json.dumps(worker(*sys.argv[2:])))
    else:
        os.makedirs(HERE + "/../scratch", exist_ok=True)
        for n in sys.argv[1:] or ("design", "deliver", "tell", "race", "closerace"):
            globals()["t_" + n]()
