# entity.py's module docstring says "Nothing here imports from the package". Prints the number of
# run-time (not TYPE_CHECKING) relative imports of the package in the file while that sentence
# stands (0 once the sentence is corrected or the imports are gone). Arg: file path (default: tree).
# NULL=1 counts the same for button.py, whose docstring makes no such claim (prints 0).
import ast, os, sys
path = sys.argv[1] if len(sys.argv) > 1 else 'custom_components/heatpump_optimizer/entity.py'
if os.environ.get('NULL'):
    path = 'custom_components/heatpump_optimizer/button.py'
src = open(path).read(); tree = ast.parse(src)
claim = 'Nothing here imports from the package' in ' '.join((ast.get_docstring(tree) or '').split())
n = 0
for node in tree.body:  # module level only: the TYPE_CHECKING block is an If, skipped
    if isinstance(node, ast.ImportFrom) and node.level >= 1:
        n += 1
print(n if claim else 0)
