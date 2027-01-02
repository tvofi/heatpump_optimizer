"""How long the board takes with many live jobs, and how long one sign of life and one claim take beside it."""
import os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobs, trial
n = int(sys.argv[1]); d = trial.world(2); b = trial.brief(d, "b", Kind="fix", Model="opus")
text = open(b).read() + "x" * 4000
names = {f"j{k:03d}.md": jobs.blob(text + str(k)) for k in range(n)}
assert jobs.push((jobs.Q, None, jobs.commit(jobs.tree(names), "many")))
os.chdir(d + "/c1")
recs = [(jobs.JOB + f"j{k:03d}", None, jobs.commit(jobs.tree({"RESULT.md": jobs.blob(f"Done: {'a' * 40}\n")} if k % 10==0 else {}), f"take {k}")) for k in range(n - 5)]
assert jobs.push(*recs)
os.chdir(d + "/c0")
for what in ("first", "again"):
    t = time.time(); x = jobs.board(); print(f"board, {n} jobs, {what}: {time.time() - t:.2f} s, {len(x)} lines: {sum(l.startswith('RETURNED') for l in x)} returned, {sum(l.startswith('OPEN') for l in x)} open")
t = time.time(); jid, _ = jobs.take("opus"); print(f"take among {n}: {time.time() - t:.2f} s ({jid})")
t = time.time(); jobs.say(jid, "here"); print(f"say: {time.time() - t:.2f} s")
