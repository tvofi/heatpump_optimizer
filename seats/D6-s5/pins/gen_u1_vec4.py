exec(open('pins/gen_u1_vec2.py').read().split("N='9b111749ab'")[0])
H={'hub_solve_writes'}
NOFILTER='''
class _None(dict):
    def __contains__(s,k): return True
    def __getitem__(s,k): return set()
_init=C.Engine.__init__
def _i(self,*a,**k):
    _init(self,*a,**k); self._scalar_params=_None()
C.Engine.__init__=_i'''
METHODS='''
_old=C.Engine._called
def _c(self,roles):
    out=_old(self,roles)
    if sys._getframe(1).f_code.co_name=='_handed':
        for r in list(roles):
            if r[0] in ('self','inst') and r[1] in self.pkg.classes:
                for k in self.pkg.mro(r[1]):
                    for q,f in self.pkg.funcs.items():
                        if f.cls==k and f.kind in ('method','function'):
                            x=(('fn',q,r),*((0,) if len(out) and len(out[0])==2 else (0,())))
                            if x not in out: out.append(x)
    return out
C.Engine._called=_c'''
run('87d3f4c5da','a',W/'tree/87d3f4c5da',only=H,out='old__hub')
run('87d3f4c5da','b',W/'tree/87d3f4c5da',only=H,out='old__hub_nofilter',patch=NOFILTER,timeout=1200)
run('5f8518dafd','c',W/'tree/5f8518dafd',only=H,out='m__hub')
run('5f8518dafd','d',W/'tree/5f8518dafd',only=H,out='m__hub_methods',patch=METHODS,timeout=900)
print('DONE5')
