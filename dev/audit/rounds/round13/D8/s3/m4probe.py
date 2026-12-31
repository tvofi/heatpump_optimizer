from common import *
for n,c in golden.coordinator_scenarios().items():
    h,e,co=build(c)
    es=collect(co,e,h)
    print(n,len(es),sum(enabled(x) for _,x in es))
    if n in('coord_minimal','coord_all_features'):
        print(' ON ',[p[:3]+'.'+x._attr_translation_key for p,x in es if enabled(x)])
        print(' OFF',[p[:3]+'.'+x._attr_translation_key for p,x in es if not enabled(x)])
footer()
