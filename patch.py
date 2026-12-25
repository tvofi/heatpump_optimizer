"""patch.py <tests/nightly_ha.py>: a run without a result says where it stands. Applied to a box's own copy, never committed.

Adds to each of the three containers a thread that, 240 s and again 300 s after the start, writes to standard error every
thread's stack, every asyncio task with its await chain, and the last 60 lines of home-assistant.log; and lets the outer half print what
a timed-out container had written, which main's file throws away.
"""
import sys

path = sys.argv[1]
text = open(path).read()

inner = '''
def _hang_report() -> None:
    import faulthandler
    import traceback

    def chain(coro, out):
        while coro is not None and len(out) < 40:
            frame = getattr(coro, "cr_frame", None) or getattr(coro, "ag_frame", None) or getattr(coro, "gi_frame", None)
            if frame is not None:
                out.append(f"      {frame.f_code.co_filename}:{frame.f_lineno} {frame.f_code.co_qualname}")
            else:
                out.append(f"      waits on {coro!r}"[:400])
            coro = getattr(coro, "cr_await", None) or getattr(coro, "ag_await", None) or getattr(coro, "gi_yieldfrom", None)
        return out

    def report() -> None:
        for wait in (240.0, 60.0, 600.0):
            time.sleep(wait)
            print("HANG REPORT: threads", file=sys.stderr, flush=True)
            faulthandler.dump_traceback(all_threads=True)
            try:
                import gc
                loops = [o for o in gc.get_objects() if isinstance(o, asyncio.AbstractEventLoop) and o.is_running()]
                for loop in loops:
                    for task in asyncio.all_tasks(loop):
                        print(f"HANG REPORT: task {task.get_name()} done={task.done()} cancelling={task.cancelling()}", file=sys.stderr)
                        print("\\n".join(chain(task.get_coro(), [])), file=sys.stderr, flush=True)
            except Exception:  # noqa: BLE001
                traceback.print_exc()
            try:
                print("HANG REPORT: home-assistant.log", file=sys.stderr)
                print("\\n".join((Path(IN_CONFIG) / LOG_NAME).read_text(errors="replace").splitlines()[-60:]), file=sys.stderr, flush=True)
            except OSError as err:
                print(err, file=sys.stderr, flush=True)

    threading.Thread(target=report, name="hang-report", daemon=True).start()


def _run_inside(args: argparse.Namespace) -> int:
    _hang_report()
'''
a = "\ndef _run_inside(args: argparse.Namespace) -> int:\n"
assert text.count(a) == 1
text = text.replace(a, inner)

b = "    return subprocess.run(command, capture_output=True, text=True, timeout=timeout)\n"
assert text.count(b) == 1
text = text.replace(b, '''    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as err:
        for name, got in (("stdout", err.stdout), ("stderr", err.stderr)):
            got = got.decode(errors="replace") if isinstance(got, bytes) else got or ""
            print(f"TIMED OUT {' '.join(extra or [])} {name}:\\n" + got[-60000:], flush=True)
        raise
''')
c = "\ndef _run_outside(args: argparse.Namespace) -> int:\n"
assert text.count(c) == 1
text = text.replace(c, '''
def _hb_loop(args: argparse.Namespace, rounds: int) -> int:
    """Only the third container, up to ``rounds`` times, stopping at the first that gives no result."""
    for i in range(rounds):
        tmp = Path(tempfile.mkdtemp(prefix="nightly-ha-hb-"))
        config, driver = _stage(tmp, two_zone_dhw=True)
        start = time.monotonic()
        try:
            got = _docker(args.image, config, driver, args.plan_budget, args.timeout,
                          extra=["--heartbeat-only"], caps=("SYS_PTRACE",))
        except subprocess.TimeoutExpired:
            print(f"ROUND {i + 1}: HANG, no result after {args.timeout:g} s", flush=True)
            return 3
        marked = sum(line.startswith(MARKER) for line in got.stdout.splitlines())
        took = time.monotonic() - start
        print(f"ROUND {i + 1}: ended rc={got.returncode} results={marked} after {took:.0f} s", flush=True)
        for line in got.stdout.splitlines():
            if line.startswith(("  ok", "  FAIL")):
                print("   ", line[:300], flush=True)
        if marked != 1 or took > 235:
            print(got.stderr[-60000:], flush=True)
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{rounds} rounds, no hang", flush=True)
    return 0


def _run_outside(args: argparse.Namespace) -> int:
    if os.environ.get("HPO_HB_ROUNDS"):
        return _hb_loop(args, int(os.environ["HPO_HB_ROUNDS"]))
''')
open(path, "w").write(text)
compile(text, path, "exec")
print("patched")
