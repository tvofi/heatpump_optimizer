exec(open('pins/gen_u1_vec2.py').read().split("N='9b111749ab'")[0])
for n in ('rt_56c_dup_cast','rt_56d_dup_cast_name','rt_56e_dup_assert_type'):
    run('a9e40007d1',n,W/'case'/n,only={'structure'},out='first_s__'+n,timeout=30)
run('a9e40007d1','pin',W/'tree/7952d8f9',only={'structure'},out='first_s__pin',timeout=30)
