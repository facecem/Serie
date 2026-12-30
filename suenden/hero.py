import os,sys
os.environ['KOPF']='-10,3,-3';os.environ['BLICK']='.12'
from figur import *
W_,H_=int(sys.argv[1]),int(sys.argv[2]);a=math.radians(13)
bo=roh('boden',[(-60,-8,-.013),(60,-8,-.013),(60,90,-.013),(-60,90,-.013)],[(0,1,2,3)],farbe('boden','#7a80a6'));bo['oid']=.99
kamera((-6*math.sin(a),-6*math.cos(a),1.0),(0,0,1.0),94)
B=render(W_,H_,'',(.62,.62,-.62),(.55,-.95,-.3))
y=np.linspace(0,1,H_)[:,None,None];sky=np.array([.22,.50,.86])*(1-y*1.6).clip(0,1)+np.array([.80,.92,1.0])*(y*1.6).clip(0,1)
png(comic(B,np.broadcast_to(sky,(H_,W_,3)),linie=2),'hero.png')
