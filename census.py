"""What the census of hand-written number reads sees: the change's own sites, new spellings, the neighbours' trees.

    python3 census.py REPO BASE HEAD [REF ...]   (PYTHONPATH: the head tree's tests/hastub and tests)
"""
import ast
import subprocess
import sys

import finite_boundary as fb

repo, base, head, refs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
PKG = "custom_components/heatpump_optimizer"


def git(*args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def sources(rev):
    names = [n for n in git("ls-tree", "--name-only", rev, f"{PKG}/").split() if n.endswith(".py")]
    return {n.rsplit("/", 1)[1]: git("show", f"{rev}:{n}") for n in names}


def functions(text):
    out = {}

    def walk(node, where):
        for c in ast.iter_child_nodes(node):
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = f"{where}.{c.name}".lstrip(".")
                if not isinstance(c, ast.ClassDef):
                    out[q] = ast.dump(c)
                walk(c, q)
            else:
                walk(c, where)
    walk(ast.parse(text), "")
    return out


was, now = sources(base), sources(head)
found_was, found_now = fb._hand_reads(was), fb._hand_reads(now)
print("reads at the base", sum(found_was.values()), "in", len(found_was), "functions; at the head", sum(found_now.values()), "in", len(found_now))
touched = []
for name in now:
    a, b = functions(was.get(name, "")), functions(now[name])
    touched += [f"{name}::{q}" for q in a if q not in b or a[q] != b[q]]
unseen = [s for s in touched if s not in found_was]
print("changed or removed functions", len(touched), "| the census saw no hand-written read in them at the base:", len(unseen))
for s in unseen:
    print("  UNSEEN", s)

PLANTS = {
    "guarded float": "try:\n        x = float(v)\n    except (TypeError, ValueError):\n        x = None",
    "guarded Decimal": "try:\n        x = Decimal(v)\n    except ValueError:\n        x = None",
    "guarded Decimal, InvalidOperation": "try:\n        x = Decimal(v)\n    except InvalidOperation:\n        x = None",
    "guarded np.float64": "try:\n        x = np.float64(v)\n    except ValueError:\n        x = None",
    "guarded np.asarray": "try:\n        x = np.asarray(v, dtype=float)\n    except ValueError:\n        x = None",
    "guarded round": "try:\n        x = round(v)\n    except TypeError:\n        x = None",
    "guarded math.floor": "try:\n        x = math.floor(v)\n    except TypeError:\n        x = None",
    "guarded math.isfinite": "try:\n        x = math.isfinite(v)\n    except TypeError:\n        x = None",
    "guarded complex": "try:\n        x = complex(v)\n    except ValueError:\n        x = None",
    "guarded json.loads": "try:\n        x = json.loads(v)\n    except ValueError:\n        x = None",
    "guarded ast.literal_eval": "try:\n        x = ast.literal_eval(v)\n    except ValueError:\n        x = None",
    "guarded arithmetic": "try:\n        x = v + 0.0\n    except TypeError:\n        x = None",
    "guarded v.__float__()": "try:\n        x = v.__float__()\n    except AttributeError:\n        x = None",
    "float under AttributeError and KeyError": "try:\n        x = float(v)\n    except (AttributeError, KeyError):\n        x = None",
    "unguarded float of a get": "x = float(w.get('x', 0.0))",
    "unguarded float of an item": "x = float(w['x'])",
    "unguarded float of an attribute's get": "x = float(w.attributes.get('x'))",
    "unguarded int of raw's item": "raw = w\n    x = int(raw['x'])",
    "hasattr __float__": "x = v if hasattr(v, '__float__') else None",
    "isinstance Real": "x = v if isinstance(v, Real) else None",
    "isinstance numbers.Number": "x = v if isinstance(v, numbers.Number) else None",
    "isinstance np.number": "x = v if isinstance(v, np.number) else None",
    "isinstance np.floating": "x = v if isinstance(v, np.floating) else None",
    "isinstance SupportsFloat": "x = v if isinstance(v, SupportsFloat) else None",
    "isinstance int | float": "x = v if isinstance(v, int | float) else None",
    "type(v) in (int, float)": "x = v if type(v) in (int, float) else None",
    "type(v) is float": "x = v if type(v) is float else None",
    "v.__class__ is float": "x = v if v.__class__ is float else None",
    "match int() | float()": "match v:\n        case int() | float():\n            x = v\n        case _:\n            x = None",
    "str isdigit": "x = int(v) if v.isdigit() else None",
    "regex": "x = float(v) if re.fullmatch('[0-9.]+', v) else None",
    "suppress": "x = None\n    with suppress(ValueError):\n        x = float(v)",
    "bare except": "try:\n        x = float(v)\n    except:\n        x = None",
    "except Exception, last statement": "try:\n        w = v.x\n        x = float(w)\n    except Exception:\n        x = None",
    "except Exception, inside an expression": "try:\n        x = {'a': float(v)}\n    except Exception:\n        x = None",
    "map": "try:\n        x = list(map(float, v))\n    except ValueError:\n        x = None",
    "np.isfinite guard": "x = v if np.isfinite(v) else None",
    "vol.Coerce": "x = vol.Coerce(float)(v)",
}
for what, body in PLANTS.items():
    n = fb._hand_reads({"m.py": f"_PLAIN = (int, float)\n\n\ndef plant(v, w=None):\n    {body}\n    return x\n"})["m.py::plant"]
    print(f"  PLANT {'seen  ' if n else 'UNSEEN'} {what}")

for ref in refs:
    tip = git("rev-parse", ref).strip()
    fork = git("merge-base", base, tip).strip()
    theirs, before = fb._hand_reads(sources(tip)), fb._hand_reads(sources(fork))
    new = {s: (before.get(s, 0), n) for s, n in sorted(theirs.items()) if n > before.get(s, 0)}
    known = [s for s in new if s in fb._HAND_READ_DISPOSITIONS or s.startswith(fb._LEAVING)]
    print(f"NEIGHBOUR {ref.rsplit('/', 1)[1]} {tip[:10]} adds reads at {len(new)} sites; listed or leaving: {len(known)}")
    for s, v in new.items():
        print("   ", s, v)
