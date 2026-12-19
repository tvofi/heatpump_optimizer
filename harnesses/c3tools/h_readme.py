"""Price sources the code accepts vs those the how-it-works figure names (make_readme_figures.py 'Prices' box)."""
import re
from heatpump_optimizer import const as C
src=open("docs/img/readme/make_readme_figures.py").read()
box=re.search(r"\('Prices', \['([^']*)'\]\)",src).group(1).lower()
named={s for s in C.PRICE_SOURCES if {"tibber":"tibber","entity":"entity"}[s] in box or (s=="entity" and "nord pool" in box)}
miss=sorted(set(C.PRICE_SOURCES)-named); print("box:",box,"sources:",C.PRICE_SOURCES,"unnamed:",miss); print("MISMATCH=%d"%len(miss))
