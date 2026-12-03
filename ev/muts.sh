S=/root/wt
m(){ python3 /root/mut.py $S "$@"; }
m repolock 'fcntl.LOCK_EX | fcntl.LOCK_NB)  # mut:repolock' 'fcntl.LOCK_SH | fcntl.LOCK_NB)  # mut:repolock' &
m maintrain 'main_train = (a.base if a.cmd == "batch" else "main") == "main"' 'main_train = False' &
m resolvecall 'a.state_dir = resolve_state_dir(a)' 'a.state_dir = a.state_dir or str(state_root() / "merge_train")' &
m greenat '== "green":  # mut:greenat' '!= "red":  # mut:greenat' &
m livedir 'return held[1].strip() or None if len(held) == 2 else None' 'return None' &
wait
m waitsettle 'if k == 1 and not waits:' 'if k == 1:' &
m finallyclear 'fh.seek(0)
            fh.truncate(0)
            fh.flush()
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)' 'fcntl.flock(fh.fileno(), fcntl.LOCK_UN)' &
m filterall 'check-runs?filter=all"' 'check-runs"' &
m mergedonly '"check_runs") if merged' '"check_runs") if True' &
m waitaccount 'waits, k = waits + 1, k - 1' 'waits, k = waits + 1, k' &
wait
echo ALLDONE
