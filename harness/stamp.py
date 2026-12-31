"""Run a command; prefix each output line with the seconds since start; last line: rc and wall."""
import subprocess,sys,time
t=time.monotonic()
p=subprocess.Popen(sys.argv[2:],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace',bufsize=1)
with open(sys.argv[1],'w',buffering=1) as f:
    for l in p.stdout: f.write('%.2f\t%s'%(time.monotonic()-t,l))
    f.write('%.2f\tEND rc=%d\n'%(time.monotonic()-t,p.wait()))
