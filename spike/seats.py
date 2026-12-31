#!/usr/bin/env python3
"""Spike of tools/ci/seats.py: which session wrote, which reviewed. Never merges as it stands.
seats.py me                 this seat's hash (claim.sh's formula)
seats.py ask <pr>...        one SEATS line per pull request, read live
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
    s = env.get("HPO_SEAT_ID", "")[:8] or env.get("CLAUDE_CODE_REMOTE_SESSION_ID") or env.get("CLAUDE_CODE_SESSION_ID") or ""
    s = s.removeprefix("cse_").removeprefix("session_")
    return hashlib.sha256(s.encode()).hexdigest()[:12] if s else ""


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
    """-> (pass | same | missing | none, why). commits: [(sha, (author, email), (committer, email))]."""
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
    if both and OFF != "compare":
        return "same", f"session {both[0]} wrote {writers[both[0]][:10]} and reviewed"
    if dark and OFF != "dark commit":
        return "missing", f"{len(dark)} commit(s) name no session, first {dark[0][:10]}"
    if not seats and OFF != "dark verdict":
        return "missing", "the verdict names no session"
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


def read(pr):
    p = gh(f"repos/{REPO}/pulls/{pr}")
    base = gh(f"repos/{REPO}/commits/{p['merge_commit_sha']}")["parents"][0]["sha"] if p["merged"] else p["base"]["ref"]
    cs = [(c["sha"], *((c["commit"][w]["name"] + (" merge" if w == "committer" and c["commit"][w]["name"] == "GitHub" and len(c["parents"]) > 1 else ""),
                        c["commit"][w]["email"]) for w in ("author", "committer")))
          for c in pages(f"compare/{base}...{p['head']['sha']}", "commits")]
    vs = []
    for c in sorted(pages(f"issues/{pr}/comments"), key=lambda c: (c["created_at"], c["id"])):
        m = re.match(r"Fix review: merge ([0-9a-f]{40})\b", c["body"])
        if m and c["user"]["login"] == APPROVER:
            s = re.search(rf"^Seat: ({HASH})\s*$", c["body"], re.M)
            f = re.search(r"^Carried from `?([0-9a-f]{40})", c["body"], re.M)
            vs.append({"sha": m[1], "seat": s and s[1], "from": f and f[1]})
    return cs, vs


A, B, C = "a" * 12, "b" * 12, "c" * 12
MAIL = "70032254+tvofi@users.noreply.github.com"
def n(h, base="hpo-fixer"): return (f"{base} {h}" if h else base, MAIL)
def co(i, a, c=None): return (f"{i:040x}", n(a), n(c if c is not None else a))
def v(i, seat, frm=None): return {"sha": f"{i:040x}", "seat": seat, "from": frm and f"{frm:040x}"}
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
]
PARTS = ["author", "bot address", "compare", "dark commit", "dark verdict", "carried", "github merge"]


def self_test():
    global OFF
    wrong = [f"{name}: {judge(c, vs)[0]}, want {want}" for name, c, vs, want in CASES if judge(c, vs)[0] != want]
    raw = "cse_0123"
    want = hashlib.sha256(b"0123").hexdigest()[:12]
    for env, w in (({"CLAUDE_CODE_REMOTE_SESSION_ID": raw, "CLAUDE_CODE_SESSION_ID": "x"}, want), ({"HPO_SEAT_ID": "9759c17b-1111", "CLAUDE_CODE_SESSION_ID": "x"}, hashlib.sha256(b"9759c17b").hexdigest()[:12]), ({}, "")):
        if me(env) != w: wrong.append(f"me: {me(env)} want {w}")
    print(*wrong, f"cases {len(CASES) + 3}, wrong {len(wrong)}", sep="\n")
    bad = len(wrong)
    for OFF in PARTS:
        hit = [name for name, c, vs, w in CASES if judge(c, vs)[0] != w]
        print(f"without '{OFF}': {len(hit)} wrong ({hit[0] if hit else 'SURVIVES'})"); bad += not hit
    OFF = None
    return bad


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["me"]: print(me())
    elif a[:1] == ["ask"]:
        for pr in a[1:]:
            t = time.time(); r, why = judge(*read(pr)); print(f"SEATS {pr} {r}: {why} [{time.time() - t:.1f} s]", flush=True)
    elif a[:1] == ["--self-test"]: sys.exit(bool(self_test()))
    else: sys.exit(__doc__)
