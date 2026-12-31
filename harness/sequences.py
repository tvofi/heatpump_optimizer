"""Real commits in a throwaway repository, judged by the note's own spike. usage: sequences.py <dir holding seats.py>"""
import os, subprocess, sys, tempfile
sys.path.insert(0, sys.argv[1]); import seats
A, B, C, D = "a" * 12, "b" * 12, "c" * 12, "d" * 12
MAIL = seats.MAIL
R = tempfile.mkdtemp()
def git(*a, who=None, committer=None, ok=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", HOME=R)
    if who:
        c = committer or who
        env.update(GIT_AUTHOR_NAME=who[0], GIT_AUTHOR_EMAIL=who[1], GIT_COMMITTER_NAME=c[0], GIT_COMMITTER_EMAIL=c[1])
    p = subprocess.run(["git", "-C", R, *a], env=env, capture_output=True, text=True)
    if p.returncode and ok: raise SystemExit(f"{a}: {p.stderr}")
    return p.stdout.strip()
S = lambda h, base="hpo-fixer": (f"{base} {h}" if h else base, MAIL)
BOT = ("github-actions[bot]", seats.BOTS["github-actions[bot]"][0])
k = 0
def commit(who, f=None):
    global k; k += 1; open(f"{R}/{f or 'f%d' % k}", "a").write(f"{k}\n"); git("add", "-A"); git("commit", "-qm", f"c{k}", who=who); return git("rev-parse", "HEAD")
def start(b): git("checkout", "-qB", b, "main")
def own():
    out = []
    for l in git("log", "--reverse", "--format=%H%x09%P%x09%an%x09%ae%x09%cn%x09%ce", "main..HEAD").splitlines():
        h, p, an, ae, cn, ce = l.split("\t"); out.append((h, (an, ae), ("GitHub merge" if cn == "GitHub" and len(p.split()) > 1 else cn, ce)))
    return out
V = lambda sha, seat, frm=None: {"sha": sha, "seat": seat, "from": frm}
wrong = 0
def ask(name, vs, want):
    global wrong; got, why = seats.judge(own(), vs); bad = got != want; wrong += bad
    print(f"{'DIFF' if bad else 'ok  '} {name}: {got} (wanted {want}) -- {why}")
git("init", "-qb", "main"); commit(S("e" * 12))
# 1 stacked cherry-pick by a dispatcher
start("s"); x = commit(S(A)); y = commit(S(B)); start("t"); git("cherry-pick", x, y, who=S(D))  # env author is ignored by cherry-pick
h = git("rev-parse", "HEAD")
ask("1a dispatcher D picks A's and B's commits, C reviews", [V(h, C)], "pass")
ask("1b same stack, B reviews", [V(h, B)], "same")
ask("1c same stack, dispatcher D reviews", [V(h, D)], "same")
# 2 repair by the reviewer
start("r"); h1 = commit(S(A)); h2 = commit(S(B))
ask("2a reviewer B repairs, verdict of h1 carried to h2 by a script", [V(h1, B), V(h2, None, h1)], "same")
ask("2b reviewer B repairs, C gives a delta verdict carried from B's", [V(h1, B), V(h2, C, h1)], "pass")
ask("2c reviewer B repairs, C's delta verdict, then the carry names C's", [V(h1, B), V(h2, C, h1), V("f" * 40, None, h2)], "pass")
# 3 bot commit
start("b"); commit(S(A)); h = commit(BOT); ask("3a bot commit on top, B reviews", [V(h, B)], "pass")
git("commit", "-q", "--amend", "--no-edit", who=S(B)); h = git("rev-parse", "HEAD"); ask("3b B amends the bot's commit and reviews", [V(h, B)], "same")
start("b2"); commit(("hpo-ledger[bot]", "hpo-ledger[bot]@users.noreply.github.com")); ask("3c a bot of nightly.yml that the list lacks, B reviews", [V("f" * 40, B)], "pass")
# 4 merge of main
start("m"); commit(S(A)); git("checkout", "-q", "main"); commit(S("e" * 12)); git("checkout", "-q", "m")
git("merge", "-q", "--no-ff", "--no-edit", "main", who=S(D)); h = git("rev-parse", "HEAD")
ask("4a D merges main cleanly, B reviews", [V(h, B)], "pass")
git("reset", "-q", "--hard", "HEAD^"); git("merge", "-q", "--no-ff", "--no-edit", "main", who=S(B)); h = git("rev-parse", "HEAD")
ask("4b the reviewer merges main cleanly (no content of its own) and reviews", [V(h, B)], "pass")
# 5 tools that pin a fixed name
start("d"); commit(S(A)); h = commit(S("", "tvofi")); ask("5 delivery_row.sh or handoff_push.sh commits as plain tvofi, B reviews", [V(h, B)], "pass")
# 6 outside contributor, adopted under decision 0017
start("o"); h = commit(("Contributor", "476059+x@users.noreply.github.com")); ask("6 an admitted outside contributor writes, B reviews", [V(h, B)], "pass")
# 7 two helpers of one session
start("p"); h = commit(S(A)); ask("7 fixer and reviewer are two helpers of session A", [V(h, A)], "same")
# 8 a later blocking verdict is not in the reader's list (read() keeps `merge` only)
ask("8 no merge verdict, human commits", [], "none")
print("differ from wanted:", wrong)
