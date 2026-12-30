# Langfassung des Tons: nur unveraenderte Stuecke des Originals hintereinander, nie zwei Spuren uebereinander. Pfade zeigen auf den Arbeitsordner.
import subprocess,numpy as np
sr=44100;H=.749;O=.066;T=36*H;N=int(T*sr)
mix=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../v/in.wav','-f','f32le','-ac','2','-ar',str(sr),'-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).astype('f8')
# (Beginn im Video, Beginn im Original), beides in halben Takten. Pausen nutzen nur 4, 14 und 15 (dort singt niemand)
c=(7.11-O)/H
S=[(0,14),(2,14),(4,0),(9,14),(11,14),(13,4),(14,5),(16.5,15.5),(17,14),(18.5,7.5),(c+11,c+5),(22,14),(c+13,c),(25,15),(26,14),(28,12),(32,14),(34,14)]
S=sorted(S);E=[s for s,_ in S[1:]]+[36];out=np.zeros((N,2));V=int(.022*sr);F=int(.010*sr)
for (s,q),e in zip(S,E):   # Ueberblendung 10 ms, fertig bevor der Schlag kommt
    i,j=int(s*H*sr),int(e*H*sr);a=i-V if i else 0;z=min(N,j-V+F) if e<36 else N;p=int((q*H+O)*sr)-(i-a);x=mix[p:p+z-a].copy()
    if len(x)<z-a:x=np.vstack([x,np.zeros((z-a-len(x),2))])
    if i:x[:F]*=(np.sin(np.linspace(0,np.pi/2,F))**2)[:,None]
    if e<36:x[-F:]*=(np.cos(np.linspace(0,np.pi/2,F))**2)[:,None]
    out[a:z]+=x;print(f'{s*H:6.2f}-{e*H:6.2f} s  <- Original {q*H+O:5.2f}-{(q+e-s)*H+O:5.2f}')
for a0,e0 in((.42,3.1),(4.15,5.65),(5.9,7.1),(7.12,8.95),(9.15,10.1)):   # Pruefung: jede Zeile genau einmal und ganz
    tr=[(max(a0,q*H+O),min(e0,(q+e-s)*H+O)) for (s,q),e in zip(S,E)];tr=[(round(x,2),round(y,2)) for x,y in tr if y-x>.03];print('Zeile',a0,e0,'benutzt',tr);assert len(tr)<=2 and abs(sum(y-x for x,y in tr)-(e0-a0))<.05
assert all((q+e-s)*H+O<len(mix)/sr for (s,q),e in zip(S,E)),'Original zu kurz'
t=np.arange(N)/sr;out*=(np.clip(t/1.2,.25,1)*np.clip((T-t)/2.6,0,1))[:,None];print('Spitze',abs(out).max())
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(sr),'-i','-','-c:a','pcm_s24le','lang4.wav'],input=(out*min(1,.89/abs(out).max())).astype('<f4').tobytes(),check=True)
