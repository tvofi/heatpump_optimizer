"""text_store.py <tree>: the wood line of the text summary in six languages; the buffer rate of a store with no volume anchor"""
import sys,re,types; T=sys.argv[1]; sys.path[:0]=[T,T+'/tests',T+'/tests/hastub']
s=open(T+'/custom_components/heatpump_optimizer/topology.py').read()
k=re.findall(r'"(\(modelled as wood heat[^"]*)"',s); print('wood keys',sorted(set(k)),len(k))
print('values',re.findall(r'"\(modelled as wood heat[^"]*":\s*\n?\s*"([^"]*)"',s))
from custom_components.heatpump_optimizer import thermal_learning as tl
if hasattr(tl,'_buffer_load_key'):
    P=types.SimpleNamespace(buffer_tank_volume=500.0,buffer_cooling_rate=None)
    for name,st in (('no anchor, 300 samples',{'buffer_cooling_samples':300}),('no anchor, 0 samples',{'buffer_cooling_samples':0}),('same volume',{tl.BUFFER_VOLUME_ANCHOR_KEY:500.0,'buffer_cooling_samples':300}),('other volume',{tl.BUFFER_VOLUME_ANCHOR_KEY:100.0,'buffer_cooling_samples':300}),('volume 0 anchor',{tl.BUFFER_VOLUME_ANCHOR_KEY:0.0,'buffer_cooling_samples':300})):
        r=[]; print('buffer store:',name,'->',tl._buffer_load_key(types.SimpleNamespace(reset_buffer=r.append),st,P) or 'learned rate dropped')
