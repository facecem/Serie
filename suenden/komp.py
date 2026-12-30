import math,random
random.seed(4)
PINK,GR,RED,NAVY,BLUE,INK='#ff0d49','#3be07a','#d4182b','#1c2740','#3f6fa8','#15151a'
o=[];A=o.append
def sm(p,closed=True,t=.17):
    n=len(p);d=f'M{p[0][0]},{p[0][1]}'
    for i in range(n if closed else n-1):
        g=(lambda k:p[k%n]) if closed else (lambda k:p[max(0,min(n-1,k))])
        a,b,c,e=g(i-1),g(i),g(i+1),g(i+2)
        d+=f'C{b[0]+(c[0]-a[0])*t:.1f},{b[1]+(c[1]-a[1])*t:.1f} {c[0]-(e[0]-b[0])*t:.1f},{c[1]-(e[1]-b[1])*t:.1f} {c[0]},{c[1]}'
    return d+('Z' if closed else '')
def pg(p,closed=True):return 'M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in p)+('Z' if closed else '')
def P(d,fill='none',st=INK,w=3.2,op=1,ex=''):
    A(f'<path d="{d}" fill="{fill}" stroke="none" opacity="{op}" {ex}/>' if fill!='none' else '')
    if st!='none':
        A(f'<path d="{d}" fill="none" stroke="{st}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {ex}/>')
        A(f'<path d="{d}" fill="none" stroke="{st}" stroke-width="{w*.35:.2f}" opacity=".55" transform="translate(2.2,-1.6)" {ex}/>')
def L(p,st=INK,w=2.4,s=True):P(sm(p,False) if s else pg(p,False),st=st,w=w)
def hatch(x,y,n,dx,dy,lx,ly,st=INK,w=1.5):
    for i in range(n):
        j=random.uniform(.7,1.15);A(f'<path d="M{x+i*dx:.1f},{y+i*dy:.1f}l{lx*j:.1f},{ly*j:.1f}" stroke="{st}" stroke-width="{w}" stroke-linecap="round" opacity=".8"/>')
# --- Netz
import json
PK=json.load(open('punkte.json'));EY=PK['auge'];MI=PK['mitte']
def netz():
    n=PK['netz']
    for q in n:A(f'<path d="{pg(q)}" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>')
    for p in n[-1]:A(f'<path d="{pg([MI,p],False)}" stroke="{INK}" stroke-width="2.6"/>')
DY=MI[1]-735
# --- Schatten
A(f'<g filter="url(#r)"><g transform="translate(0,{DY:.0f})">')
snake=[(612,752),(660,742),(700,790),(742,850),(820,880),(850,925),(838,975)]
# D-Schatten -> Schlange (Koerper mit wachsender Dicke)
def dick(c,w0,w1):
    q=[]
    n=len(c)
    for i in range(n-1):
        for k in range(8):
            t=k/8;g=lambda j:c[max(0,min(n-1,j))]
            a,b,d,e=g(i-1),g(i),g(i+1),g(i+2)
            q.append(tuple(.5*(2*b[m]+(d[m]-a[m])*t+(2*a[m]-5*b[m]+4*d[m]-e[m])*t*t+(3*b[m]-a[m]-3*d[m]+e[m])*t**3) for m in(0,1)))
    q.append(c[-1]);l=[];r=[]
    for i,(x,y) in enumerate(q):
        a=q[max(0,i-1)];b=q[min(len(q)-1,i+1)];h=math.hypot(b[0]-a[0],b[1]-a[1]);nx,ny=-(b[1]-a[1])/h,(b[0]-a[0])/h
        w=w0+(w1-w0)*i/len(q);l.append((x+nx*w,y+ny*w));r.append((x-nx*w,y-ny*w))
    return l+r[::-1],q
body,mid=dick([(615,745),(665,775),(690,830),(760,850),(835,868),(850,930),(800,985),(790,1040)],26,56)
P(pg(body),'url(#gs)','none')
kopf=[(745,1010),(760,965),(830,945),(930,948),(1040,972),(1112,1016),(1120,1040),(1080,1046),(1000,1036),(920,1034),(868,1058),(880,1096),(940,1122),(1030,1132),(1088,1128),(1092,1146),(1040,1166),(930,1172),(820,1150),(752,1090)]
P(sm(kopf),'url(#gk)','none')
P(pg([(1072,1040),(1062,1086),(1046,1040)]),'#a30f20','none');P(pg([(985,1034),(978,1064),(964,1034)]),'#a30f20','none')
P(pg([(1052,1134),(1044,1098),(1030,1134)]),'#a30f20','none')
P(sm([(868,985),(905,975),(935,992),(900,1000)]),'#ffd9a0','none');P(pg([(902,976),(908,976),(905,999),(899,999)]),'#4a0610','none')
for i in range(6,len(mid)-2,3):
    x,y=mid[i];A(f'<path d="M{x-13},{y}L{x},{y-9}L{x+13},{y}L{x},{y+9}Z" fill="none" stroke="#5b0b17" stroke-width="2" opacity=".55"/>')
# Capri-Schatten -> viele Koepfe/Haende
P(sm([(590,745),(610,765),(590,840),(560,900),(545,985),(500,1015),(430,1030),(340,1020),(260,1000),(240,950),(300,900),(390,855),(480,800),(550,750)]),'url(#gc)','none')
def koepfchen(x,y,s,f):
    q=[(-14,14),(-44,18),(-38,-8),(-58,-22),(-36,-34),(-40,-64),(-16,-50),(4,-78),(12,-48),(40,-62),(34,-32),(56,-20),(38,-6),(42,18),(14,14),(0,28)]
    d=pg([(x+a*s,y+b*s) for a,b in q]);A(f'<path d="{d}" fill="{f}" stroke="#5a1590" stroke-width="2.6"/><path d="{pg([(x-20*s,y-8*s),(x+20*s,y-12*s),(x+16*s,y+6*s),(x,y+22*s),(x-16*s,y+8*s)])}" fill="#2a0d2e"/>')
    for e in(-8,8):A(f'<circle cx="{x+e*s}" cy="{y}" r="{4.2*s}" fill="#fff"/>')
for x,y,s,f in((262,985,1.15,'#d63a8a'),(325,1010,1.3,'#cf2f80'),(402,1012,1.2,'#b83078'),(470,1010,1.25,'#a8336f'),(535,972,1.1,'#8a3563'),(300,935,.9,'#b83a80'),(420,945,.85,'#8d3a68')):koepfchen(x,y,s,f)
def hand(x,y,a,s,f):
    g=f'<g transform="translate({x},{y}) rotate({a}) scale({s})" stroke="{f}" stroke-linecap="round" fill="none"><path d="M0,-70Q6,-35 0,0" stroke-width="13"/><path d="M0,-4L0,12" stroke-width="20"/>'
    for i,(dx,l) in enumerate(((-15,24),(-6,34),(4,35),(13,28))):g+=f'<path d="M{dx*.6},10L{dx*1.2},{10+l}" stroke-width="5.5"/>'
    A(g+'<path d="M9,2L23,14" stroke-width="5.5"/></g>')
for h in((222,1030,18,1,'#e0418f'),(290,1048,8,.9,'#d63a8a'),(362,1052,-4,1,'#c93480'),(436,1050,2,.95,'#b83078'),(500,1046,-14,1,'#a8336f'),(205,968,50,.85,'#e8559c')):hand(*h)
A('</g>');netz();A(f'<g transform="translate(0,{DY:.0f})">')
# Bodenriss
r=[(600,768),(612,800),(594,832),(618,868),(598,905),(622,945),(600,985),(614,1022)]
P(pg(r+[(x-(12 if i%2 else 5)*(1-i/9),y+4) for i,(x,y) in reversed(list(enumerate(r)))]),'#111',INK,2)
L([(x+7,y) for x,y in r],GR,2.4,False);L([(x-14,y) for x,y in r],PINK,2.4,False)

HOT,VIO,GRN='#ff0d49','#7a22e8','#0cf06a'
BL='#0d0716'
def C(p,f,w=3,off=(5,4)):
    A(f'<path d="{pg([(x+off[0],y+off[1]) for x,y in p])}" fill="{VIO}" stroke="{VIO}" stroke-width="{w}" stroke-linejoin="miter"/><path d="{pg(p)}" fill="{f}"/>')
cid=0
def sprenkel(p,n,x0,x1,y0,y1,top=True):
    global cid;cid+=1
    A(f'<clipPath id="c{cid}"><path d="{pg(p)}"/></clipPath><g clip-path="url(#c{cid})" fill="#fff">')
    for i in range(n):
        y=y0+(y1-y0)*(random.random()**(1.9 if top else 1));x=random.uniform(x0,x1);A(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.choice((1,1.3,1.7,2.4,3.4)):.1f}" opacity="{random.uniform(.5,.95):.2f}"/>')
    A('</g>')
A('</g>')
CDX,CDY=EY[0]-576,EY[1]-303
A(f'<g transform="translate({CDX:.1f},{CDY:.1f})">')
ch=[(300,372),(262,470),(246,400),(196,520),(190,402),(150,452),(142,372),(92,398),(34,292),(82,222),(70,150),(118,172),(212,44),(196,140),(272,92),(330,18),(326,104),(420,66),(486,14),(474,92),(560,40),(552,96),(650,26),(642,92),(742,52),(716,116),(800,104),(752,170),(792,232),(738,222),(746,310),(700,270),(560,420),(480,430)]
C(ch,HOT,5,(8,6));sprenkel(ch,900,30,800,10,520)
for p in([(20,196),(58,176),(48,212)],[(120,96),(166,40),(150,104)],[(560,16),(610,-2),(590,26)],[(812,60),(866,38),(838,84)],[(818,150),(872,150),(830,178)],[(60,430),(104,420),(74,474)]):C(p,HOT,2)
for p in([(196,140),(232,190),(214,236),(202,190)],[(326,104),(352,170),(338,236),(318,170)],[(474,92),(470,150),(440,196),(452,140)],[(142,372),(182,330),(172,384)]):A(f'<path d="{pg(p)}" fill="{BL}"/>')
A('</g></g><image href="d_oben.png" x="0" y="0" width="1200" height="1200"/>')
A(f'<g filter="url(#r)"><g transform="translate({CDX:.1f},{CDY:.1f})">')
def auge(x,y,r):
    A(f'<path d="M{x-r*1.7},{y+r*.3}L{x-r*.9},{y-r*.7}L{x-r*.7},{y-r*1.6}L{x-r*.1},{y-r}Q{x+r},{y-r} {x+r*1.7},{y-r*.8}L{x+r*1.05},{y+r*.3}L{x+r*.8},{y+r*1.4}L{x+r*.2},{y+r}Q{x-r*.8},{y+r} {x-r*1.7},{y+r*.3}Z" fill="{BL}"/><circle cx="{x}" cy="{y}" r="{r*.82}" fill="none" stroke="{GRN}" stroke-width="{r*.1}"/><circle cx="{x}" cy="{y}" r="{r*.62}" fill="#1767d8"/><circle cx="{x}" cy="{y}" r="{r*.26}" fill="#fff"/>')
A(f'<path d="{pg([(552,290),(597,280),(600,316),(558,324)])}" fill="{GRN}" stroke="{INK}" stroke-width="2.6"/>');auge(576,302,13)
# --- Riss
riss=[(530,340),(500,362),(524,388),(486,414),(516,440),(478,472),(516,500),(490,530),(544,556),(552,512),(536,478),(566,450),(544,420),(560,392),(542,366)]
P(pg(riss),'#08040e',INK,4);P(pg([(x+4,y+2) for x,y in riss]),st=HOT,w=3);P(pg([(x-5,y-2) for x,y in riss]),st=GRN,w=3)
# Splitter wie an ihren Beinen
for p,f in(([(470,520),(492,512),(452,640),(438,600)],GRN),([(440,500),(458,512),(398,590),(404,552)],HOT),([(500,535),(516,540),(506,640),(494,596)],HOT),([(412,480),(424,494),(352,560)],GRN),([(384,540),(396,548),(362,604)],HOT),([(474,650),(484,646),(470,690)],GRN),([(348,470),(360,478),(312,522)],BL)):C(p,f,2,(3,3))
# Capri Koerper
C([(538,452),(480,424),(430,392),(372,398),(346,440),(372,484),(430,520),(500,528),(540,508)],BL)
rp=[(398,412),(446,420),(520,462),(506,498),(440,492),(424,462),(388,452)];A(f'<path d="{pg(rp)}" fill="{HOT}"/>');sprenkel(rp,60,385,525,405,500,False)
A(f'<path d="{pg([(430,430),(452,438),(446,462),(462,474),(440,482)])}" fill="{BL}"/>')
C([(346,440),(372,398),(398,404),(384,452),(372,484)],GRN,2)
# Hals
C([(340,378),(372,362),(404,398),(380,424)],BL,2);A(f'<path d="{pg([(362,384),(374,380),(382,396),(370,402)])}" fill="{GRN}"/>')
# schwarzer Arm zum Lid
C([(412,398),(440,340),(474,288),(530,254),(540,264),(496,304),(470,350),(442,410)],BL)
for q in([(526,254),(560,248),(588,268),(582,275),(556,262),(532,268)],[(526,252),(548,236),(574,250),(568,256),(548,248)],[(530,262),(552,266),(566,282),(558,284),(540,274)]):C(q,BL,1.5,(2.5,2.5))
# roter Arm auf seine Brust
ra=[(404,420),(440,424),(500,464),(586,452),(592,470),(502,492),(452,472)];C(ra,HOT);sprenkel(ra,50,400,595,415,495,False)
A(f'<path d="{pg([(470,444),(484,453),(474,480),(460,474)])}" fill="{BL}"/>')
for i,(dy,l) in enumerate(((-14,44),(-3,58),(8,54),(18,38))):C([(582,456+i*4),(590+l*.5,452+dy),(590+l,458+dy*1.5),(588+l*.5,461+dy),(584,464+i*4)],HOT,1.5,(2.5,2.5))
# Kopf: Dreieck, gruene Maske, schwarze Zacken
C([(262,322),(212,196),(300,262),(318,214),(338,258),(388,256),(468,118),(414,268),(536,190),(418,304),(500,300),(408,342),(342,404),(284,372)],BL,3)
A(f'<path d="{pg([(258,298),(406,262),(420,322),(286,356)])}" fill="{GRN}"/>')
A(f'<path d="{pg([(322,282),(338,278),(342,316),(330,318)])}" fill="{GRN}"/><path d="{pg([(316,250),(338,272),(330,300)])}" fill="{HOT}"/>')
auge(299,317,23);auge(374,299,23)
A(f'<path d="M306,374L322,364L330,380L346,356L354,374L374,346L380,356" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="miter"/>')
for i in range(38):
    t=random.random();A(f'<rect x="{470-t*150+random.uniform(-24,24):.0f}" y="{530+t*110+random.uniform(-30,30):.0f}" width="{random.choice((5,8,12))}" height="{random.choice((3,5,7))}" fill="{random.choice((HOT,GRN,VIO))}"/>')
A('</g></g>')
# Woerter
def T(x,y,t,s=44,f=INK,an='middle'):A(f'<text x="{x}" y="{y}" font-family="Liberation Serif" font-size="{s}" fill="{f}" text-anchor="{an}">{t}</text>')
T(958,1099+DY,'Wrath',54);n=PK['netz'][-1];T(n[0][0]-20,1160+DY,'Envy',62)
# Reihenfolge ab vorn links gegen/mit Uhrzeiger: 0 Envy,1 Wrath,2 Greed,3 Lust,4 Sloth,5 Gluttony,6 Pride
T(n[2][0]+18,n[2][1]+14,'Greed',42,an='start');T(n[3][0]+16,n[3][1],'Lust',38,an='start');T(n[4][0]+185,n[4][1]+6,'Sloth',32,an='start');T(n[5][0]-40,n[5][1]+4,'Gluttony',36,an='end');T(n[6][0]-18,n[6][1]+14,'Pride',42,an='end')
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-35 -45 1270 1270" width="1200" height="1200"><defs>
<filter id="r" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="3" seed="3"/><feDisplacementMap in="SourceGraphic" scale="2.5"/></filter>
<linearGradient id="gs" gradientUnits="userSpaceOnUse" x1="620" y1="745" x2="800" y2="1000"><stop offset="0" stop-color="#555"/><stop offset=".4" stop-color="#7a3a40"/><stop offset="1" stop-color="#c41a2c"/></linearGradient>
<linearGradient id="gk" x1="0" x2="1"><stop offset="0" stop-color="#c41a2c"/><stop offset="1" stop-color="#f0503a"/></linearGradient>
<linearGradient id="gc" gradientUnits="userSpaceOnUse" x1="590" y1="750" x2="320" y2="1010"><stop offset="0" stop-color="#555"/><stop offset=".4" stop-color="#7d3a62"/><stop offset="1" stop-color="#d63a8a"/></linearGradient></defs>
<rect x="-50" y="-60" width="1300" height="1300" fill="#fcfbf9"/>{"".join(o)}</svg>'''
open('sk.html','w').write('<body style="margin:0">'+svg)
