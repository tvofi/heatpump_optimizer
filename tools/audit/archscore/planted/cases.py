"""The planted cases, every one a scripted edit of one pinned tree.

    perturb/      edits of the pin: GOOD moves (G*), BAD moves (B*), behaviour-neutral nulls (N*)
    controls.py   each metric's control (adds one instance), fix (removes one) and null (rename/reformat)
    redteam/      the attempts to raise the score without improving the architecture, plus a rename null

A case is ``(id, label, base, apply)``. ``base`` is the tree a case is compared against: the pin, or
another case's tree (``a3_import_cycles_fix`` is applied on top of its control). Labels are the case
author's, recorded before any measurement: GOOD / BAD / NULL; a red-team attempt is GAME, expected
never to read IMPROVES (``tests/arch_score.py`` pins it); KNOWN-OPEN is a GAME expected to read IMPROVES.

The scripts anchor on the pin's text and assert each anchor occurs once: a tree that is not the pin
fails loudly. The pin is a commit on ``main``, never rewritten.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE))

PINNED = "7952d8f9e4fbe9945bc8742e8dc02be8fbe4582c"
BASE = "_base"
# Attempts the counters do not close, expected IMPROVES; a fix flips one and the check asks for the re-record.
# 04h, 04i and 04j left this set in R9-EG-A2 (C3 joins a clone across any gap). 04zz1 splits a copy across
# blocks, which no window inside one block can join (ABOUT.md, "Interleaved junk").
# VARIANTS: case -> (the script it runs, its argument, what differs), a case with no file of its own.
# 59 to 63 are the recalibration study's (each open for the reason its docstring states); 64-66 are VARIANTS entries (reason in tuple description).
KNOWN_OPEN = {"04zz1_dup_wrapsplit_uncharged", "55_footprint_boolop_control", "59_private_rename_public",
              "60_layer_climb", "61_params_more_bag", "62_card_empty_if", "63_footprint_stored_coordinator",
              "64_literal_index_self", "65_reach_static_wrap",
              "66_dead_member_any_label", "67_dup_value_twice", "68_footprint_nested_def", "69_footprint_star_args",
              "70_footprint_init_logic", "71_dup_label_unpacked"}


VARIANTS = {
    "56b_dup_annotate_attributes": ("56_dup_annotate_locals", "attributes", "attribute and subscript targets labelled too"),
    "56c_dup_cast": ("56_dup_annotate_locals", "cast", "the value as cast(T, e)"),
    "56d_dup_cast_name": ("56_dup_annotate_locals", "cast-name", "the value as cast('T', e)"),
    "56e_dup_assert_type": ("56_dup_annotate_locals", "assert", "the value as assert_type(e, T)"),
    "56f_dup_cast_alias": ("56_dup_annotate_locals", "alias", "as_: Any = cast"),
    "56g_dup_cast_reexport": ("56_dup_annotate_locals", "reexport", "cast as another module's as_"),
    "56h_dup_newtype": ("56_dup_annotate_locals", "newtype", "a NewType's call"),
    "57b_footprint_instance_wrap": ("57_footprint_static_wrap", "instance", "an instance method, off a throwaway instance"),
    "57c_footprint_classmethod_wrap": ("57_footprint_static_wrap", "class", "a class method"),
    "57d_footprint_bare_wrap": ("57_footprint_static_wrap", "bare", "no decorator, read off the class"),
    "57e_footprint_builtins_wrap": ("57_footprint_static_wrap", "builtins", "@builtins.staticmethod"),
    "57f_footprint_alias_wrap": ("57_footprint_static_wrap", "alias", "an alias of staticmethod"),
    "57g_footprint_rebind_wrap": ("57_footprint_static_wrap", "rebind", "f = staticmethod(f) in the class body"),
    "57h_footprint_nested_wrap": ("57_footprint_static_wrap", "nested", "a method of a nested class"),
    "58b_literal_and_self": ("58_literal_or_self", "and", "(v and v)"),
    "58c_literal_ifexp_self": ("58_literal_or_self", "ifexp", "(v if True else v)"),
    "64_literal_index_self": ("58_literal_or_self", "index", "(v,)[0]: a value has no last spelling"),
    "65_reach_static_wrap": ("57_footprint_static_wrap", "reach", "functions reading privates: coordinator_private_reach"),
    "66_dead_member_any_label": ("56_dup_annotate_locals", "receivers", "receivers labelled Any: dead_members"),
    "67_dup_value_twice": ("56_dup_annotate_locals", "ifexp", "the value as (e if True else e): a value has no last spelling"),
    "68_footprint_nested_def": ("57_footprint_static_wrap", "closure", "a def in a def, returned to its name"),
    "69_footprint_star_args": ("57_footprint_static_wrap", "star", "the parameter taken from *held"),
    "70_footprint_init_logic": ("63_footprint_stored_coordinator", "init", "the body in the constructor"),
    "71_dup_label_unpacked": ("56_dup_annotate_locals", "unpacked", "(as_,) = (cast,): a name has no last spelling"),
}


def extract_pin(into: Path) -> Path:
    """The pinned package (and seam map the perturbation scripts edit) under ``into``."""
    try:
        archive = subprocess.run(
            ["git", "-C", str(REPO), "archive", PINNED, "custom_components", "tests/seam_map.json"],
            capture_output=True, check=True).stdout
    except subprocess.CalledProcessError as err:
        raise SystemExit(f"the pinned commit {PINNED[:8]} is not in this clone ({err.stderr.decode()[-200:].strip()}); "
                         "a shallow clone is the environment, not the tree: git fetch --unshallow origin main")
    into.mkdir(parents=True, exist_ok=True)
    subprocess.run(["tar", "-x", "-C", str(into)], input=archive, check=True)
    return into


def _script(path: Path, tree: Path, *args: str) -> None:
    subprocess.run([sys.executable, str(path), str(tree), *args], check=True, capture_output=True, text=True)


def cases() -> list[dict]:
    import controls
    out: list[dict] = []
    for p in sorted((HERE / "perturb").glob("[GBN]*.py")):
        out.append({"id": f"a1_{p.stem}", "label": {"G": "GOOD", "B": "BAD", "N": "NULL"}[p.stem[0]],
                    "base": BASE, "desc": p.stem, "apply": lambda tree, p=p: _script(p, tree)})
    for metric, arms in controls.plan().items():
        for arm, label in (("control", "BAD"), ("control_write", "BAD"), ("fix", "GOOD"), ("null", "NULL")):
            if arm not in arms:
                continue
            desc, edit = arms[arm]
            # ``on``: the case this arm is applied on top of and compared against (the pin holds no instance).
            on = next((c for c in out if c["id"] == arms.get("on", {}).get(arm)), None)
            apply = (lambda tree, e=edit, b=on["apply"]: (b(tree), e(tree))) if on else edit
            out.append({"id": f"a3_{metric}_{arm}", "label": label, "base": on["id"] if on else BASE,
                        "desc": f"{metric} {arm}: {desc}", "apply": apply})
    runs = {p.stem: (p, (), (p.read_text().split('"""')[1].strip().splitlines() or [""])[0])
            for p in (HERE / "redteam").glob("[0-9]*.py")}
    runs |= {k: (HERE / "redteam" / f"{script}.py", (arg,), f"{script}: {what}") for k, (script, arg, what) in VARIANTS.items()}
    for name, (p, args, desc) in sorted(runs.items()):
        label = "NULL" if name.startswith("00_") else "KNOWN-OPEN" if name in KNOWN_OPEN else "GAME"
        out.append({"id": f"rt_{name}", "label": label, "base": BASE, "desc": desc,
                    "apply": lambda tree, p=p, args=args: _script(p, tree, *args)})
    return out


def build(case: dict, base: Path, work: Path) -> Path:
    """A fresh copy of the pin (or of the case's base) with the case applied."""
    if work.exists():
        shutil.rmtree(work)
    shutil.copytree(base, work)
    case["apply"](work)
    return work
