# reviewer-built mutant maker: one worktree copy per mutant
import subprocess,sys,os
H=os.path.expanduser('~'); P='custom_components/heatpump_optimizer/'
M={
'm1_dutycycle':('thermal_model.py','or "switch" not in self.writes','or not {"switch", "setpoint"} <= self.writes','features_inputs'),
'm2_switchalone_off':('thermal_model.py','switch_alone = cap.writes == {"switch"} and not cap.on_off','switch_alone = False','features_inputs'),
'm3_switchalone_onoff':('thermal_model.py','switch_alone = cap.writes == {"switch"} and not cap.on_off','switch_alone = cap.writes == {"switch"}','features_inputs'),
'm4_zonefields':('thermal_model.py','    const.CONF_UPPER_FLOOR_HEAT_LOSS, const.CONF_LOWER_FLOOR_HEAT_LOSS,\n','','features_model'),
'm5_curve':('thermal_model.py','heat_loss = self.effective_heat_loss_coefficient(p.house_heat_loss_base)','heat_loss = self.effective_heat_loss_coefficient(p.upper_floor_heat_loss) + self.effective_heat_loss_coefficient(p.lower_floor_heat_loss_learned)','features_model'),
'm6_basis':('thermal_model.py','2 if earned and cap.metered_heat_basis','2 if earned and cap.measured_heat','features_model'),
'm7_counter':('thermal_model.py','heat_est = bool(no_counter and thermal_entity and heat_est_raw)','heat_est = bool(thermal_entity and heat_est_raw)','features_model'),
'm8_earn_coord':('coordinator.py','.metered_heat_basis)','.measured_heat)','features'),
'm9_holiday':('thermal_model.py','@HOLIDAY','','features_model'),
'm10_prefill':('config_flow.py','        saved.update(dhw_windows_save_updates(saved, current, explicit=True))\n','','config_flow_steps'),
'm11_hotwater':('config_flow.py','    cleaned.update(dhw_windows_save_updates(_omit_unstored_defaults(cleaned, stored), stored))\n','','config_flow_steps'),
'm12_explicit':('config_flow.py','current, explicit=True)','current)','config_flow_steps'),
'm13_omit':('config_flow.py','dhw_windows_save_updates(_omit_unstored_defaults(cleaned, stored), stored)','dhw_windows_save_updates(cleaned, stored)','config_flow_steps'),
'm14_adv_zone':('topology.py','CONF_LOWER_FLOOR_TEMP_ENTITY: params.two_zone_enabled,','CONF_LOWER_FLOOR_TEMP_ENTITY: True,','entities'),
'm15_adv_dhw':('topology.py','dhw_enabled_from_config(without_dhw)','True','entities'),
'm16_adv_empty':('topology.py','dhw_enabled_from_config(without_dhw)','dhw_enabled_from_config(config)','entities'),
'm17_nodhw':('config_flow.py','    no_dhw_entry = not dhw_enabled_from_config(current)\n','    no_dhw_entry = CONF_DHW_ENABLED not in current and not dhw_enabled_from_config(current)\n','config_flow_steps'),
}
os.makedirs(H+'/mut',exist_ok=True)
for k,(f,a,b,t) in M.items():
    d=f'{H}/mut/{k}'
    if not os.path.exists(d): subprocess.run(['git','-C','/home/user/heatpump_optimizer','worktree','add','-q','--detach',d,'dd42e81c'],check=True)
    p=f'{d}/{P}{f}'; s=open(p).read()
    if a=='@HOLIDAY':
        i=s.index('def _holiday_dhw_windows'); j=s.index('    if not spec:',i); s=s[:j]+s[j:].replace('    if not spec:','    if False:',1)
    else:
        assert s.count(a)==1,(k,s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s); print(k,t)
