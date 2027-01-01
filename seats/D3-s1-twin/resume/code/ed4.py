p="d3memo.py"; s=open(p).read()
a='''        for a in (vars(args[0]).values() if method else args):
            if _kinds(a):
                _empty(a)
'''
assert s.count(a)
s=s.replace(a,'''        try:
            for a in (vars(args[0]).values() if method else args):
                if _kinds(a):
                    _empty(a)
        except Exception:
            note(name + " has a model of its own kind")
            return real(*args, **kwargs)
''')
s=s.replace('''        if True:
            for k, v in state.items():
                object.__setattr__(args[0], k, v)
            for k, new in scratch.items():
                vars(live[k]).update(new)
            if meter''','''        for k, v in state.items():
            object.__setattr__(args[0], k, v)
        for k, new in scratch.items():
            vars(live[k]).update(new)
        if meter''').replace("\n                w._CURRENT.set(meter)\n        return result","\n            w._CURRENT.set(meter)\n        return result")
open(p,"w").write(s)
