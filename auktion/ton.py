import numpy as np,soundfile as sf
v,sr=sf.read('../v/stimme.wav');b,_=sf.read('../v/beat.wav');mix,_=sf.read('../v/in.wav')
v=(mix-b)  # Stimme in Originalpegel
BAR=1.498;L=int(8*BAR*sr);o0=int(.066*sr);T=18*BAR;n=int(T*sr);out=np.zeros((n+sr,2))
lp=b[o0:o0+L+int(.03*sr)].copy();f=int(.03*sr);lp[:f]*=np.linspace(0,1,f)[:,None];lp[-f:]*=np.linspace(1,0,f)[:,None]
for k in range(3):
    a=k*L;e=min(n,a+len(lp))
    if a<n: out[a:e]+=lp[:e-a]
def fade(x,a,c):x=x.copy();i=int(a*sr);j=int(c*sr);x[:i]*=np.linspace(0,1,i)[:,None];x[-j:]*=np.linspace(1,0,j)[:,None];return x
for a,e,bars in((.42,3.1,2),(4.15,5.65,4.5),(5.9,7.1,5.5),(7.12,8.95,6.5),(9.15,10.1,8)):
    s=fade(v[int(a*sr):int(e*sr)],.02,.08);i=int((a-.066+bars*BAR)*sr);out[i:i+len(s)]+=s*1.12
out=out[:n];t=np.arange(n)/sr
out*=np.clip(t/1.2,.25,1)[:,None]*np.clip((T-t)/2.6,0,1)[:,None]
out/=max(1,np.abs(out).max()/.97);sf.write('lang.wav',out,sr);print(T,'beat-RMS Naht',[round(float(np.sqrt((out[int((8*BAR+d)*sr):int((8*BAR+d+.1)*sr)]**2).mean())),3) for d in(-.2,-.1,0,.1)])
