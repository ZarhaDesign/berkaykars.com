import json,re,os,math
d=json.load(open('all.json'));an=json.load(open('animals.json'));ms=json.load(open('models.json'))
s=open('viewer.html',encoding='utf8').read()
i=s.index('window.RENDERS=');R=json.JSONDecoder().raw_decode(s[i+15:])[0]
OUT='/home/claude/berkaykars.com/w/m/yd';os.makedirs(OUT,exist_ok=True)
INK='#EAD2B8'
def chain(segs,q=1):
    """join segments end to end into polylines; coordinates as integers of 1/q mm"""
    from collections import defaultdict
    S=[(round(a*q),round(b*q),round(c*q),round(e*q)) for a,b,c,e in segs]
    S=[t for t in dict.fromkeys(S) if (t[0],t[1])!=(t[2],t[3])]
    ends=defaultdict(list)
    for n,t in enumerate(S): ends[(t[0],t[1])].append(n);ends[(t[2],t[3])].append(n)
    used=[False]*len(S);out=[]
    for n,t in enumerate(S):
        if used[n]: continue
        used[n]=True;pl=[(t[0],t[1]),(t[2],t[3])]
        for rev in (0,1):
            while True:
                tip=pl[-1];nx=None
                for m in ends[tip]:
                    if not used[m]: nx=m;break
                if nx is None: break
                used[nx]=True;u=S[nx];pl.append((u[2],u[3]) if (u[0],u[1])==tip else (u[0],u[1]))
            pl.reverse()
        out.append(pl)
    return out
def path(pls,x0,y1,q=1):
    o=[]
    for pl in pls:
        px,py=pl[0];o.append(f'M{px-x0} {y1-py}')
        for x,y in pl[1:]:
            o.append(f'l{x-px} {py-y}');px,py=x,y
    return ''.join(o).replace(' -','-')
def svg_for(a,q=2,pad=.05):
    x0,y0,x1,y1=[v*q for v in a['box']];x0=math.floor(x0);y0=math.floor(y0);x1=math.ceil(x1);y1=math.ceil(y1)
    W=x1-x0;H=y1-y0;m=round(max(W,H)*pad)
    p=path(chain(a['segs'],q),x0,y1);c=path(chain(a.get('ctx') or [],q),x0,y1)
    body=(f'<path d="{c}" stroke="{INK}" stroke-opacity=".42" stroke-width="1" stroke-dasharray="3 3" fill="none" vector-effect="non-scaling-stroke"/>' if c else '')+f'<path d="{p}" stroke="{INK}" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round" fill="none" vector-effect="non-scaling-stroke"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-m} {-m} {W+2*m} {H+2*m}">{body}</svg>',W+2*m,H+2*m
data=[];tot=0
for m in ms:
    k,fam,name,info,sub=m
    if k not in d: continue
    a=d[k]['a'];q=1 if len(a['segs'])>4000 else 2
    sv,W,H=svg_for(a,q);open(f'{OUT}/{k}.svg','w').write(sv);tot+=len(sv)
    data.append({'k':k,'fam':fam,'name':name,'info':info,'ar':round(W/H,3)})
json.dump(data,open('data.json','w'),ensure_ascii=False)
print(len(data),'svgs',tot//1024,'KB; largest',sorted(((os.path.getsize(f'{OUT}/{x}'),x) for x in os.listdir(OUT)),reverse=True)[:4])
# ---- the whole range at one scale (same axonometric, so sizes compare directly) ----
K=0.11;GAP=46;x=0;parts=[];pos=[];FO=[]
for m in data:
    if m['fam'] not in FO: FO.append(m['fam'])
order=sorted(data,key=lambda m:FO.index(m['fam']))
# scale figures first: the viewer's own cat and dog
fig=[('cat',an[1]['a']),('dog',an[2]['a'])]
BASE=0;maxH=0;items=[]
for label,a in fig: items.append((label,None,a))
for m in order: items.append((m['k'],m['fam'],d[m['k']]['a']))
lastf=None
for label,fam,a in items:
    x0,y0,x1,y1=a['box'];W=(x1-x0);H=(y1-y0)
    if fam and fam!=lastf:
        if lastf is not None or True: x+=70
        lastf=fam;famx=x
        pos.append({'f':fam,'x':round(x)})
    pl=chain(a['segs'],1);cl=chain(a.get('ctx') or [],1)
    parts.append((x,x0,y0,y1,pl,cl,fam is None))
    pos.append({'k':label,'x':round(x),'w':round(W*K),'h':round(H*K)});maxH=max(maxH,H*K)
    x+=W*K+GAP
TOT=math.ceil(x);HH=math.ceil(maxH)+16
o=[]
for (px,x0,y0,y1,pl,cl,isfig) in parts:
    P=lambda L:path(L,round(x0),round(y0)+0,1)
    # place with the bottom of each drawing on the common ground line
    g=f'<g transform="translate({px:.1f} {HH-4}) scale({K} {K})">'
    def pp(L):
        out=[]
        for q in L:
            ax,ay=q[0];out.append(f'M{ax-round(x0)} {-(ay-round(y0))}')
            for bx,by in q[1:]:
                out.append(f'l{bx-ax} {-(by-ay)}');ax,ay=bx,by
        return ''.join(out).replace(' -','-')
    if cl: g+=f'<path d="{pp(cl)}" stroke="{INK}" stroke-opacity=".35" stroke-width=".8" stroke-dasharray="2 3" fill="none" vector-effect="non-scaling-stroke"/>'
    g+=f'<path d="{pp(pl)}" stroke="{"#F1ECE3" if isfig else INK}" stroke-opacity="{".7" if isfig else "1"}" stroke-width="1" stroke-linecap="round" fill="none" vector-effect="non-scaling-stroke"/></g>'
    o.append(g)
open(f'{OUT}/lineup.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TOT} {HH}" width="{TOT}" height="{HH}">'+''.join(o)+'</svg>')
json.dump({'w':TOT,'h':HH,'k':K,'p':pos},open('lineup.json','w'))
print('lineup',TOT,HH,os.path.getsize(f'{OUT}/lineup.svg')//1024,'KB')
os.system(f'cd {OUT} && cat *.svg | gzip -c | wc -c')
