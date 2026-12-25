"""row-level corrections, where one arm of a group has another verdict than the group. (module, enclosing def or None, text part or None) -> verdict, experiment, reason, note"""
import pathlib
E=dict((l.split('|')[0],l.split('|')) for l in pathlib.Path('A4/out/exp.txt').read_text().splitlines())
def x(e): return E[e][1],e,'none found',E[e][2]
OV=[
(('worker_pipe','frame_reader','size > left_bytes'),x('b7')),
(('worker_pipe','frame_reader',None),('OUT','read','actuator or data safety','moved with its rule: the reply frame under one deadline')),
(('worker_pipe','read_reply',None),('KEEP','read','actuator or data safety',"the wait and the frame each bounded; its no-descriptor arm (an except handler, no census row) is experiment c2: REMOVE")),
(('entry_tasks','EntryTasks.spawn','task is None'),x('c1')),
(('entry_tasks','EntryTasks.end_soon','task is not None'),x('c1')),
(('freq_control',None,'reader is not None'),x('b9')),
(('coordinator',None,'len(parts) > 1'),x('b9')),
(('store','_bound_epoch','isinstance(value, str)'),('MERGE','b1','actuator or data safety',E['b1'][2])),
(('store','_bound_epoch','isdecimal'),('MERGE','b1','actuator or data safety',E['b1'][2])),
(('store','_bound_epoch',None),('KEEP','read','actuator or data safety','a numeric stamp ahead of the clock read as honest until the clock passed it; one rule for every declared field')),
(('store','_EPOCH',None),('KEEP','read','actuator or data safety','declares the numeric stamps')),
(('store','_COUNT_AT',None),('KEEP','read','actuator or data safety','declares the numeric stamps')),
(('coordinator','_interval_in_force',None),('KEEP','read','physics','an experiment runs at its own shorter interval')),
(('coordinator','_schedule_next_cycle',None),('KEEP','read','physics','an experiment runs at its own shorter interval')),
]
def fix(m,q,text):
    for (a,b,c),v in OV:
        if a==m and (b is None or q==b or q.startswith(b+'.')) and (c is None or c in text): return v
