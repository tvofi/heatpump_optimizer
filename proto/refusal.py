"""The named refusals of section 4, as judged: exec'd after cycles.py's head (problem, np). The coil test reads the parameters the form fills."""
def why_not(kind,name,w):
    """The named reasons a shortened plan stays out of force: '' or the reason."""
    p,cfg,st,px,ot,wi,ra,so=problem(kind,w); loss=p.heat_loss_coefficient if not p.two_zone_enabled else p.upper_floor_heat_loss+p.lower_floor_heat_loss
    need=float(np.maximum(loss*(21-ot)-0.3,0).sum())/4; cap=float(p.max_electrical_power)
    if p.combi_tank_active or getattr(p,"dhw_wood_coil_enabled",False) or getattr(p,"dhw_wood_coil_active",False): return "store makes hot water"
    if (np.max(px)-np.min(px))<0.5*max(np.mean(px),0.01): return "flat prices"
    if np.min(px)<0: return "negative prices"
    if need<8.0: return "no heating needed"
    if need>cap*24*2.0: return "pump too small"
    return ""
