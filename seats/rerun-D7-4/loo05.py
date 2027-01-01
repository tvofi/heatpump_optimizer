"""Leave-one-out for D7-s4-05: archscore's card rule classes, flattened tree as vector.py does. Run from the tree root."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, "tools/audit")
from archscore.metrics import card
from archscore import counters as K
flat = Path(tempfile.mkdtemp())
K.flatten(Path("."), flat)
r = card.measure(flat)
sizes = sorted((len(g) for g in card.rule_copies(card.card_tokens(flat, strings=True))), reverse=True)
print("classes", sizes)
print(f"RESULT leave_one_out={sum(sizes) - sizes[0]} copies (total {r['card_rule_copies']}, largest class {sizes[0]})")
