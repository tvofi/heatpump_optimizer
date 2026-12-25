import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *
import subprocess, threading, time, pickle
from heatpump_optimizer import worker_pipe as wp

wp.REPLY_FRAME_TIMEOUT_S = 2.0

def send(label, child_code, size):
    child = subprocess.Popen([sys.executable, "-c", child_code], stdin=subprocess.PIPE)
    box = []
    def work():
        t0 = time.monotonic()
        try:
            wp.send_job(child.stdin, b"x" * size)
            box.append("sent")
        except BaseException as err:
            box.append(f"raised {type(err).__name__}: {err}")
        box.append(round(time.monotonic() - t0))
    th = threading.Thread(target=work, daemon=True); th.start(); th.join(8.0)
    show(f"{label} send_job", box[0] if box else "still blocked after 8 s (deadline 2 s)")
    child.kill(); child.wait(); th.join(5.0)
    show(f"{label} after the child is killed", box[0] if box else "still blocked")

send("CHILD NEVER READS, 8 MB job", "import time; time.sleep(60)", 8 << 20)
send("ORDINARY child reads, 8 MB job", "import sys; sys.stdin.buffer.read()", 8 << 20)
