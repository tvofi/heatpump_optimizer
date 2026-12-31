"""Each new line of the round-5 repair removed in turn: mut5.py ROOT WORK WORKERS. The list is this reviewer's; the runner is mutx.py's."""
import pathlib, sys
_p = pathlib.Path(__file__).resolve().parent
_s = (_p / "mutx.py").read_text(); _root, _work, _nw = sys.argv[1:4]
sys.argv = ["mutx.py", _root, _work, "L", _nw]
_head, _tail = _s.split('L = [("null-x"')[0], "def run(m):" + _s.split("def run(m):")[1]
exec(_head)
def raw(kind, a):  # the line back to a bare print
    return (f"{kind}-bare-print", a, a.replace("_say(", "print("))
def gone(kind, a): return (f"{kind}-not-said", a, a.replace("_say(", "str("))
R, N, E, U = '            _say(f"train.sh: LEASE REFUSE', '                _say(f"train.sh: LEASE RENEW', '            _say(f"train.sh: LEASE END', '    _say(f"train.sh: LEASE UNWATCHED'
L = [("null", "", ""),
("say-does-not-catch", "        print(line, flush=True)\n    except OSError:\n        pass\n", "        print(line, flush=True)\n    finally:\n        pass\n"),
("say-silent", "        print(line, flush=True)\n    except OSError:", "        str(line)\n    except OSError:"),
("say-no-flush", "        print(line, flush=True)\n    except OSError:", "        print(line)\n    except OSError:"),
raw("refuse", R), raw("renew", N), raw("end", E), raw("unwatched", U), gone("refuse", R), gone("renew", N), gone("end", E), gone("unwatched", U),
("nul-uncaught", "    except (OSError, ValueError, subprocess.TimeoutExpired):", "    except (OSError, subprocess.TimeoutExpired):"),
("hang-uncaught", "    except (OSError, ValueError, subprocess.TimeoutExpired):", "    except (OSError, ValueError):"),
("no-time-limit", "text=True, timeout=15, env", "text=True, env"),
("list-uncaught", "    except (OSError, ValueError, TypeError) as e:", "    except (OSError, ValueError) as e:"),
("abbreviated", ", allow_abbrev=False", "")]
T = []
exec(_tail)
