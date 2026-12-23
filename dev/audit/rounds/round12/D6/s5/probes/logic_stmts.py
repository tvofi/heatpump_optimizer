"""usage: f.py src... (\\n for newline) -> footprint.logic_stmts of each"""
import ast,sys
sys.path.insert(0,'tools/audit')
from archscore.metrics import footprint as F
print(' '.join(str(F.logic_stmts(ast.parse(s.replace('\\n','\n')))) for s in sys.argv[1:]))
