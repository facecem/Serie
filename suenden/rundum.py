import os,sys
os.environ['KOPF']='-10,3,-3';os.environ['BLICK']='.12'
from figur import *
a=math.radians(float(sys.argv[1]));K=float(sys.argv[2])
kamera((-6*math.sin(a),-6*math.cos(a),1.35),(0,0,.99),93)
B=render(900,1500,'',(.4*math.cos(a)+.75*math.sin(a),.75*math.cos(a)-.4*math.sin(a),-.65),(.8*math.cos(a)-.8*math.sin(a),-.8*math.cos(a)-.8*math.sin(a),-.3));png(comic(B),f't4_{sys.argv[1]}.png');np.savez(f't4_{sys.argv[1]}.npz',**B)

if len(sys.argv)>3:
    k=sc.camera;hh=R.pose.bones['head'].matrix.to_translation();k.location=hh+V((-.45,-2.2,.12));k.rotation_euler=((hh+V((0,-.03,.03)))-k.location).to_track_quat('-Z','Y').to_euler();k.data.lens=130
    for l in [o for o in bpy.data.objects if o.type=='LIGHT']:bpy.data.objects.remove(l)
    B=render(900,900,'',(.4,.8,-.6),(.7,-.8,-.3));png(comic(B),'gesicht.png')
