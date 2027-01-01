import logging,sys
logging.basicConfig(level=logging.DEBUG,stream=sys.stdout,format="%(levelname)s %(message)s")
from custom_components.heatpump_optimizer import grid_fee as g
r=g.apply_catalog("ellevio_villa_effekt_2026"); print(sorted(r.items()))
