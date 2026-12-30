import os
os.environ['KOPF']='-34,5,-5';os.environ['BLICK']='.42'
from figur import *
from bpy_extras.object_utils import world_to_camera_view as wc
k=kamera((.10,-1.62,2.72),(0,-.20,.86),33,(0,.020));N=int(sys.argv[1]) if len(sys.argv)>1 else 1000
bpy.context.view_layer.update()
sc.render.resolution_x=sc.render.resolution_y=N
pr=lambda p:(lambda q:(q.x*1200,(1-q.y)*1200))(wc(sc,k,V(p)))
P={'auge':pr(HB((-.036,-.16,1.822))[0]),'auge2':pr(HB((.036,-.16,1.822))[0]),'schulter':pr(HJ((-.17,-.05,1.6))[0]),'brust':pr(HB((0,-.3,1.42))[0]),'kopf':pr(HB((0,-.05,1.94))[0]),'fuss_r':pr(HB((-.2,-.15,.01))[0]),'fuss_l':pr(HB((.2,-.15,.01))[0]),'mitte':pr((0,-.05,0)),
 'netz':[[pr((r*1.02*math.sin(math.radians(a)),-.05-r*1.02*math.cos(math.radians(a)),0)) for a in[-25.7+i*360/7 for i in range(7)]] for r in(.17,.34,.5,.67,.83,1)]}
json.dump(P,open('punkte.json','w'));print({a:[round(x) for x in b] for a,b in P.items() if a!='netz'},[[round(x) for x in p] for p in P['netz'][-1]])
B=render(N,N,'',(.35,.75,-.75),(.75,-.85,-.35));png(comic(B,False,linie=max(1,round(N/800))),'d_oben.png');png(comic(B,linie=max(1,round(N/800))),'d_oben_w.png')
