# (file, old, new) -- each applied alone, exactly once
M = [
 ("tests/typing_ruler.py", "    if have < latest:\n", "    if have > latest:\n"),
 ("tests/typing_ruler.py", '        return "unread", f"the stable', '        return "behind", f"the stable'),
 ("tests/typing_ruler.py", '        return "behind", f"the lock pins no', '        return "ok", f"the lock pins no'),
 ("tests/typing_ruler.py", '        return 1 if status == "behind" else 0\n', '        return 0\n'),
 ("tests/typing_ruler.py", 'm = re.fullmatch(r"(\\d+)\\.(\\d+)\\.(\\d+)", version.strip())', 'm = re.match(r"(\\d+)\\.(\\d+)\\.(\\d+)", version.strip())'),
 ("tests/typing_ruler.py", "    if have < latest:\n", "    if have <= latest:\n"),
 ("tests/typing_ruler.py", 'm.group(2)\n        for m in re.finditer(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==(\\S+)", text, re.M)', 'm.group(2)\n        for m in re.finditer(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==(\\S+)", text)'),
 ("tests/typing_ruler.py", '    return re.sub(r"[-_.]+", "-", name.lower())', '    return name'),
 (".github/actions/nightly-ha/action.yml", "if: ${{ !cancelled() && inputs.image == 'stable'", "if: ${{ inputs.image == 'stable'"),
 (".github/actions/nightly-ha/action.yml", "&& inputs.resolve-only != 'true' }}\n      shell: bash\n      env:\n        STABLE_HA", "}}\n      shell: bash\n      env:\n        STABLE_HA"),
 (".github/actions/nightly-ha/action.yml", "inputs.image == 'stable' && inputs.resolve-only", "inputs.image == 'floor' && inputs.resolve-only"),
 (".github/actions/nightly-ha/action.yml", "STABLE_HA: ${{ steps.tag.outputs.version }}", "STABLE_HA: ${{ steps.tag.outputs.tag }}"),
]
