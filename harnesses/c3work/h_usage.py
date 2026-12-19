import sys, re, ast
p, flag = sys.argv[1], sys.argv[2]
src = open(p).read(); doc = ast.get_docstring(ast.parse(src)) or ""
m = re.search(re.escape(flag) + r" \{([^}]*)\}", doc)
docset = set(m.group(1).split(",")) if m else set()
c = re.search(r'add_argument\("' + re.escape(flag) + r'", choices=\(([^)]*)\)', src)
code = set(re.findall(r'"([^"]+)"', c.group(1)))
print(len(code - docset))
