"""send_job against a real worker and real processes: cold start, a stopped reader, a dead reader, whole delivery."""
import os,sys,time,subprocess,pickle,signal,threading
sys.path[:0]=["tests/hastub","custom_components"]
from heatpump_optimizer import worker_pipe as wp
W=[sys.executable,"custom_components/heatpump_optimizer/process_worker.py"]
def pop(cmd=W): return subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
job=pickle.dumps((len,(b"x"*(8<<20),)))
for i in range(2):
    p=pop(); t=time.monotonic(); wp.send_job(p.stdin,job); a=time.monotonic()-t; print("8 MiB to a fresh worker: sent",round(a,2),"s reply",wp.read_reply(p.stdout,60)); 
    wp.send_job(p.stdin,job); print(" again on the same pipe",wp.read_reply(p.stdout,60)); p.stdin.close(); print(" exit",p.wait(10))
# a worker that starts reading only after 5 s: under and over the deadline
slow=[sys.executable,"-c","import time,sys,pickle;time.sleep(5);f,a=pickle.load(sys.stdin.buffer);sys.stdout.buffer.write(pickle.dumps(('ok',f(*a))));sys.stdout.flush()"]
for lim in(20.0,2.0):
    wp.REPLY_FRAME_TIMEOUT_S=lim; p=pop(slow); t=time.monotonic()
    try: wp.send_job(p.stdin,job); r=wp.read_reply(p.stdout,30)
    except Exception as e: r=type(e).__name__
    print(f"reader wakes after 5 s, deadline {lim:g}:",r,round(time.monotonic()-t,2)); p.kill(); p.wait()
wp.REPLY_FRAME_TIMEOUT_S=3.0
p=pop(); os.kill(p.pid,signal.SIGSTOP); t=time.monotonic()
try: wp.send_job(p.stdin,job); r="sent"
except Exception as e: r=type(e).__name__
print("stopped worker:",r,round(time.monotonic()-t,2)); p.kill(); p.wait()
p=pop(); p.kill(); p.wait()
try: wp.send_job(p.stdin,job); r="sent"
except Exception as e: r=type(e).__name__
print("dead worker:",r)
