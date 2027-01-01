"""Round 2: what is new in the spike, attacked. usage: breaks.py <dir holding seats.py>   Prints one line per try; `!!` where the answer is not the wanted one."""
import contextlib, io, os, subprocess, sys, tempfile
sys.path.insert(0, sys.argv[1]); import seats
A, B, C = "a" * 12, "b" * 12, "c" * 12
H1, H2 = f"{1:040x}", f"{2:040x}"
def com(body, i=1): return {"id": i, "created_at": f"{i:03}", "user": {"login": seats.APPROVER}, "body": body}
def head(h): return f"Fix review: merge {h}\n"
odd = 0
def t(label, commits, comments, want):
    global odd; got, why = seats.judge(commits, seats.verdicts(comments)); odd += got != want
    print(f"{'ok' if got == want else '!!'} {label}: {got} (wanted {want}) -- {why}")
wa = [seats.co(1, A)]
print("-- helper")
t("writer A's helper", wa, [com(head(H1) + f"Seat: {A} helper\n")], "helper")
t("CRLF line ends", wa, [com((head(H1) + f"Seat: {A} helper\n").replace("\n", "\r\n"))], "helper")
t("'helper' spelled with a capital or a full stop", wa, [com(head(H1) + f"Seat: {A} helper.\n")], "missing")
t("hash in backticks", wa, [com(head(H1) + f"Seat: `{A}`\n")], "missing")
t("A's helper and an independent reviewer B at one head", wa, [com(head(H1) + f"Seat: {A} helper\n"), com(head(H1) + f"Seat: {B}\n", 2)], "helper")
t("A's helper first, then A plain at a later head carried from it", wa + [seats.co(2, C)], [com(head(H1) + f"Seat: {A} helper\n"), com(head(H2) + f"Carried from {H1}\nSeat: {A}\n", 2)], "same")
t("two writers A and C, helper of A, C plain", wa + [seats.co(2, C)], [com(head(H2) + f"Seat: {A} helper\nSeat: {C}\n")], "same")
t("a helper of B repaired as B; helper of B reviews", wa + [seats.co(2, B)], [com(head(H2) + f"Seat: {B} helper\n")], "helper")
print("-- several verdicts")
t("two verdicts in one comment, only the second has a seat line", wa, [com(head(H1) + "no line\n" + head(H1) + f"Seat: {B}\n")], "missing")
t("a verdict without a line beside one with a line, two comments", wa, [com(head(H1)), com(head(H1) + f"Seat: {B}\n", 2)], "missing")
print("-- names")
M = seats.MAIL
t("both bases, one session, it reviews", [(H1, (f"tvofi {A}", M), (f"hpo-fixer {A}", M))], [com(head(H1) + f"Seat: {A}\n")], "same")
t("bare author, hashed committer (update_pr.sh as on main)", [(H1, ("tvofi", M), (f"hpo-fixer {A}", M))], [com(head(H1) + f"Seat: {A}\n")], "same")
for e in ({"HPO_SEAT_ID": "session_1234"}, {"HPO_SEAT_ID": "fixer-tariff-1"}, {"HPO_SEAT_ID": "fixer-tariff-2"}): print("  ", e, "->", seats.me(e) or "(empty)")
print("-- report: a commit whose tree has no seats.py, bare author, hashed committer who also reviews")
R = tempfile.mkdtemp()
def git(*a, an="x", cn=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_AUTHOR_NAME=an, GIT_COMMITTER_NAME=cn or an, GIT_AUTHOR_EMAIL=M, GIT_COMMITTER_EMAIL=M)
    return subprocess.run(["git", "-C", R, *a], env=env, capture_output=True, text=True, check=True).stdout.strip()
git("init", "-qb", "main"); git("commit", "-q", "--allow-empty", "-m", "base"); git("checkout", "-qb", "f")
git("commit", "-q", "--allow-empty", "-m", "w", an=f"hpo-fixer {C}"); git("commit", "-q", "--allow-empty", "-m", "picked", an="tvofi", cn=f"hpo-fixer {A}"); h = git("rev-parse", "HEAD")
git("checkout", "-q", "main"); git("merge", "-q", "--no-ff", "-m", "Merge pull request #7 from tvofi/f", "f"); git("update-ref", "refs/remotes/origin/main", "HEAD")
seats.pages = lambda *a, **k: [com(head(h) + f"Seat: {A}\n")]
o = io.StringIO()
with contextlib.redirect_stdout(o): seats.report(R, "2000-01-01")
l = o.getvalue().splitlines()[0].replace(R, "<repo>"); odd += " same" not in l; print("ok" if " same" in l else "!!", l, "(wanted same)")
print("not as wanted:", odd)
