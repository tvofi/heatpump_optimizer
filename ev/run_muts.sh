cd /root/wt
python3 /root/tools/mut.py revert_house custom_components/heatpump_optimizer/coordinator.py '    planned_c = _open_loop_plan_value(result, "upper_temp_trajectory" if two_zone else "room_temp_trajectory", now)
    return rooms.house_c(readings, two_zone, held_c if planned_c is None else planned_c)' '    return held_c' tests/features_inputs.py
python3 /root/tools/mut.py plan_ignored custom_components/heatpump_optimizer/coordinator.py 'held_c if planned_c is None else planned_c)' 'held_c)' tests/features_inputs.py
python3 /root/tools/mut.py two_zone_ignored_measured custom_components/heatpump_optimizer/rooms.py 'summary = None if two_zone else summarize(readings)' 'summary = summarize(readings)' tests/features_inputs.py tests/features_actuation.py
python3 /root/tools/mut.py record_order_old custom_components/heatpump_optimizer/coordinator.py '        rooms.record(self, read_rooms(reader, ctx._config.room_temperature_entities))
        # For two-zone' '        # For two-zone' tests/features_inputs.py
python3 /root/tools/mut.py stale_ok custom_components/heatpump_optimizer/coordinator.py '    if indoor.ok and indoor.value is not None:
        return indoor.value' '    if indoor.value is not None:
        return indoor.value' tests/features_inputs.py
python3 /root/tools/mut.py room_c_unconditional custom_components/heatpump_optimizer/pump_arbiter.py 'getattr(self.state, "room_temperature", None) if self.house_measured else None' 'getattr(self.state, "room_temperature", None)' tests/features_actuation.py tests/block_duty.py
python3 /root/tools/mut.py house_measured_true custom_components/heatpump_optimizer/coordinator.py '            house_measured=self._reading_ok(CONF_INDOOR_TEMP_ENTITY)
            or rooms' '            house_measured=True or rooms' tests/features_actuation.py
python3 /root/tools/mut.py measured_indoor_only custom_components/heatpump_optimizer/coordinator.py '            house_measured=self._reading_ok(CONF_INDOOR_TEMP_ENTITY)
            or rooms.measured_c(rooms.readings_of(self), ctx._thermal_params.two_zone_enabled) is not None,' '            house_measured=self._reading_ok(CONF_INDOOR_TEMP_ENTITY),' tests/features_actuation.py
python3 /root/tools/mut.py boost_revert custom_components/heatpump_optimizer/boost.py '    room = snap.room_c()' '    room = getattr(snap.state, "room_temperature", None)' tests/features_actuation.py tests/boost_duration.py
python3 /root/tools/mut.py below_plan_unknown_false custom_components/heatpump_optimizer/pump_arbiter.py '    return room is None or planned is None or float(room) < float(planned)' '    return room is not None and planned is not None and float(room) < float(planned)' tests/features_actuation.py tests/block_duty.py
python3 /root/tools/mut.py leased_inverted custom_components/heatpump_optimizer/pump_arbiter.py '    return None if _below_plan(inp, inp.plan, now) else duty' '    return duty' tests/features_actuation.py tests/block_duty.py
python3 /root/tools/mut.py disinfect_inv custom_components/heatpump_optimizer/coordinator.py 'disinfecting=self._legionella.disinfect.memo is True,' 'disinfecting=self._legionella.disinfect.memo is not True,' tests/features_actuation.py
