cd /tmp/claude-0/s/485437823616/scratchpad/auktion
# Stuecke zu 36 Bildern, fertige Bilder werden uebersprungen
python3 - <<'P' | xargs -P 4 -L1 bash -c '../bv/bin/python final.py $0 960 540 10 F/$0 $1 1 2>&1 | grep -E "^s[0-9] |Error|line " >> final.log'
B=1.498
S={'s1':(0,2),'s2':(2,5),'s3':(5,7),'s4':(7,9),'s5':(9,11),'s6':(11,13.5),'s7':(13.5,15),'s8':(15,18)}
for s in ('s4','s2','s6','s7','s5','s8','s3','s1'):
    n=round(S[s][1]*B*24)-round(S[s][0]*B*24)
    for a in range(0,n,36):print(s,f'{a}:{min(n,a+36)}:1')
P
echo FERTIG $(find F -name '[0-9][0-9][0-9][0-9].png' | wc -l)
