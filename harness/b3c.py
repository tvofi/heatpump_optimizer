import asyncio,rig
from m1 import st,only
K="switch.hp"
for n,a,b,m,v in (("ON raised and arrived 180-190, person off 183",180,191,183,"off"),("OFF raised and arrived 30-40, person on 33",30,41,33,"on"),("ON landed 180, person off 183 (control)",0,0,183,"off")):
    r=asyncio.run(rig.run(duty="control",hours=4,behave=only(K,lambda x,s:"raise+arrive" if a<=x<b else None),actions={m:[st(K,v,"u")]}))
    print(n,r["switch"],[(l[0],l[1][7:]+l[3][2:]) for l in r["log"] if l[2]==K and a<=l[0]<=m+30])
