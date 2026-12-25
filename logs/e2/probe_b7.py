import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *
import pickle, resource, struct
from heatpump_optimizer import worker_pipe as wp

resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
real_read = os.read
HUGE = 10 * 10**9

def reply(label, blob):
    r, w = os.pipe()
    os.write(w, blob); os.close(w)
    asked = []
    def spy(fd, size):
        asked.append(size)
        return real_read(fd, min(size, 65536))  # never allocate the declared size
    os.read = spy
    try:
        with os.fdopen(r, "rb") as stream:
            try:
                res = f"value {wp.read_reply(stream, 5.0)!r}"
            except BaseException as err:
                res = f"raised {type(err).__name__}: {str(err)[:80]}"
    finally:
        os.read = real_read
    show(f"{label} result", res)
    show(f"{label} largest os.read asked", max(asked, default=0))

reply("10GB FRAME", b"\x80\x05\x95" + struct.pack("<Q", HUGE))
reply("10GB BINBYTES8", b"\x80\x05\x8e" + struct.pack("<Q", HUGE))
reply("10GB BINUNICODE8", b"\x80\x05\x8d" + struct.pack("<Q", HUGE))
reply("ORDINARY reply", pickle.dumps(("ok", [1.0, 2.0]), protocol=pickle.HIGHEST_PROTOCOL))
