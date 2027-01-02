"""Production mutants of the blueprints group, by name: each breaks one thing the change says. pmut.py <tree> <name>, then run the tests."""
import pathlib, sys
T=pathlib.Path(sys.argv[1])/"custom_components/heatpump_optimizer"
PM,CO,SE,MP=T/"price_model.py",T/"coordinator.py",T/"sensor.py",T/"manual_plan.py"
M={
 "cheapest_is_not_zero":(PM,"cheapest = current <= float(day.min()) + 1e-9","cheapest = False"),
 "equal_prices_do_not_count":(PM," + np.mean(same) / 2.0",""),
 "held_over_a_new_list":(PM,"held[0] is not entries or ",""),
 "held_over_midnight":(PM,"held[1:3] != (today, fee_now)","held[2] != fee_now"),
 "held_over_a_new_fee":(PM,"held[1:3] != (today, fee_now)","held[1] != today"),
 "never_held":(PM,"if held is None or held[0]","if True or held[0]"),
 "one_fee_all_day":(PM,"spot + (fee_at(at) or 0.0) for","spot + fee_now for"),
 "a_24_hour_day_always":(PM,"if at.date() == today\n","if at - midnight < timedelta(hours=24)\n"),
 "whole_list_not_the_day":(PM,"if at.date() == today\n","if True\n"),
 "no_price_reads_zero":(PM,'if current is None:\n            return {"current_price": None, "price_day_rank": None}','if current is None:\n            return {"current_price": None, "price_day_rank": 0.0}'),
 "empty_day_reads_zero":(PM,'return {"current_price": current, "price_day_rank": None}','return {"current_price": current, "price_day_rank": 0.0}'),
 "rank_without_the_fee":(CO,"dt_util.now(), self._current_grid_fee, dt_util.as_local)","dt_util.now(), lambda at: 0.0, dt_util.as_local)"),
 "rank_of_the_spot_price":(CO,"price_now(_with_current_fee(self, spot), self._prices","price_now(spot, self._prices"),
 "stamps_not_made_local":(CO,"self._current_grid_fee, dt_util.as_local)","self._current_grid_fee)"),
 "rank_read_from_a_new_model":(CO,"self._price_model.today.price_now(","type(self._price_model.today)().price_now("), # model_held_by_all
 "sensor_without_the_rank":(SE,'return {"day_rank": self._data().get("price_day_rank")}','return {"day_rank": None}'),
 "plan_without_its_time":(MP,'"created_at": None if self.created_at is None else self.created_at.isoformat(),','"created_at": None,'),
}
if __name__=="__main__":
    if sys.argv[2]=="list": print(*M)
    else:
        p,a,b=M[sys.argv[2]]; t=p.read_text(); assert t.count(a)==1,(p.name,a,t.count(a)); p.write_text(t.replace(a,b))
