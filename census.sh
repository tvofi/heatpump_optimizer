P=custom_components/heatpump_optimizer
python3 "$(dirname "$0")/census.py" 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 638ef80fdb1f990188cb8d0341f410251e81b5bf $P/sysid.py $P/issued_forecasts.py $P/fabric_learning.py $P/quiet_windows.py $P/ledger.py $P/dhw_charges.py $P/dhw_draws.py $P/draw_range.py $P/accuracy.py $P/pv.py
