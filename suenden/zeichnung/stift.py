import math
o=[];A=o.append;INK='#14121a'
def spl(p,zu=False,n=14):
    q=[];N=len(p);g=(lambda i:p[i%N]) if zu else (lambda i:p[max(0,min(N-1,i))])
    for i in range(N if zu else N-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for k in range(n):
            t=k/n;q.append(tuple(.5*(2*b[m]+(c[m]-a[m])*t+(2*a[m]-5*b[m]+4*c[m]-d[m])*t*t+(3*b[m]-a[m]-3*c[m]+d[m])*t**3) for m in(0,1)))
    return q if zu else q+[p[-1]]
P=lambda q:'M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in q)+'Z'
def fl(p,f,rund=True,ex=''):A(f'<path d="{P(spl(p,True) if rund else p)}" fill="{f}" {ex}/>')
def st(p,w=9,a=.15,e=.05,c=INK,rund=True,m=.5):
    """Federstrich: Breite w, Anfang a und Ende e duenn, dickste Stelle bei m"""
    q=spl(p) if rund else [tuple(u[k]+(v[k]-u[k])*i/12 for k in(0,1)) for u,v in zip(p,p[1:]) for i in range(12)]+[p[-1]]
    L=[0]
    for u,v in zip(q,q[1:]):L.append(L[-1]+math.dist(u,v))
    l=[];r=[]
    for i,(x,y) in enumerate(q):
        t=L[i]/max(L[-1],1e-6);b=w/2*((a+(1-a)*math.sin(t/m*math.pi/2)) if t<m else (e+(1-e)*math.cos((t-m)/(1-m)*math.pi/2)))
        u=q[max(0,i-1)];v=q[min(len(q)-1,i+1)];h=math.dist(u,v) or 1;nx,ny=-(v[1]-u[1])/h,(v[0]-u[0])/h;l.append((x+nx*b,y+ny*b));r.append((x-nx*b,y-ny*b))
    A(f'<path d="{P(l+r[::-1])}" fill="{c}"/>')
def locke(l,r,f,w=9,mitte=()):
    """Haarstraehne: linke und rechte Kante, gleiche Spitze am Ende"""
    L=spl(l);R=spl(r);A(f'<path d="{P(L+R[::-1])}" fill="{f}"/>');st(l,w,.25,.35,m=.6);st(r,w,.25,.35,m=.6)
    for q,b in mitte:st(q,b,.05,.05)
def zack(p,f,w=10):
    """Umriss mit echten Ecken: p=[(x,y,'s')...] s = Spitze; dazwischen weich"""
    ec=[i for i,q in enumerate(p) if len(q)>2];g=[];seg=[]
    for a,b in zip(ec,ec[1:]+[ec[0]+len(p)]):s=[p[i%len(p)][:2] for i in range(a,b+1)];seg.append(s);g+=spl(s)
    A(f'<path d="{P(g)}" fill="{f}"/>')
    for s in seg:st(s,w,.45,.45)
def raus(n,W=1600,H=2000,bg='#ffffff'):
    open(n+'.html','w').write(f'<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{bg}"/>{"".join(o)}</svg>')
