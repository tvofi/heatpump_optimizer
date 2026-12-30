from heatpump_optimizer import optimizer as O
o = O._shipped_and_received
O._shipped_and_received = lambda opt, space, dhw, avail, descent=None: o(opt, space, dhw, None, descent)
