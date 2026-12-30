# python schnitt.py BILDER ZIEL [STEP] -> Varianten aus den gerenderten Bildern
import os,sys,subprocess as sp,shutil,glob
SRC,DST=sys.argv[1],sys.argv[2];ST=int(sys.argv[3]) if len(sys.argv)>3 else 1
FPS=24;B=1.498;N=647;C=[2,5,7,9,11,13.5,15,18];cut=[round(c*B*FPS) for c in C]
shot=lambda f:next(i for i,c in enumerate(cut) if f<c)+1
al={int(os.path.basename(p)[:4]):os.path.abspath(p) for p in glob.glob(SRC+'/s*/[0-9]*.png') if '_' not in os.path.basename(p)}
near=lambda f:al[f] if f in al else al[min(al,key=lambda k:(shot(k)!=shot(f),abs(k-f)))]
def seq(name,frames):
    d=f'{DST}/_{name}';shutil.rmtree(d,True);os.makedirs(d)
    for i,f in enumerate(frames):os.symlink(near(f),f'{d}/{i:04d}.png')
    return d
lang=list(range(N))
kurz=[]
for a,e,sh in((0,4.15,2.996),(4.15,5.65,6.741),(5.65,7.1,8.239),(7.1,9.0,9.737),(9.0,9.95,11.984),(9.95,12.08,22.47+.02-9.95)):
    for i in range(round(a*FPS),round(e*FPS)):
        f=round((i/FPS+sh)*FPS)
        kurz.append(f)
kurz=[max(f,cut[0]) if i<99 else f for i,f in enumerate(kurz)]
UP="scale=1920:1080:flags=lanczos,format=gbrp"
RGB="curves=r='0/0 0.10/0.075 0.5/0.52 0.85/0.93 1/1':g='0/0 0.12/0.07 0.5/0.47 1/0.97':b='0/0 0.12/0.085 0.5/0.47 1/0.95'"
def heller(frames):
    # dunkle Szenen fuer Handy-Displays anheben
    K={4:'0/0 0.08/0.115 0.25/0.34 0.6/0.68 1/1',5:'0/0 0.08/0.105 0.25/0.31 0.6/0.66 1/1',8:'0/0 0.06/0.10 0.25/0.35 0.6/0.69 1/1'};o=''
    for k,c in K.items():
        ix=[i for i,f in enumerate(frames) if shot(f)==k]
        if ix:o+=f",curves=all='{c}':enable='between(n,{ix[0]},{ix[-1]})'"
    return o
def look(col,mono,end,fin,hell=''):
    # mono: Bereiche (Bilder), die schwarzweiss sind
    m=''
    if mono:
        en='+'.join(f'between(n,{a},{b-1})' for a,b in mono);m=f",colorchannelmixer=rr=.72:rg=.6:rb=.1:gr=.70:gg=.6:gb=.1:br=.69:bg=.6:bb=.13:enable='{en}'"
    return f"{UP},{RGB}{hell}{m},unsharp=5:5:0.45,format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/1',scale=480:270,gblur=sigma=9,scale=1920:1080,format=gbrp[g];[a][g]blend=all_mode=screen:all_opacity=.55,rgbashift=rh=1:bh=-1,vignette=PI/5.2,format=yuv444p,noise=c0s=6:c0f=t+u,fade=t=in:st=0:d={fin},fade=t=out:st={end-0.5}:d=0.5"
def bau(name,frames,ton,mono=None,hoch=False,fin=.5,nativ=False):
    d=seq(name,frames);T=len(frames)/FPS;v=look(RGB,mono,T,fin,heller(frames))
    if nativ:v=v.replace('scale=1920:1080','scale=1080:1920').replace('scale=480:270','scale=270:480')  # Bilder sind schon hochkant gerendert
    if hoch:
        # 4:5-Ausschnitt, oben/unten weich und dunkel verlaengert; Mitte je Szene
        cx={1:.52,2:.5,3:.5,4:.5,5:.5,6:.53,7:.56,8:.5};ex='';starts=[i for i in range(len(frames)) if i==0 or shot(frames[i])!=shot(frames[i-1])]+[len(frames)]
        for a,b in zip(starts,starts[1:]):ex+=f"+between(n,{a},{b-1})*{cx[shot(frames[a])]}"
        v+=f",format=yuv420p,crop=864:1080:x='1920*({ex[1:]})-432':y=0,split[p][q];[q]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=22,eq=brightness=-.10:saturation=1.1,scale=1080:1920[bg];[p]scale=1080:1350:flags=lanczos,format=yuva420p[pp];[2:v]format=gray[mk];[pp][mk]alphamerge[fg];[bg][fg]overlay=0:285"
    v+=",format=yuv420p"
    o=f'{DST}/{name}.mp4';sp.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',d+'/%04d.png','-i',ton,*(['-framerate',str(FPS),'-loop','1','-i','maske.png'] if hoch else []),'-filter_complex','[0:v]'+v+'[v]','-map','[v]','-map','1:a','-t',f'{T:.3f}','-c:v','libx264','-crf','19','-preset','medium','-c:a','aac','-b:a','256k','-movflags','+faststart',o],check=True);shutil.rmtree(d);print(o,round(T,2),round(os.path.getsize(o)/1e6,1),'MB',flush=True)
os.makedirs(DST,exist_ok=True)
sp.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',"color=black:s=1080x1350,format=gray,geq=lum='255*st(0,clip(min(Y,1349-Y)/170,0,1))*ld(0)*(3-2*ld(0))'",'-frames:v','1','maske.png'],check=True)
W=sys.argv[4].split(',') if len(sys.argv)>4 else ['1','2','3','4']
if '1' in W:bau('Auktion_1_Langfassung',lang,'lang.wav')
if '2' in W:bau('Auktion_2_Kurz_12s',kurz,'kurz.wav',fin=.12)
if '3' in W:bau('Auktion_3_Schwarzweiss_bis_zum_Herz',lang,'lang.wav',mono=[(0,cut[2]),(cut[5],cut[6])])
if '4' in W:bau('Auktion_4_TikTok_9x16',lang,'lang.wav',hoch=True)
if '5' in W:bau('Auktion_5_Langfassung_9x16',lang,'lang.wav',nativ=True)  # BILDER = Ordner von hoch.sh
if '6' in W:bau('Auktion_6_Kurz_12s_9x16',kurz,'kurz.wav',fin=.12,nativ=True)  # BILDER = Ordner von hoch.sh; Ton ungeschnitten
