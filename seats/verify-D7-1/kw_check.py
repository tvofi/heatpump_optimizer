"""The two 'string' rows v_unread.py leaves at optimizer.py:3949: are they keyword names of the OptimizationResult(...) call (a store), which a call with many keywords builds as a dict of constants?
Run from the tree root: python3 $HOME/verify-D7-1/kw_check.py"""
import ast
t=ast.parse(open("custom_components/heatpump_optimizer/optimizer.py").read())
c=[n for n in ast.walk(t) if isinstance(n,ast.Call) and n.lineno==3949 and ast.unparse(n.func)=="OptimizationResult"]
k={x.arg for n in c for x in n.keywords}
print("RESULT keyword_names_not_reads=%d count"%len(k&{"upper_slab_temp_trajectory","wood_temp_trajectory"}), "of", len(k))
