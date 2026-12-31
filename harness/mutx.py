"""Removals at the smaller tool: mut.py ROOT WORK L|T WORKERS (the reviewer's harness, its list re-pointed). Each file's own self-test must go red."""
import pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
root, work = (pathlib.Path(a).resolve() for a in sys.argv[1:3]); which, nw = sys.argv[3], int(sys.argv[4])
F = {"L": "tools/audit/seat/hooks/liveness.py", "T": "tools/audit/seat/train.sh"}[which]
L = [("null-x", "", ""),
("origin-timeout-uncaught", "    except (OSError, subprocess.TimeoutExpired):\n        return None\n    for ln", "    except OSError:\n        return None\n    for ln"),
("origin-no-timeout", "text=True, timeout=15, env", "text=True, env"),
("lease-list-uncaught", "    except (OSError, ValueError, TypeError) as e:", "    except (OSError, ValueError) as e:"),
("registered-repo-dropped", '"repo": data.get("repo")}', '"repo": None}'),
("start-any-flag-abbreviated", ", allow_abbrev=False", ""),
("hook-refuse-silent", '            out.append("REFUSE loop "', '            str("REFUSE loop "')]
T = [("lease-not-checked-at-all", "|| die \"$lease_note\"", "|| :"), ("held-pid-not-probed", '[ -n "$held" ] && kill -0 "$held" 2>/dev/null &&', '[ -n "$held" ] &&')]
def run(m):
    n, a, b = m; d = work / n; d.mkdir(parents=True)
    for r in ("tools/audit/seat", "tests/throwaway_git.py", "tests/throwaway_git.sh"):
        t = d / r; t.parent.mkdir(parents=True, exist_ok=True); (shutil.copytree if (root / r).is_dir() else shutil.copy)(root / r, t)
    p = d / F; s = p.read_text()
    if a:
        if s.count(a) != 1: return n, "NOT APPLIED", s.count(a)
        p.write_text(s.replace(a, b))
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    try: r = subprocess.run((["bash"] if which == "T" else [sys.executable, "-I"]) + [str(p), "--self-test"], capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired: return n, "TIMEOUT", ""
    x = [l.strip()[:170].replace(str(work), "<w>") for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l or "REFUSE: self-test" in l or "Error" in l]
    return n, "green" if r.returncode == 0 else "red", x[:2]
sel = sys.argv[5:]
with ThreadPoolExecutor(nw) as ex:
    for n, r, x in ex.map(run, [m for m in (L if which == "L" else T) if not sel or m[0] in sel]): print(f"{n:32} {r} {x}", flush=True)
