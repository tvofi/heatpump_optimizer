from custom_components.heatpump_optimizer import grid_fee as g
r=g.parse_rules('Nov-Mar Mon-Fri 06:00-22:00 = 0.25'); print('en example', r)
r2=g.parse_rules('Nov-Mar Mon-Fri 06:00-22:00 = 0,25'); print('comma', r2)
print('two lines', len(g.parse_rules('= 0.1\nNov-Mar 06:00-22:00 = 0,25')))
