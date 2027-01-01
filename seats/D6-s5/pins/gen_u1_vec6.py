exec(open('pins/gen_u1_vec2.py').read().split("N='9b111749ab'")[0])
for n in ('pin','rt_58_literal_or_self','rt_58c_literal_ifexp_self'):
    run('9b111749ab',n,W/'tree/7952d8f9' if n=='pin' else W/'case'/n,only={'structure','literal_clone_copies'},ablate='C28',out='ablC28__'+n,timeout=30)
