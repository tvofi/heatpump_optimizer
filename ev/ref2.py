import sys; sys.path.insert(0,".."); import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): from ref import *
for cool in (21.0,17.0,14.0,12.0):
    for mode in ("none","smart_write"):
        g=two(cool=cool,share=(1.0,0.0)); g[1]=replace(g[1],emitter_kind="direct",slab_mass_kwh_per_k=0.0,slab_transfer_kw_per_k=0.0,ua_share=0.3)
        ref(f"store room at {cool}, no emitter",g,mode,-5.0)
        ref(f"store room at {cool}, 1% emitter",[replace(g[0],emitter_share=0.99),replace(g[1],emitter_share=0.01)],mode,-5.0)
