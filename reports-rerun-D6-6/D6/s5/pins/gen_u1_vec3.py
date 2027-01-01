exec(open('pins/gen_u1_vec2.py').read().split("N='9b111749ab'")[0])
N='9b111749ab'
for ab,ns in (('C26',('pin','rt_56_dup_annotate_locals','rt_56c_dup_cast','rt_56d_dup_cast_name','rt_56e_dup_assert_type')),('C28',('pin','rt_58_literal_or_self','rt_58c_literal_ifexp_self'))):
    for n in ns:
        run(N,n,W/'tree/7952d8f9' if n=='pin' else W/'case'/n,ablate=ab,out=f'abl{ab}__{n}')
for n in ('pin','rt_56c_dup_cast','rt_56d_dup_cast_name','rt_56e_dup_assert_type'):
    run('a9e40007d1',n,W/'tree/7952d8f9' if n=='pin' else W/'case'/n)
F={'footprint'}
for code in ('fea8c79dcf',N):
    for t in ('study_all','old_zz_u1_wrapall','old_57_footprint_static_wrap'):
        run(code,t,W/'case'/t,only=F,out=f'fp__{code}__{t}')
print('DONE4')
