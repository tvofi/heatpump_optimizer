import os,sys,pickle,time
sys.path[:0]=[os.path.join(os.getcwd(),"custom_components")]
from heatpump_optimizer import worker_pipe as wp
class C:
    def __init__(s,v): s.v=list(v)
    def monotonic(s): return s.v.pop(0) if len(s.v)>1 else s.v[0]
T=wp.REPLY_FRAME_TIMEOUT_S
for name in ("read","send"):
    r,w=os.pipe()
    wp.time=C([100.0,100.0+T])
    try:
        if name=="read":
            os.write(w,b"last")
            print("read", wp.frame_reader(r,T).read(4))
        else:
            wp.send_job(os.fdopen(w,"wb",0),b"job"); print("send ok", os.read(r,9))
    except Exception as e: print(name,type(e).__name__)
