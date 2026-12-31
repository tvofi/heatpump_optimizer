#!/usr/bin/env python3
"""Spike of tools/ci/seats.py: which session wrote, which reviewed. Never merges as it stands.
seats.py me                 this seat's hash (claim.sh's formula); without a session id an error
seats.py name <base>        `<base> <hash>`, or <base> alone without a session id
seats.py ask <pr>...        one SEATS line per pull request, read live
seats.py report <repo> <since> [marker file]   every merge on origin/main since then, counted
seats.py --self-test [part] the cases; with a part removed at least one must turn wrong
"""
import hashlib, json, os, re, subprocess, sys, time

HASH = r"[0-9a-f]{12}"
REPO = "tvofi/heatpump_optimizer"
APPROVER = "hpo-approver[bot]"
BOTS = {  # commit name -> its noreply addresses
    "github-actions[bot]": ["41898282+github-actions[bot]@users.noreply.github.com"],
    "hpo-author[bot]": ["331381602+hpo-author[bot]@users.noreply.github.com", "hpo-author[bot]@users.noreply.github.com"],
    "dependabot[bot]": ["49699333+dependabot[bot]@users.noreply.github.com"],
    "GitHub": ["noreply@github.com"]}
GITHUB_MERGE = ("GitHub merge", "noreply@github.com")
OFF = None  # the part a mutant removes


def me(env=os.environ):
    s = env.get("CLAUDE_CODE_REMOTE_SESSION_ID") or env.get("CLAUDE_CODE_SESSION_ID") or env.get("HPO_SEAT_ID", "")[:8]
    s = s.removeprefix("cse_").removeprefix("session_")
    return hashlib.sha256(s.encode()).hexdigest()[:12] if s else ""


def name(base, env=os.environ):
    base = re.sub(rf" {HASH}$", "", base)
    return f"{base} {me(env)}".strip()


def standing(verdicts):
    """The merge verdicts the head rests on: those at the newest one's commit, and what each was carried from."""
    if not verdicts:
        return []
    out, sha = [], verdicts[-1]["sha"]
    while sha:
        at = [v for v in verdicts if v["sha"] == sha and v not in out]
        out += at
        sha = next((v["from"] for v in at if v["from"] and not v["seat"]), None) if OFF != "carried" else None
    return out


def judge(commits, verdicts):
    """-> (pass | same | helper | missing | none, why). commits: [(sha, (author, email), (committer, email))]."""
    writers, dark = {}, []
    for sha, *people in commits:
        if people[1] == GITHUB_MERGE and OFF != "github merge":
            continue  # GitHub joined two branches itself; nobody wrote there
        for name, mail in people if OFF != "author" else people[1:]:
            m = re.search(rf" ({HASH})$", name)
            if m:
                writers.setdefault(m[1], sha)
            elif (mail not in BOTS.get(name, []) if OFF != "bot address" else name not in BOTS) and sha not in dark:
                dark.append(sha)
    if not writers and not dark:
        return "pass", "only bots wrote"
    if not verdicts:
        return "none", "no merge verdict yet"
    rest = standing(verdicts)
    seats = [v["seat"] for v in rest if v["seat"]]
    both = [s for s in seats if s in writers]
    said = {v["seat"] for v in rest if v.get("helper") and OFF != "helper"}
    said -= {v["seat"] for v in rest if not v.get("helper")}  # the same session's plain line wins
    alone = [s for s in both if s not in said]
    if alone and OFF != "compare":
        return "same", f"session {alone[0]} wrote {writers[alone[0]][:10]} and reviewed"
    if dark and OFF != "dark commit":
        return "missing", f"{len(dark)} commit(s) name no session, first {dark[0][:10]}"
    if not seats and OFF != "dark verdict":
        return "missing", "the verdict names no session"
    if both and OFF != "compare":
        return "helper", f"a helper of session {both[0]}, which wrote {writers[both[0]][:10]}, reviewed"
    return "pass", f"{len(writers)} writer(s), {len(set(seats))} reviewer(s), all different"


def gh(path):
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"SEATS unread: {r.stderr.strip()[:200]}")
    return json.loads(r.stdout)


def pages(path, key=None):
    out, n = [], 1
    while True:
        d = gh(f"repos/{REPO}/{path}{'&' if '?' in path else '?'}per_page=100&page={n}")
        d = d[key] if key else d
        out += d
        if len(d) < 100:
            return out
        n += 1


def verdicts(comments):
    """The approver's merge verdicts, oldest first; a comment with several verdicts or seats gives one entry each."""
    vs = []
    for c in sorted(comments, key=lambda c: (c["created_at"], c["id"])):
        m = re.match(r"Fix review: merge ([0-9a-f]{40})\b", c["body"])
        if m and c["user"]["login"] == APPROVER:
            f = re.search(r"^Carried from `?([0-9a-f]{40})", c["body"], re.M)
            ss = re.findall(rf"^Seat: ({HASH})( helper)?\s*$", c["body"], re.M) or [(None, "")]
            vs += [{"sha": m[1], "seat": s, "helper": bool(h), "from": f and f[1]} for s, h in (ss if OFF != "all seats" else ss[:1])]
    return vs


def report(repo, since, marker="tools/ci/seats.py"):
    """Recount: commits from git, verdicts from GitHub. A commit whose own tree lacks `marker` was made without this in its checkout: apart."""
    def git(*a, ok=True):
        r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
        if r.returncode and ok: raise SystemExit(f"SEATS unread: {r.stderr.strip()[:200]}")
        return r.stdout if not r.returncode else None
    tot = {}
    for l in git("log", "--first-parent", f"--since={since}", "--format=%H%x09%s", "origin/main").splitlines():
        m = re.match(r"(\w+)\tMerge pull request #(\d+) from ([^/\s]+)/", l)
        if not m: continue
        cs, old = [], 0
        for c in git("log", "--format=%H%x09%P%x09%an%x09%ae%x09%cn%x09%ce", f"{m[1]}^1..{m[1]}^2").splitlines():
            h, p, an, ae, cn, ce = c.split("\t")
            who = (h, (an, ae), (cn + (" merge" if cn == "GitHub" and " " in p else ""), ce))
            if judge([who], [])[0] == "none" and not re.search(rf" {HASH}$", an) and git("cat-file", "-e", f"{h}:{marker}", ok=False) is None: old += 1
            else: cs.append(who)
        r, why = judge(cs, verdicts(pages(f"issues/{m[2]}/comments"))) if cs else ("older", "")
        if m[3] != REPO.split("/")[0]: r = "fork"
        tot[r] = tot.get(r, 0) + 1
        print(f"SEATS {m[2]} {r}: {why}" + (f"; {old} older commit(s) not counted" if old else ""), flush=True)
    print("REPORT", since, *(f"{k}={v}" for k, v in sorted(tot.items())))


def read(pr):
    p = gh(f"repos/{REPO}/pulls/{pr}")
    base = gh(f"repos/{REPO}/commits/{p['merge_commit_sha']}")["parents"][0]["sha"] if p["merged"] else p["base"]["ref"]
    cs = [(c["sha"], *((c["commit"][w]["name"] + (" merge" if w == "committer" and c["commit"][w]["name"] == "GitHub" and len(c["parents"]) > 1 else ""),
                        c["commit"][w]["email"]) for w in ("author", "committer")))
          for c in pages(f"compare/{base}...{p['head']['sha']}", "commits")]
    return cs, verdicts(pages(f"issues/{pr}/comments"))


A, B, C = "a" * 12, "b" * 12, "c" * 12
MAIL = "70032254+tvofi@users.noreply.github.com"
def n(h, base="hpo-fixer"): return (f"{base} {h}" if h else base, MAIL)
def co(i, a, c=None): return (f"{i:040x}", n(a), n(c if c is not None else a))
def v(i, seat, frm=None, h=0): return {"sha": f"{i:040x}", "seat": seat, "helper": bool(h), "from": frm and f"{frm:040x}"}
def bot(i, mail=None): b = ("github-actions[bot]", mail or BOTS["github-actions[bot]"][0]); return (f"{i:040x}", b, b)
CASES = [
    ("the seven merges, with names: one session wrote and reviewed", [co(1, B), co(2, A)], [v(2, A)], "same"),
    ("writer and reviewer differ", [co(1, A)], [v(1, B)], "pass"),
    ("a fixer hands over in the middle", [co(1, A), co(2, C)], [v(2, B)], "pass"),
    ("a second writer reviews", [co(1, A), co(2, C)], [v(2, C)], "same"),
    ("the dispatcher picks a commit, another seat reviews", [co(1, A, C)], [v(1, B)], "pass"),
    ("the writer reviews his own commit, picked by the dispatcher", [co(1, A, C)], [v(1, A)], "same"),
    ("the dispatcher picks and reviews", [co(1, A, C)], [v(1, C)], "same"),
    ("a commit without a name", [co(1, A), co(2, "")], [v(2, B)], "missing"),
    ("a verdict without a seat line", [co(1, A)], [v(1, None)], "missing"),
    ("an unnamed commit does not hide a same session", [co(1, ""), co(2, A)], [v(2, A)], "same"),
    ("carried over a merge of main by the dispatcher", [co(1, A), co(2, C)], [v(1, B), v(2, None, 1)], "pass"),
    ("carried from the writer's own verdict", [co(1, A), co(2, C)], [v(1, A), v(2, None, 1)], "same"),
    ("two reviewers at one head, one of them wrote", [co(1, A)], [v(1, A), v(1, B)], "same"),
    ("the first reviewer writes the repair, a second reviews it", [co(1, A), co(2, B)], [v(1, B), v(2, C)], "pass"),
    ("a bot's repair on top", [co(1, A), bot(2)], [v(2, B)], "pass"),
    ("only a bot wrote, no verdict", [bot(1)], [], "pass"),
    ("a bot's name with another address", [bot(1, MAIL)], [v(1, B)], "missing"),
    ("main joined by GitHub's own button", [co(1, A), (f"{2:040x}", n(""), GITHUB_MERGE)], [v(2, B)], "pass"),
    ("no verdict yet", [co(1, A)], [], "none"),
    # round 2
    ("a helper of the writer's session reviews and says so", [co(1, A)], [v(1, A, h=1)], "helper"),
    ("a helper line beside the same session's plain line", [co(1, A)], [v(1, A, h=1), v(1, A)], "same"),
    ("a helper of another session reviews", [co(1, A)], [v(1, B, h=1)], "pass"),
    ("a helper line does not hide an unnamed commit", [co(1, A), co(2, "")], [v(2, A, h=1)], "missing"),
    ("carried from a helper's verdict", [co(1, A), co(2, C)], [v(1, A, h=1), v(2, None, 1)], "helper"),
    ("the other base name, writer reviews", [(f"{1:040x}", n(A, "tvofi"), n(C))], [v(1, A)], "same"),
    ("a commit with one base as author and the other as committer", [(f"{1:040x}", n(A, "tvofi"), n(A))], [v(1, B)], "pass"),
]
PARTS = ["author", "bot address", "compare", "dark commit", "dark verdict", "carried", "github merge", "helper", "all seats"]


def two_seats():
    head = "Fix review: merge " + f"{1:040x}\n"
    c = {"id": 1, "created_at": "", "user": {"login": APPROVER}, "body": f"{head}Seat: {B}\n{head}Seat: {A}\n"}
    return judge([co(1, A)], verdicts([c]))[0] == "same"


def self_test():
    global OFF
    wrong = [f"{name}: {judge(c, vs)[0]}, want {want}" for name, c, vs, want in CASES if judge(c, vs)[0] != want]
    raw = "cse_0123"
    want = hashlib.sha256(b"0123").hexdigest()[:12]
    for env, w in (({"CLAUDE_CODE_REMOTE_SESSION_ID": raw, "CLAUDE_CODE_SESSION_ID": "x"}, want), ({"HPO_SEAT_ID": "9759c17b-1111", "CLAUDE_CODE_REMOTE_SESSION_ID": raw}, want), ({"HPO_SEAT_ID": "9759c17b-1111"}, hashlib.sha256(b"9759c17b").hexdigest()[:12]), ({}, "")):
        if me(env) != w: wrong.append(f"me: {me(env)} want {w}")
    for b in ("tvofi", "hpo-fixer"):
        for env, w in (({"CLAUDE_CODE_SESSION_ID": raw}, f"{b} {want}"), ({}, b)):
            if name(b, env) != w or name(name(b, env), env) != w: wrong.append(f"name: {name(b, env)} want {w}")
    if not two_seats(): wrong.append("two seats in one comment: the second was not read")
    print(*wrong, f"cases {len(CASES) + 9}, wrong {len(wrong)}", sep="\n")
    bad = len(wrong)
    for OFF in PARTS:
        hit = [name for name, c, vs, w in CASES if judge(c, vs)[0] != w]
        hit += [] if two_seats() else ["two seats in one comment, the second wrote"]
        print(f"without '{OFF}': {len(hit)} wrong ({hit[0] if hit else 'SURVIVES'})"); bad += not hit
    OFF = None
    return bad


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["me"]:
        if not me(): sys.exit("no session id: do not invent one; leave the `Seat:` line out and say so in the result")
        print(me())
    elif a[:1] == ["name"] and len(a) == 2: print(name(a[1]))
    elif a[:1] == ["report"] and len(a) > 2: report(*a[1:4])
    elif a[:1] == ["ask"]:
        for pr in a[1:]:
            t = time.time(); r, why = judge(*read(pr)); print(f"SEATS {pr} {r}: {why} [{time.time() - t:.1f} s]", flush=True)
    elif a[:1] == ["--self-test"]: sys.exit(bool(self_test()))
    else: sys.exit(__doc__)
