"""The designed line against the message path as it stands now."""
import json,pathlib,all_well as aw
from custom_components.heatpump_optimizer import messages, notifier
iss=json.loads(pathlib.Path('custom_components/heatpump_optimizer/strings.json').read_text())['issues']
look=[k for k in iss if aw.says(k)=='look']
print('texts',len(iss),'look',len(look)); print('cold_unread ->',aw.says('cold_unread'), aw.line(aw.Facts(notices={'cold_unread':False})).state)
print('log rows that change the line',[k for k in iss if messages.row_of(k).urgency=='log' and aw.says(k)])
