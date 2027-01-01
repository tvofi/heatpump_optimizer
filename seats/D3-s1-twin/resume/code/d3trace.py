"""First-execution log of the package's lines, one process each (imported by a .pth of the tracing venv).
Each hit is one line `monotonic file line` in $D3TRACE/<pid>.txt; the variable is looked up in the parents'
environments when a test dropped it."""
import fcntl, os, sys, time
KEY = "custom_components/heatpump_optimizer/"


def _dir():
    if os.environ.get("D3TRACE"):
        return os.environ["D3TRACE"]
    pid = os.getppid()
    while pid > 1:
        try:
            for kv in open(f"/proc/{pid}/environ", "rb").read().split(b"\0"):
                if kv.startswith(b"D3TRACE="):
                    return kv[8:].decode()
            pid = int(open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[1])
        except OSError:
            return None
    return None


def install():
    d = _dir()
    if not d:
        return
    mon, clock, write = sys.monitoring, time.monotonic, os.write
    low = os.open(f"{d}/{os.getpid()}.txt", os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    fd = fcntl.fcntl(low, fcntl.F_DUPFD_CLOEXEC, 900)     # high: tests count and reuse low ones
    os.close(low)
    names, seen = {}, set()

    def line(code, n):
        f = code.co_filename
        rel = names.get(f)
        if rel is None:
            k = f.rfind(KEY)
            rel = names[f] = f[k:] if k >= 0 else ""
        if rel and (rel, n) not in seen:
            seen.add((rel, n))
            write(fd, f"{clock()} {rel} {n}\n".encode())
        return mon.DISABLE
    mon.use_tool_id(4, "d3")
    mon.register_callback(4, mon.events.LINE, line)
    mon.set_events(4, mon.events.LINE)


install()
