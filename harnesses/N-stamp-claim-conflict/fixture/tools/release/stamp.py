import re
def rewrite_claims(text, new_version, title):
    out = []
    for l in text.splitlines():
        if l.startswith("# claims-for:"):
            out.append(f"# claims-for: {new_version}")
        elif l.strip() and not l.startswith("#"):
            continue
        else:
            out.append(l)
    return "\n".join(out) + "\n", None, 0
