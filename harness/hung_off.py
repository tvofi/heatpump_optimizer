s=open('tests/features_cycle.py').read().replace('__file__','"tests/features_cycle.py"')
i=s.index('_fh_hung = _asyncio.run(_fh_hung_scn())')
print(s[:i]); print('''
import signal
def _t(*_a): raise TimeoutError("scenario")
signal.signal(signal.SIGALRM,_t)
for off,stale in ((True,False),(False,True)):
    for n in (0,1,2):
        signal.alarm(8)
        try: r=_asyncio.run(_fh_hung_scn("displace", stale=stale, off=off, ticks=n))
        except BaseException as e: r=repr(e)
        signal.alarm(0)
        print("HUNG off=%s stale=%s ticks=%d"%(off,stale,n), r, flush=True)
''')
