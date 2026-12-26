VERDICT: PASS
# Batch G, stable Home Assistant arm
head=29f5879b27cb59b8885d99bdaf42b9dd6fa72c4d
ha=2026.12.3 (stable: latest PyPI release; no docker here, image label not read)
python_venv=Python 3.14.7 (main, Sep 29 2026, 15:01:40) [Clang 22.1.3 ]
python_host=Python 3.14.7 (main, Sep 29 2026, 15:01:40) [Clang 22.1.3 ]
commands:
  1 venv+homeassistant==2026.12.3: rc=0
  2 nightly_ha_local.sh 2026.12.3: rc=0
FAIL lines (3 lines after each, in full):
last 40 log lines:
    |   ..   hb:positive_control|     reply_ready (/config/custom_components/heatpump_optimizer/worker_pipe.py:58)
    |   ..   hb:positive_control|     read_reply (/config/custom_components/heatpump_optimizer/worker_pipe.py:151)
    |   ..   hb:positive_control|     _run_in_process (/config/custom_components/heatpump_optimizer/coordinator.py:2007)
    |   ..   hb:positive_control|     WorkerContext.run (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:73)
    |   ..   hb:positive_control|     _WorkItem.run (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:86)
    |   ..   hb:positive_control|     _worker (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:119)
    |   ..   hb:positive_control|     Thread.run (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
    |   ..   hb:positive_control| Thread 27499
    |   ..   hb:positive_control|     _worker (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
    |   ..   hb:positive_control|     Thread.run (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
    |   ..   hb:positive_control| Thread 27498
    |   ..   hb:positive_control|     _worker (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
    |   ..   hb:positive_control|     Thread.run (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
    |   ..   hb:positive_control| Thread 27497
    |   ..   hb:positive_control|     QueueListener.dequeue (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/logging/handlers.py:1559)
    |   ..   hb:positive_control|     QueueListener._monitor (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/logging/handlers.py:1613)
    |   ..   hb:positive_control| Thread 27496
    |   ..   hb:positive_control|     _worker (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
    |   ..   hb:positive_control|     Thread.run (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
    |   ..   hb:positive_control| Thread 27491
    |   ..   hb:positive_control|     _PollLikeSelector.select (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/selectors.py:398)
    |   ..   hb:positive_control|     BaseServer.serve_forever (/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/socketserver.py:235)
    |   ..   hb:positive_control| Thread 27460
    |   ..   hb:positive_control|     _hb_spin (/opt/hpo/nightly_ha.py:2315)
    |   ok   hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
    |   ok   hb:untouched_exit  [max gap 19.3 ms over 2682 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    |   ok   hb:changed_save  [max gap 16.4 ms over 2675 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   ok   hb:menu_saves  [max gap 17.8 ms over 2672 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   ok   run:exit_status  [the container exited 0]
    |   ok   log:no_module_not_found  [0 line(s)]
    |   ok   log:no_worker_exit  [0 line(s)]
    |   ok   log:no_deprecated_member  [0 line(s)]
    |   ok   log:no_integration_traceback  [0 traceback(s) naming heatpump_optimizer]
    |   ok   log:blocking_report_parsed  [0 report(s) blame this package, 0 unparsed]
    |   ok   log:no_new_blocking_call  [0 offender(s) seen; new: []]
    |   ok   log:blocking_pin_not_stale  [0 pinned; fixed but still pinned: []]
    |   ok   log:blocking_positive_control  [1 report(s) inside the probe window: [('import_module', 'custom_components/heatpump_optimizer/__init__.py', '"""Heat Pump Cost Optimizer integration for Home Assistant.')]]
    |   ok   run:all_checks_ran  [72 of 72 ran; missing: []; undeclared: []]
    | 
    | ALL 72 checks PASSED
