import atexit, threading
L = threading.Lock()
W = None
def _read_reply(s): return s
def run(job):
    with L:
        return _read_reply(job)
def _shutdown_pool():
    W.kill()
    if L.acquire(timeout=5):
        L.release()
atexit.register(_shutdown_pool)
