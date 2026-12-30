import os,sys
os.environ['KOPF']='-10,3,-3';os.environ['BLICK']='.12'
from figur import *
a=math.radians(float(sys.argv[1]));K=float(sys.argv[2])
kamera((-6*math.sin(a),-6*math.cos(a),1.35),(0,0,.99),93)
png(comic(render(700,1200,'',(.4*math.cos(a)+.75*math.sin(a),.75*math.cos(a)-.4*math.sin(a),-.65),(.8*math.cos(a)-.8*math.sin(a),-.8*math.cos(a)-.8*math.sin(a),-.3))),f't4_{sys.argv[1]}.png')
