# Langfassung des Tons: Originalmix waehrend der Stimme, sonst Beat an derselben Stelle. Pfade zeigen auf den Arbeitsordner.
import subprocess,numpy as np
sr=44100
def lies(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(sr),'-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).astype('f8')
mix,b=lies('../v/in.wav'),lies('../v/beat.wav');n=min(len(mix),len(b));mix,b=mix[:n],b[:n]
BAR=1.498;O=.066;T=18*BAR;N=int(T*sr);t0=np.arange(n)/sr
# 1 = Originalmix, 0 = Beat; weiche Uebergaenge, beide Spuren liegen genau uebereinander
Z=((.42,3.1,2),(4.15,5.65,4.5),(5.9,7.1,5.5),(7.12,8.95,6.5),(9.15,10.1,8))  # Zeile von, bis, Versatz in Takten
def spur(v):   # nur die Zeile, die zu diesem Versatz gehoert, sonst reiner Beat
    g=np.zeros(n)
    for a,e,z in Z:
        if z==v:g=np.maximum(g,np.clip(np.minimum((t0-a+.05)/.04,(e+.10-t0)/.12),0,1))
    g=(np.sin(g*np.pi/2)**2)[:,None];return mix*g+b*(1-g)
# (Beginn in Takten, Versatz in Takten): Spruenge nur auf Taktgrenzen; Anfang und Schluss nutzen nur Stellen ganz ohne Stimme
S=[(0,-7.5),(.5,-6),(2,2),(7,4.5),(9,5.5),(11,6.5),(14,8),(16,9.5),(17.5,10.5),(18,None)];F=int(.012*sr);out=np.zeros((N+F,2))
for (s,v),(e,_) in zip(S,S[1:]):
    i,j=int(s*BAR*sr),int(e*BAR*sr);k=i-int((v*BAR-O)*sr);A=F if i else 0;x=np.zeros((j-i+A+F,2));q=spur(v);p=k-A;L=min(len(x),n-p);x[:L]=q[p:p+L]
    w=np.ones(len(x))
    if A:w[:2*F]=np.sin(np.linspace(0,np.pi/2,2*F))**2
    w[-2*F:]*=np.cos(np.linspace(0,np.pi/2,2*F))**2
    z=min(len(x),len(out)-(i-A));out[i-A:i-A+z]+=(x*w[:,None])[:z]
out=out[:N];t=np.arange(N)/sr;out*=(np.clip(t/1.2,.25,1)*np.clip((T-t)/2.6,0,1))[:,None]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(sr),'-i','-','-af','volume=0.5dB,aresample=176400,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=44100','-c:a','pcm_s24le','lang_neu.wav'],input=out.astype('<f4').tobytes(),check=True)
