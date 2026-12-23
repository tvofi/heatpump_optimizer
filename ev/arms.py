import sys;sys.path.insert(0,sys.argv[1]+"/tools/audit")
import operation_runner as o,time;t=time.time();print(o.self_test(),round(time.time()-t,1))
