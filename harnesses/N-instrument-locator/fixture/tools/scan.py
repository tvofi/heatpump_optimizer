def scan(text):
    out, i, n, line = [], 0, len(text), 1
    while i < n:
        c = text[i]
        if c == "\n":
            line += 1; i += 1
        elif c == '"':
            j = i + 1
            while j < n and text[j] != c:
                if text[j] == "\\":
                    j += 1
                    if j < n and text[j] == "\n":
                        line += 1
                elif text[j] == "\n":
                    line += 1
                    break
                j += 1
            out.append(line); i = j + 1
        else:
            i += 1
    return out


def report(rows):
    lines = []
    for r in rows:
        lines += [str(r)]
    return lines
