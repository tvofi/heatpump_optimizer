"""apply.py <worktree> <id>: take one item out; refuses unless each old text occurs exactly n times."""
import pathlib,sys
W,i=sys.argv[1:];P=pathlib.Path(W)/'custom_components/heatpump_optimizer'
S={
'c1':('entry_tasks.py',[("        if task is None:  # the bare test stub closes the coroutine\n            return None\n","",1),
 ("        if task is not None:  # with the work it waits for: a setup that gives up on it gives up on both\n            _LEFT.setdefault(self._entry, set()).update({task, *self._stop, *([refresh] if refresh else ())})","        _LEFT.setdefault(self._entry, set()).update({task, *self._stop, *([refresh] if refresh else ())})",1)]),
'c2':('worker_pipe.py',[("    try:\n        fd = stream.fileno()\n    except (AttributeError, OSError, ValueError):\n        stream.write(job)\n        stream.flush()\n        return\n","    fd = stream.fileno()\n",1),
 ("    try:\n        fd = stdout.fileno()\n    except (AttributeError, OSError, ValueError):\n        return pickle.load(stdout)\n","    fd = stdout.fileno()\n",1)]),
'c3':('solve_gate.py',[('SolveGate(entry_id=getattr(getattr(owner, "entry", None), "entry_id", None))','SolveGate(entry_id=owner.entry.entry_id)',1)]),
}
f,rs=S[i];p=P/f;s=p.read_text()
for o,n,k in rs:
    assert s.count(o)==k,(i,s.count(o),o[:60]); s=s.replace(o,n)
p.write_text(s);print('applied',i)
