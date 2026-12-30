"""Daylight: the drawing kit. Solid objects in daylight: light from the upper left, soft grey-blue shadows, metal, glass, paper, cloth.
A picture (pictures.py) is drawn on a board of 1080 x 768 with these pieces; daylight.py puts it in the frame and on the words.
Z = one picture: f("a") a material, fx("sh", ...) a shadow or a glow, land / ap / leave / shake / squash / seen / tf = its moves, num = a number that counts, ltag = the sky-blue key tag.
How things move: calm() below softens every picture, also your own drawings. A thing fades in where it stands or from a short way off, only the one that carries the story travels,
it lands softly, nothing shakes (a ringing phone nods once), nothing springs back, and small loops run slowly and end with the story (LOOPS), so that about a quarter to a third of a scene is rest.
Materials: k navy, kd deep navy, c slate, a sky blue (the hero object only; what is written on it is ON, never white), y yellow (light only: a lamp, a lit window, the sun, the moon; with the glow gy), w white, wd shaded white, s metal, sb brushed metal, r red (bad news only); h after it = lit from the side (kh, ah, wh); bw bk ba = balls."""
import math, random, re
K,WH,SO,SL,AC,AL,GR,CS='#121437','#FFFFFF','#4E5F7C','#C2E7FF','#38C9F6','#CF2F1B','#E8EFF4','#4F5F80'      # navy, white, soft text, light blue, blue (the answer), red (a problem), ground, small text
# writing and signs on the sky blue (ink: white is too weak there) | light: windows, lamps, moon, sun, its deeper side, the sun on the wall, the haze round the sun | the blue shine of a screen
ON,LIT,LIT2,SUN,HALO,GLOW='#121437','#FFE094','#FFD35C','#FFF7DE','#FFFBEF','#4FA8F0'
TITLE="'Bricolage Grotesque', 'Arial Narrow', system-ui, sans-serif"
UI="'Plus Jakarta Sans', Inter, system-ui, sans-serif"
HAND="Caveat, 'Segoe Print', cursive"
EASE='cubic-bezier(.2,.8,.2,1)'
LOOPS,SLOW,NEAR,AWAY=.78,1.6,120,220      # small loops end at 78 % of the scene and run 1.6 times slower than drawn; what flew in from outside comes 120 px, what leaves goes 220 px and fades
FAR,SMALL,TURN,SQ=44,.94,5,.4      # how far off, how small and how turned a part starts in its place; how much of a drawn squash is kept
def movement(full): # the four numbers above for the whole video: full movement (kit/MOTION.md) or the calm one
    global SLOW,NEAR,AWAY,FAR,SMALL,TURN,SQ
    SLOW,NEAR,AWAY,FAR,SMALL,TURN,SQ=(1.25,430,560,150,.55,16,.9) if full else (1.6,120,220,44,.94,5,.4); EZ.update(O='cubic-bezier(.16,.84,.3,1)' if full else OUT_, i='cubic-bezier(.6,.04,.8,.3)' if full else 'ease-in-out')
_TR=re.compile(r'translate(X|Y)?\((-?[\d.]+)px(?:, *(-?[\d.]+)px)?\)')
def _xy(t): # the shift in a transform
    m=_TR.search(t); return (0.0,0.0) if not m else (0.0,float(m[2])) if m[1]=='Y' else (float(m[2]),float(m[3] or 0))
def _rot(t): m=re.search(r'rotate\((-?[\d.]+)deg\)',t); return float(m[1]) if m else 0.0
def _to(t,x,y): # the same transform with another shift
    n=f'translate({x:.1f}px,{y:.1f}px)'; return _TR.sub(n,t,1) if _TR.search(t) else n if t in('none','') else f'{n} {t}'
def _wave(css): m=re.search(r'transform:([^;]+)',css); return (0,0) if not m else (_xy(m[1])[0],_rot(m[1]))
def unshake(fr): # a run of quick turns to and fro becomes one soft nod
    o=[]; i=0
    while i<len(fr):
        j=i+1
        while j<len(fr) and fr[j][0]-fr[j-1][0]<=2.3: j+=1
        w=[_wave(c) for _,c in fr[i:j]]; v=[b or a for a,b in w]; big=max((abs(q) for q in v),default=0); turns=sum(1 for a,b in zip([q for q in v if q],[q for q in v if q][1:]) if a*b<0)
        if turns>=3 and all('opacity' not in c for _,c in fr[i:j]) and _wave(fr[i][1])==(0,0):
            t,e=fr[i][0],max(fr[j-1][0],fr[i][0]+7); k=max(range(len(v)),key=lambda q:abs(v[q])); x,r=w[k]; IO=';animation-timing-function:ease-in-out'
            e=min(e,fr[j][0]-.1) if j<len(fr) else min(e,100); o+=[(t,'transform:none'+IO),(t+(e-t)*.4,f'transform:translateX({x*.4:.1f}px) rotate({r*.5:.2f}deg)'+IO),(e,'transform:none')]
        else: o+=fr[i:j]
        i=j
    return o
def calm(ks): # [(time, transform, ease, opacity)]: a quick flight in from outside becomes a short way with a fade, a quick flight out too
    if any(k[3] is not None for k in ks) or len(ks)<2: return ks
    ks=[list(k) for k in ks]; far=lambda a,b: math.hypot(_xy(ks[a][1])[0]-_xy(ks[b][1])[0],_xy(ks[a][1])[1]-_xy(ks[b][1])[1]); n=len(ks); a=0
    while a+1<n and ks[a+1][1]==ks[a][1]: a+=1
    z=n-1
    while z>0 and ks[z-1][1]==ks[z][1]: z-=1
    come=a+1<n and ks[a][0]>.05 and far(a,a+1)>240 and ks[a+1][0]-ks[a][0]<=10; go=z>a+1 or (z==a+1 and not come); go=go and z>0 and far(z,z-1)>240 and ks[z][0]-ks[z-1][0]<=16
    if not(come or go): return [tuple(k) for k in ks]
    for k in ks: k[3]=1
    if come:
        (x,y),(u,v)=_xy(ks[a][1]),_xy(ks[a+1][1]); q=NEAR/far(a,a+1); t=re.sub(r'rotate\((-?[\d.]+)deg\)',lambda m: f'rotate({_rot(ks[a+1][1])+(float(m[1])-_rot(ks[a+1][1]))*.25:.1f}deg)',_to(ks[a][1],u+(x-u)*q,v+(y-v)*q))
        for i in range(a+1): ks[i][1]=t; ks[i][3]=0
        ks[a][2]='O'
    if go:
        (x,y),(u,v)=_xy(ks[z][1]),_xy(ks[z-1][1]); q=AWAY/far(z,z-1); t=_to(ks[z][1],u+(x-u)*q,v+(y-v)*q)
        for i in range(z,n): ks[i][1]=t; ks[i][3]=0
        ks[z-1][2]='i'
    return [tuple(k) for k in ks]
class Clock:
    """from a picture's own time to the reel's: knots = [(% of the picture, seconds after t0), ...]"""
    def __init__(s,t0=0,length=5,knots=None): s.t0=t0; s.length=length; s.dur=length+.25; s.k=knots or [(0,0),(96,length)]
    def at(s,p):
        k=s.k
        if p<=k[0][0]: return 0.0
        for (a,x),(b,y) in zip(k,k[1:]):
            if p<=b: return x+(y-x)*(p-a)/(b-a)
        return min(s.dur,s.length+(p-k[-1][0])*.05)
    def frames(s,fr):
        o=[]; last=-1
        for i,(p,c) in enumerate(fr): # 100 as the last one = the end of the scene; a long scene may count past 100 before it
            q=100*s.at(p)/s.dur if p<100 or i<len(fr)-1 else 100
            q=max(q,last+.004) if o else 0; q=min(100,q); o.append((round(q,3),c)); last=q
        return o
CLOCK=Clock(); WORDS={}
def said(t): # the words of a picture can be swapped: WORDS = {its own words: yours}
    return WORDS.get(t,t)
def kf(name,frames): return '@keyframes %s{%s}'%(name,''.join('%s%%{%s}'%(t,s) for t,s in frames))
def star8(cx,cy,R):
    r=R*0.765; pts=[]
    for i in range(16):
        a=math.pi/8*i-math.pi/2; q=R if i%2==0 else r
        pts.append('%.1f,%.1f'%(cx+q*math.cos(a),cy+q*math.sin(a)))
    return 'M'+'L'.join(pts)+'Z'
def zellige(uid,w,h,color,op,cell=108,fade=None):
    c=cell; R=c*.36
    mid=c/2
    # star, plus four short bars that join it to its neighbours
    bars=f'M{mid},0V{mid-R:.1f}M{mid},{c}V{mid+R:.1f}M0,{mid}H{mid-R:.1f}M{c},{mid}H{mid+R:.1f}'
    small=f'M0,0m-14,0L0,-14L14,0L0,14ZM{c},0m-14,0L{c},-14L{c+14},0L{c},14ZM0,{c}m-14,0L0,{c-14}L14,{c}L0,{c+14}ZM{c},{c}m-14,0L{c},{c-14}L{c+14},{c}L{c},{c+14}Z'
    mask=''; ref=''
    if fade:
        mask=f'<linearGradient id="{uid}_mg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"></stop><stop offset="{fade[0]}" stop-color="#fff" stop-opacity="{fade[1]}"></stop><stop offset="1" stop-color="#fff"></stop></linearGradient><mask id="{uid}_m"><rect width="{w}" height="{h}" fill="url(#{uid}_mg)"></rect></mask>'
        ref=f' mask="url(#{uid}_m)"'
    return f'<defs><pattern id="{uid}_z" width="{c}" height="{c}" patternUnits="userSpaceOnUse"><path d="{star8(mid,mid,R)}{star8(mid,mid,R*.5)}{bars}{small}" fill="none" stroke="{color}" stroke-width="2"></path></pattern>{mask}</defs><rect width="{w}" height="{h}" fill="url(#{uid}_z)" opacity="{op}"{ref}></rect>'
MOVE='cubic-bezier(.65,0,.35,1)'; FALL='cubic-bezier(.5,0,.8,.4)'
class S:
    """one picture being drawn. Times inside a picture are in % of its own 5 seconds (1 % = 0.05 s); `an` puts them on the reel's clock"""
    def __init__(s,u): s.u=u; s.css=[]; s.o=[]; s.i=0; s.hits=[]
    def an(s,frames,rest='',dur=None): # dur: a small loop of its own (breathing, blinking, waves); it ends with the story, on a full round
        s.i+=1; n=f'{s.u}_{s.i}'
        # "paused": the renderer sets the time of every animation itself. A running one would already be seconds ahead on a page that loads slowly, and that part of the video would show the end of the picture first
        if dur: d=min(dur*SLOW,max(dur*.8,LOOPS*CLOCK.length)); s.css.append(kf(n,frames)); t=f'{d:.2f}s linear {CLOCK.t0:.3f}s {max(1,math.floor(LOOPS*CLOCK.length/d+.02))} both paused'
        else: s.css.append(kf(n,CLOCK.frames(unshake(frames)))); t=f'{CLOCK.dur:.3f}s linear {CLOCK.t0:.3f}s 1 both paused'
        return (rest+'; ' if rest else '')+f'animation: {n} {t}'
    def run(s,inner,a,b,o=None,ease='cubic-bezier(.33,.4,.5,1)'): # one journey through the whole story (a road, a wheel): it is under way when the picture opens, slows down and stops with the loops
        s.i+=1; n=f'{s.u}_{s.i}'; s.css.append(kf(n,[(0,f'transform:{a};animation-timing-function:{ease}'),(100,f'transform:{b}')])); return s.g(inner,f'transform: {b}; animation: {n} {LOOPS*CLOCK.length:.2f}s linear {CLOCK.t0:.3f}s 1 both paused',o)
    def g(s,inner,style,origin=None):
        return f'<g class="mv" style="{style}{f"; transform-origin: {origin[0]}px {origin[1]}px" if origin else ""}">{inner}</g>'
    def __iadd__(s,x): s.o.append(x); return s
    def write(s,inner,a,d=8): # handwriting: uncovered from left to right
        h='clip-path:inset(-20% 100% -20% 0)'; v='clip-path:inset(-20% -5% -20% 0)'; return s.g(inner,s.an([(0,h),(a,h+';animation-timing-function:linear'),(a+d,v),(100,v)]))
    def draw(s,d,a,dur,col,w,extra=''): return f'<path class="mv" d="{d}" pathLength="100" stroke-dasharray="100 220" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" style="{s.an([(0,"stroke-dashoffset:110"),(a,"stroke-dashoffset:110;animation-timing-function:ease-in-out"),(a+dur,"stroke-dashoffset:0"),(100,"stroke-dashoffset:0")])}"{extra}></path>'
    def steps(s,items,x,y,size,fill,anchor='start',last=True,font=None):
        # items: [(start%, text)], one replaces the other
        o=''
        for i,(a,t) in enumerate(items):
            b=items[i+1][0] if i+1<len(items) else None; el=tx(x,y,t,size,fill,font or TITLE,800,anchor)
            f=[(0,'opacity:0'),(a,'opacity:0'),(a+.1,'opacity:1')] if a>0 else [(0,'opacity:1')]
            f+=[(b,'opacity:1'),(b+.1,'opacity:0'),(100,'opacity:0')] if b else [(100,'opacity:1')]
            o+=s.g(el,s.an(f,'opacity: 0' if b or not last else ''))
        return o
CW={**{c:.59 for c in '0123456789'},**{c:.27 for c in " .,'’:il!-"},**{c:.38 for c in 'jtfr'},**{c:.84 for c in 'mwMW'},'+':.6,'«':.5,'»':.5}
def tw(t,size): t=said(t); return size*sum(CW.get(c,.64 if c.isupper() else .55) for c in t)
def tx(x,y,t,size,fill=None,font=None,w=700,anchor='start'):
    t=said(t); a='' if anchor=='start' else f' text-anchor="{anchor}"'; f=font or UI
    ls=f' letter-spacing="{-size*.015:.2f}"' if f==TITLE else ''
    return f'<text x="{x}" y="{y}"{a} font-family="{f}" font-weight="{w}" font-size="{size}"{ls} fill="{fill or K}">{t}</text>'
def rr(x,y,w,h,r,f,e=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}"{e}></rect>'
def ci(x,y,r,f,e=''): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}"{e}></circle>'
def pa(d,f='none',st=None,w=0,e=''): return f'<path d="{d}" fill="{f}"'+(f' stroke="{st}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if st else '')+f'{e}></path>'
def star5(cx,cy,R):
    pts=[]
    for i in range(10):
        a=math.pi/5*i-math.pi/2; q=R if i%2==0 else R*.47
        pts.append('%.1f,%.1f'%(cx+q*math.cos(a),cy+q*math.sin(a)))
    return 'M'+'L'.join(pts)+'Z'
def archp(x,y,w,h): r=w/2; return f'M{x},{y+h}V{y+r}a{r},{r} 0 0 1 {w},0V{y+h}Z'
def clip(i,inner,shape): return f'<clipPath id="{i}">{shape}</clipPath><g clip-path="url(#{i})">{inner}</g>'
def tick(x,y,k,c,w=9): return pa(f'M{x-16*k},{y+1*k}l{11*k},{12*k}l{22*k},{-25*k}','none',c,w)
def phoneicon(x,y,k,c): return f'<path transform="translate({x-24*k:.1f},{y-24*k:.1f}) scale({2*k})" d="M6.6 10.8c1.4 2.8 3.8 5.1 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1C10.6 21 3 13.4 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.2.2 2.4.6 3.6.1.3 0 .7-.2 1z" fill="{c}"></path>'
EZ={'m':MOVE,'f':FALL,'e':EASE,'l':'linear','i':'ease-in-out','o':'ease-out','b':'cubic-bezier(.2,.75,.3,1)'}
def X(x=0,y=0,r=0,s=1): return f'translate({x}px,{y}px) rotate({r}deg) scale({s})'
def _tf(s,inner,ks,o=None,dur=None,pan=False): # pan: the view itself travels, so a long way is no flight in or out
    # ks: (time %, transform, ease to the next one, opacity)
    ks=[tuple(k)+(None,)*(4-len(k)) for k in ks]; ks=ks if pan else calm(ks)
    if any(k[3] is not None for k in ks):
        c=1; q=[]
        for k in ks: c=k[3] if k[3] is not None else c; q.append(k[:3]+(c,))
        ks=q
    if ks[0][0]>0: ks=[(0,)+ks[0][1:]]+ks
    if ks[-1][0]<100: ks=ks+[(100,)+ks[-1][1:]]
    fr=[(round(t,2),f'transform:{tr}'+(f';opacity:{op}' if op is not None else '')+(f';animation-timing-function:{EZ[e]}' if e else '')) for t,tr,e,op in ks]
    last=ks[-1]; rest=('' if last[1] in('none',X()) else f'transform: {last[1]}')
    if last[3] is not None and last[3]<1: rest+=('; ' if rest else '')+f'opacity: {last[3]}'
    return s.g(inner,s.an(fr,rest,dur),o)
S.tf=_tf
def li(d,c,w,e=''): return pa(d,'none',c,w,e)
def bubble(x,y,w,h,f,side='l',r=30):
    t=f'M{x+r},{y}H{x+w-r}a{r},{r} 0 0 1 {r},{r}V{y+h-(r if side=="l" else 0)}'
    if side=='l': t+=f'a{r},{r} 0 0 1 {-r},{r}H{x}V{y+r}a{r},{r} 0 0 1 {r},{-r}Z'
    else: t+=f'H{x+r}a{r},{r} 0 0 1 {-r},{-r}V{y+r}a{r},{r} 0 0 1 {r},{-r}Z'
    return pa(t,f)
def ico(n,x,y,k,c,b=WH):
    g=f'<g transform="translate({x},{y}) scale({k})">'
    if n=='phone': return phoneicon(x,y,k*1.1,c)
    if n=='cal': q=rr(-34,-30,68,64,12,c)+rr(-24,-6,48,30,5,b)+li('M-18,-38v14M18,-38v14',c,9)+rr(-17,1,14,8,3,c)+rr(3,11,14,8,3,c)
    if n=='broom': q=li('M26,-38L-2,2',c,10)+pa('M-14,-6L12,12L-2,40L-40,16Z',c)
    if n=='bed': q=rr(-42,-26,10,60,4,c)+rr(-36,2,78,22,6,c)+rr(-28,-16,26,18,7,c)+rr(34,6,10,28,4,c)
    if n=='msg': q=pa('M-24,-30h48a14,14 0 0 1 14,14v22a14,14 0 0 1 -14,14h-22l-20,18v-18h-6a14,14 0 0 1 -14,-14v-22a14,14 0 0 1 14,-14Z',c)
    if n=='key': q=f'<circle cx="0" cy="-22" r="16" fill="none" stroke="{c}" stroke-width="10"></circle>'+li('M0,-4V38M0,34h18M0,18h13',c,10)
    if n=='page': q=rr(-28,-36,56,72,8,c)+li('M-14,-16h28M-14,0h28M-14,16h16',b,7)
    if n=='heart': q=pa('M0,34c-50,-34 -46,-68 -20,-68c12,0 20,12 20,12s8,-12 20,-12c26,0 30,34 -20,68Z',c)
    return g+q+'</g>'
def ppts(d,n=24):
    import re as _r
    T=_r.findall(r'([MmLlHhVvCcQqZz])([^MmLlHhVvCcQqZz]*)',d); P=[]; c=(0,0); st=(0,0)
    for op,ar in T:
        a=[float(v) for v in _r.findall(r'-?\d*\.?\d+',ar)]; rel=op.islower(); O=op.upper(); i=0
        ab=lambda x,y:(x+c[0],y+c[1]) if rel else (x,y)
        if O=='Z': P+=[(c[0]+(st[0]-c[0])*j/n,c[1]+(st[1]-c[1])*j/n,1) for j in range(1,n+1)]; c=st; continue
        while i<len(a):
            if O=='M': c=ab(a[i],a[i+1]); st=c; P.append((*c,0)); i+=2; O='L'; continue
            if O=='H': e=((c[0] if rel else 0)+a[i],c[1]); i+=1; cs=[c,e]
            elif O=='V': e=(c[0],(c[1] if rel else 0)+a[i]); i+=1; cs=[c,e]
            elif O=='L': cs=[c,ab(a[i],a[i+1])]; i+=2
            elif O=='Q': cs=[c,ab(a[i],a[i+1]),ab(a[i+2],a[i+3])]; i+=4
            else: cs=[c,ab(a[i],a[i+1]),ab(a[i+2],a[i+3]),ab(a[i+4],a[i+5])]; i+=6
            for j in range(1,n+1):
                q=cs; u=j/n
                while len(q)>1: q=[tuple((1-u)*A[k]+u*B[k] for k in (0,1)) for A,B in zip(q,q[1:])]
                P.append((*q[0],1))
            c=cs[-1]
    L=[0]
    for A,B in zip(P,P[1:]): L.append(L[-1]+(math.hypot(B[0]-A[0],B[1]-A[1]) if B[2] else 0))
    return P,[l/L[-1] for l in L]
def _bz(t,x1=.42,x2=.58): # ease-in-out: progress at time t
    lo,hi=0,1
    for _ in range(30):
        m=(lo+hi)/2
        if 3*(1-m)**2*m*x1+3*(1-m)*m*m*x2+m**3<t: lo=m
        else: hi=m
    return 3*(1-lo)*lo*lo+lo**3
def along(d,a,dur,steps=10): # [(time %, x, y)] of the tip of s.draw(d,a,dur)
    P,L=ppts(d); o=[]
    for i in range(steps+1):
        f=_bz(i/steps)*1.1-.1; j=next((q for q,l in enumerate(L) if l>=max(0,f)),len(L)-1); o.append((round(a+dur*i/steps,2),P[j][0],P[j][1]))
    return o
def ico2(n,x,y,k,c,b=WH):
    g=f'<g transform="translate({x},{y}) scale({k})">'
    if n=='linge': q=rr(-36,-40,72,80,12,c)+ci(0,8,25,b)+ci(0,8,15,c)+li('M-9,8q5,-6 9,0t9,0',b,5)+ci(-20,-28,4.5,b)+rr(2,-32,24,8,4,b)
    elif n=='money': q=rr(-34,-38,68,76,9,c)+''.join(rr(-22+i*16,24-h,11,h,3,b) for i,h in enumerate((18,30,46)))
    elif n=='house': q=pa('M-36,-4L0,-38L36,-4V34H-36Z',c)+pa(archp(-10,6,20,28),b)
    else: return ico(n,x,y,k*(1.5 if n=='phone' else 1),c,b)
    return g+q+'</g>'
INN='cubic-bezier(.45,.05,.3,1)'; OUT_='cubic-bezier(.215,.61,.355,1)'; BCK='cubic-bezier(.2,.75,.3,1)'      # start softly and land softly; B springs no more
EZ.update({'I':INN,'O':OUT_,'B':BCK})
def _gr(i,st,d='v',x=''):
    v={'v':'x1="0" y1="0" x2="0" y2="1"','h':'x1="0" y1="0" x2="1" y2="0"','d':'x1="0" y1="0" x2="1" y2="1"'}.get(d)
    q=''.join(f'<stop offset="{o}" stop-color="{c}"'+(f' stop-opacity="{a[0]}"' if a else '')+'></stop>' for o,c,*a in st)
    return f'<linearGradient id="{i}" {v}>{q}</linearGradient>' if v else f'<radialGradient id="{i}" {d}>{q}</radialGradient>'
def _dp(i,c,b,o,dx=0,dy=0): return f'<filter id="{i}" x="-60%" y="-60%" width="220%" height="220%"><feDropShadow dx="{dx}" dy="{dy}" stdDeviation="{b}" flood-color="{c}" flood-opacity="{o}"></feDropShadow></filter>'
def _bl(i,b): return f'<filter id="{i}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{b}"></feGaussianBlur></filter>'
SH='#242B4D'
MAT={'y':[(0,LIT),(1,LIT2)],
 'k':[(0,'#425073'),(1,'#131535')],'kd':[(0,'#1F2446'),(1,'#080A20')],'c':[(0,'#7F8F9E'),(1,'#3F4D71')],
 'a':[(0,'#66D6FD'),(1,'#28AADF')],'ad':[(0,'#26A2D7'),(1,'#196F9E')],
 'w':[(0,'#FFFFFF'),(1,'#E8EFF4')],'wd':[(0,'#D1DCE6'),(1,'#A3B3C3')],'sk':[(0,'#FFFFFF'),(1,'#D9E2EA')],
 'gl':[(0,'#FFFFFF',.5),(1,'#FFFFFF',0)],'dn':[(0,'#111333',0),(1,'#111333',.45)],'fl':[(0,'#F9FBFC'),(1,'#D4E2ED')],'r':[(0,'#F2604C'),(1,'#B3200F')]}
MATH={
 'kh':[(0,'#0B0C28'),(.22,'#677A96'),(.45,'#2C3557'),(.8,'#131535'),(1,'#2F385B')],
 'ah':[(0,'#1E7FB1'),(.22,'#A0E4FF'),(.46,'#38C9F6'),(.82,'#218EC1'),(1,'#52D1FB')],
 'wh':[(0,'#BDCCD9'),(.26,'#FFFFFF'),(.6,'#EEF3F8'),(1,'#B1C1CF')],
 'sb':[(0,'#7487A1'),(.17,'#FCFDFE'),(.4,'#E6ECF3'),(.74,'#8F9FAE'),(.92,'#EBF0F5'),(1,'#9EACB9')],
 's':[(0,'#647693'),(.16,'#F9FBFC'),(.36,'#C1CDD9'),(.6,'#6C7F9A'),(.8,'#F2F6FA'),(1,'#7C8B9A')]}
MATR={'bw':('cx=".36" cy=".28" r=".78"',[(0,'#FFFFFF'),(.55,'#E8EEF4'),(1,'#8FA0B0')]),'bk':('cx=".36" cy=".28" r=".78"',[(0,'#7B90A4'),(.45,'#283052'),(1,'#0C0E2B')]),'ba':('cx=".36" cy=".28" r=".78"',[(0,'#BCECFF'),(.42,'#38C9F6'),(1,'#1C77A7')]),
 'Lw':('cx=".5" cy=".5" r=".5"',[(0,'#FFFFFF',.95),(.5,'#FFFFFF',.4),(1,'#FFFFFF',0)]),'Lg':('cx=".5" cy=".5" r=".5"',[(0,'#FFFFFF',.7),(.45,'#FFFFFF',.28),(1,'#FFFFFF',0)]),'Ly':('cx=".5" cy=".5" r=".5"',[(0,LIT,.95),(.45,LIT,.35),(1,LIT,0)]),'La':('cx=".5" cy=".5" r=".5"',[(0,GLOW,.7),(.45,GLOW,.28),(1,GLOW,0)])}
class Z(S):
    def __init__(s,u): S.__init__(s,u); s.bg=''; s.fg=''; s.kind='day'; s.floor=0; s.open=s.front=False; s.words=None; s.sun=True # for the frame (daylight.py): open = the drawing runs on over the whole frame, front = a table stands in front of its cut bottom edge, words='w' = white captions (the ground under them is dark), sun=False = no sun in the sky (the drawing has its own)
    def f(s,n): return f'url(#{s.u}_{n})'
    def fx(s,n,inner,e=''): return f'<g filter="url(#{s.u}_{n})"{e}>{inner}</g>'
    def defs(s,txt):
        u=s.u; d=''
        for n,st in MAT.items(): d+=_gr(f'{u}_{n}',st) if f'#{u}_{n})' in txt else ''
        for n,st in MATH.items(): d+=_gr(f'{u}_{n}',st,'h') if f'#{u}_{n})' in txt else ''
        for n,(v,st) in MATR.items(): d+=_gr(f'{u}_{n}',st,v) if f'#{u}_{n})' in txt else ''
        for n,x in {'sh':_dp(f'{u}_sh',SH,15,.34,10,18),'s2':_dp(f'{u}_s2',SH,6,.32,3,6),'ga':_dp(f'{u}_ga','#38C9F6',20,.6),'gw':_dp(f'{u}_gw','#FFFFFF',16,.95),'gy':_dp(f'{u}_gy',LIT2,18,.75),'b4':_bl(f'{u}_b4',4),'b10':_bl(f'{u}_b10',10),'b26':_bl(f'{u}_b26',26)}.items(): d+=x if f'#{u}_{n})' in txt else ''
        return d
    def day(s,floor=612,ax=330,ay=60,aw=470,ah=560): # wall, sunlight through an arch, table. In a reel the wall and the light are the frame's own (daylight.py): only kind and floor count
        u=s.u; s.kind='day'; s.floor=floor; g=14; m=ax+aw/2; q=ay+ah*.52; r=aw/2
        a=pa(f'M{m-g},{q-g}H{ax}V{ay+r}A{r},{r} 0 0 1 {m-g},{ay}Z',SUN)+pa(f'M{m+g},{q-g}H{ax+aw}V{ay+r}A{r},{r} 0 0 0 {m+g},{ay}Z',SUN)+pa(f'M{m-g},{q+g}H{ax}V{ay+ah}H{m-g}Z',SUN)+pa(f'M{m+g},{q+g}H{ax+aw}V{ay+ah}H{m+g}Z',SUN)
        s.bg=_gr(u+'_wall',[(0,'#F3F7FA'),(.5,'#E8EFF4'),(1,'#D4E2ED')],'cx=".45" cy=".4" r=".8"')+rr(0,0,1080,768,0,f'url(#{u}_wall)')+zellige(u,1080,768,K,.05,120)
        s.bg+=s.tf(f'<g transform="translate({ay*.3+60},0) skewX(-13)" filter="url(#{u}_b4)" opacity=".82">{a}</g>',[(0,X(-16,0),'l'),(100,X(16,0))])
        if floor: s.bg+=f'<g filter="url(#{u}_b10)" opacity=".35">{rr(-20,floor-14,1120,22,0,"#6B7D99")}</g>'+rr(0,floor,1080,768-floor,0,s.f('fl'))+rr(0,floor,1080,5,0,WH)
    def sky(s): # outside: a low sun, no window
        u=s.u; s.kind='sky'; s.bg=_gr(u+'_wall',[(0,'#C5DAEB'),(.6,'#E8EFF4'),(1,'#F9FBFC')])+rr(0,0,1080,768,0,f'url(#{u}_wall)')+zellige(u,1080,768,K,.035,120)
        s.bg+=s.tf(f'<ellipse cx="800" cy="250" rx="420" ry="400" fill="{s.f("Ly")}" opacity=".4"></ellipse>'+ci(800,250,84,LIT),[(0,X(0,14),'l'),(100,X(0,-14))])
    def night(s,floor=640):
        u=s.u; s.kind='night'; s.floor=floor; s.bg=_gr(u+'_wall',[(0,'#DCE8F2'),(.55,'#C6D7E6'),(1,'#A9C1D7')],'cx=".5" cy=".42" r=".75"')+rr(0,0,1080,768,0,f'url(#{u}_wall)')+zellige(u,1080,768,'#5D78A0',.05,120)
        if floor: s.bg+=f'<g filter="url(#{u}_b10)" opacity=".35">{rr(-20,floor-14,1120,22,0,"#6B7D99")}</g>'+rr(0,floor,1080,768-floor,0,s.f('fl'))+rr(0,floor,1080,5,0,WH)
    def cast(s,x,y,rx,ry=16,o=.4): return f'<g filter="url(#{s.u}_b10)" opacity="{o}"><ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{SH}"></ellipse></g>'
    def bob(s,inner,d,sec,o,ax='rotate'): # a little life while the story runs
        d=d*.6
        A,B=(f'rotate({-d}deg)',f'rotate({d}deg)') if ax=='rotate' else (f'translateY({-d}px)',f'translateY({d}px)')
        return s.g(inner,s.an([(0,f'transform:{A};animation-timing-function:ease-in-out'),(50,f'transform:{B};animation-timing-function:ease-in-out'),(100,f'transform:{A}')],'',sec),o)
    def num(s,items,x,y,size,fill=K,anchor='middle',d=2.4): # a number that changes in its place
        o=''
        for i,(a,t) in enumerate(items):
            b=items[i+1][0] if i+1<len(items) else None; el=tx(x,y,t,size,fill,TITLE,800,anchor); f=[]
            if a>0: f=[(0,'opacity:0;transform:scale(1.05)'),(a,'opacity:0;transform:scale(1.05)'),(a+.1,f'opacity:.5;transform:scale(1.05);animation-timing-function:{OUT_}')]
            f+=[(a+d if a>0 else 0,'opacity:1;transform:scale(1)')]
            f+=[(b,'opacity:1;transform:scale(1)'),(b+.1,'opacity:0;transform:scale(1)'),(100,'opacity:0;transform:scale(1)')] if b else [(100,'opacity:1;transform:scale(1)')]
            o+=s.g(el,s.an(f,'opacity: 0' if b else ''),(x,y-size*.35))
        return o
    def ltag(s,x,y,h,t,size,a,ring=None,way='top',right=None):
        t=said(t); s.hits.append(('tag',a+4.4)); L2=t.split('|'); w=round(h*(1.1 if len(L2)<2 else 1.0)+max(tw(q,size) for q in L2)*.97); x=right-w if right else x; r=h/2 if len(L2)<2 else h*.42; hx=x+h*.46; R_=h*.36; rc=hx-R_; sw=h*.085; q=h*.22; rg=ring or s.f('s')
        body=f'M{x+r},{y-h/2}H{x+w-q}a{q},{q} 0 0 1 {q},{q}V{y+h/2-q}a{q},{q} 0 0 1 -{q},{q}H{x+r}A{r},{r} 0 0 1 {x},{y+h/2-r}V{y-h/2+r}A{r},{r} 0 0 1 {x+r},{y-h/2}Z'
        hole=f'M{hx-h*.15},{y}a{h*.15},{h*.15} 0 1 0 {h*.3},0a{h*.15},{h*.15} 0 1 0 {-h*.3},0Z'
        g=f'<circle cx="{rc}" cy="{y}" r="{R_}" fill="none" stroke="{K}" stroke-width="{sw*1.25}"></circle>'
        g+=s.fx('sh',f'<path d="{body}{hole}" fill="{AC}" fill-rule="evenodd"></path>')+f'<path d="{body}{hole}" fill="{s.f("a")}" fill-rule="evenodd"></path>'
        g+=pa(f'M{x+r},{y-h/2+4}H{x+w-q}a{q-4},{q-4} 0 0 1 {q-4},{q-4}V{y-h*.08}H{x+h*.72}A{h*.3},{h*.3} 0 0 0 {x+h*.2},{y-h*.12}A{r-4},{r-4} 0 0 1 {x+r},{y-h/2+4}Z',s.f('gl'),e=' opacity=".55"')
        g+=f'<circle cx="{hx}" cy="{y}" r="{h*.17}" fill="none" stroke="{SL}" stroke-width="{h*.045}"></circle>'
        g+=f'<path d="M{rc-R_},{y}A{R_},{R_} 0 0 1 {rc+R_},{y}" fill="none" stroke="{K}" stroke-width="{sw*1.25}" stroke-linecap="round"></path><path d="M{rc-R_},{y}A{R_},{R_} 0 0 1 {rc+R_},{y}" fill="none" stroke="#9BADBE" stroke-width="{sw*.4}" stroke-linecap="round"></path>'
        g+=''.join(f'<text x="{x+h*(.8 if len(L2)<2 else .72):.1f}" y="{y+size*.345+(j-(len(L2)-1)/2)*size*.98:.1f}" font-family="{TITLE}" font-weight="800" font-size="{size}" letter-spacing="{-size*.015:.2f}" fill="{ON}">{q}</text>' for j,q in enumerate(L2))
        rm=math.degrees(math.asin(max(0,min(1,(758-y-h/2)/w)))); up=min(1.5,rm)
        dy=-44
        an=s.an([(0,f'opacity:0;transform:translateY({dy}px)'),(a,f'opacity:0;transform:translateY({dy}px);animation-timing-function:{OUT_}'),(a+7,'opacity:1;transform:none'),(100,'opacity:1;transform:none')])
        if way!='top': # from the side, or in its place, when coming from above would cross the words
            st_='translateX(48px)' if way=='right' else 'scale(.95)'
            an=s.an([(0,f'opacity:0;transform:{st_}'),(a,f'opacity:0;transform:{st_}'),(a+.05,f'opacity:.02;transform:{st_};animation-timing-function:{OUT_}'),(a+7,'opacity:1;transform:none'),(100,'opacity:1;transform:none')])
        return s.g(g,an,(hx,y))
    def done(s,aria):
        """the finished picture: its drawing and the gradients it uses (the animations are in s.css). The slow push is the frame's (daylight.py)"""
        s.aria=aria; s.art=''.join(s.o)+s.fg; s.defs_=s.defs(s.art); return s
def spec(d,w,o=.75,e=''): return li(d,WH,w,f' opacity="{o}"{e}')
def winref(x,y,k,r=0,o=.7): # the arch window, seen in something shiny
    return f'<g transform="translate({x},{y}) rotate({r}) skewX(-8) scale({k})" opacity="{o}">'+pa('M0,0V-34A24,24 0 0 1 22,-58V0ZM28,0V-58A24,24 0 0 1 50,-34V0ZM0,6H22V34H0ZM28,6H50V34H28Z',WH)+'</g>'
def T(x,y,g,r=0,k=1,e=''): return f'<g transform="translate({x},{y})'+(f' rotate({r})' if r else '')+(f' scale({k})' if k!=1 else '')+f'"{e}>{g}</g>'
def _ap(s,inner,a,o=None,fr=None,d=5,e='B'):
    fr=fr or X(0,0,0,SMALL); a=max(a,.3); x,y=_xy(fr); q=min(1,FAR/max(1,math.hypot(x,y)))
    fr=re.sub(r'scale\(([\d.]+)\)',lambda m: f'scale({max(SMALL,min(1.04 if SMALL>.9 else 1.6,float(m[1])))})',_to(fr,x*q,y*q) if q<1 else fr); fr=re.sub(r'rotate\((-?[\d.]+)deg\)',lambda m: f'rotate({max(-TURN,min(TURN,float(m[1])))}deg)',fr)      # in its place, or from a few pixels off
    return s.tf(inner,[(0,fr,None,0),(a-.1,fr,None,0),(a,fr,e,1),(a+d,X(),None,1)],o)
def _land(s,inner,a,dx=0,dy=-780,r=0,o=None,d=6): # from a short way off, lands softly at a
    d=max(d,7); b=max(.1,a-d); q=min(1,NEAR/max(1,math.hypot(dx,dy))); fr=X(round(dx*q),round(dy*q),round(r*.2,1))
    return s.tf(inner,[(0,fr,None,0),(b,fr,'O',0),(max(a,b+3),X(),None,1)],o)
def _leave(s,inner,a,dx,dy,r=0,o=None,d=8,e='i'):
    q=min(1,AWAY/max(1,math.hypot(dx,dy))); t=X(round(dx*q),round(dy*q),round(r*.4,1)); return s.tf(inner,[(0,X(),None,1),(a,X(),e,1),(a+max(d,8),t,None,0),(100,t,None,0)],o)
def _shake(s,inner,ts,o,dx=6,r=1.4): # one soft nod each time; none after the key tag has landed
    ts=[a for a in ts if a<=56] or ts[:1]; f=[(0,'transform:none')]; IO=';animation-timing-function:ease-in-out'
    for a in ts: f+=[(a,'transform:none'+IO),(a+2.6,f'transform:translateX({round(-dx*.4,1)}px) rotate({round(-r*.5,2)}deg)'+IO),(a+6.5,'transform:none')]
    return s.g(inner,s.an(f+[(100,'transform:none')]),o)
def _squash(s,inner,ts,o,k=.04):
    f=[(0,'transform:none')]; k=k*SQ
    for a in ts: f+=[(a,f'transform:none;animation-timing-function:{OUT_}'),(a+1.2,f'transform:scale({1+k*.5:.3f},{1-k:.3f});animation-timing-function:{BCK}'),(a+5,'transform:none')]
    return s.g(inner,s.an(f+[(100,'transform:none')]),o)
def _seen(s,inner,a,b=None,d=.3):
    f=[(0,'opacity:0'),(a,'opacity:0'),(a+d,'opacity:1')] if a>0 else [(0,'opacity:1')]
    f+=[(b,'opacity:1'),(b+d,'opacity:0'),(100,'opacity:0')] if b else [(100,'opacity:1')]
    return s.g(inner,s.an(f,'opacity: 0' if b else ''))
def _blink(s,g,o,sec=2): return s.g(g,s.an([(0,'transform:none'),(44,'transform:none'),(47,'transform:scaleY(.08)'),(50,'transform:none'),(100,'transform:none')],'',sec),o)
def _conf(s,cx,cy,a,n=10,seed=4,R=(200,380),no=None,sq=.62): # zellige confetti
    rn=random.Random(seed); o=''
    for i in range(n):
        an=-math.pi*(.04+.92*(i+.5)/n)+rn.uniform(-.06,.06); d=rn.uniform(*R); x=cx+math.cos(an)*d*1.1; y=cy+math.sin(an)*d*sq; z=rn.uniform(9,17)
        if no and no[0]<x<no[2] and no[1]<y<no[3]+90: continue
        sp=rn.choice((-1,1))*rn.randint(20,50); f0=f'translate({(cx-x)*.25:.0f}px,{(cy-y)*.25:.0f}px)'
        o+=s.g(pa(star8(round(x),round(y),z),(AC,WH,K if not getattr(s,'dark',0) else SL,'#A0E4FF')[i%4]),s.an([(0,f'opacity:0;transform:{f0} scale(.7)'),(a,f'opacity:0;transform:{f0} scale(.7);animation-timing-function:{OUT_}'),(a+12,f'opacity:1;transform:rotate({sp}deg);animation-timing-function:ease-in'),(a+30,f'opacity:0;transform:translateY(44px) rotate({sp*1.6:.0f}deg)'),(100,f'opacity:0;transform:translateY(44px) rotate({sp*1.6:.0f}deg)')],'opacity: 0'),(round(x),round(y)))
    return o
for _n,_f in dict(ap=_ap,land=_land,leave=_leave,shake=_shake,squash=_squash,seen=_seen,blink=_blink,conf=_conf).items(): setattr(Z,_n,_f)
def gloss(s,x,y,w,h,r=10,o=.55): return rr(x+5,y+5,w-10,round(h*.42),r,s.f('gl'),f' opacity="{o}"')
def plate(s,x,y,w,h,t,size,m='w',fill=None,r=None,font=None,anchor='middle',pad=0,sh='s2'): # a small slab with words on it
    r=h/2 if r is None else r; fill=fill or (K if m in('w','wd','fl') else ON if m in('a','ah','ba') else WH)
    return s.fx(sh,rr(x,y,w,h,r,s.f(m)))+gloss(s,x,y,w,h,min(r,h*.42*.9))+(tx(x+w/2 if anchor=='middle' else x+pad,y+h/2+size*.35,t,size,fill,font or UI,800,anchor) if t else '')
def chk(s,x,y,k=1,m='ba',c=ON): return s.fx('s2',ci(x,y,30*k,s.f(m)))+tick(x,y,k,c,round(8*k,1))
def key3(s,m='s',t=(146,186),hot=None): # ring centre at 0,0, shaft down to 214
    F=s.f; hl='#FFFFFF' if m=='s' else '#B4EAFF'
    g=rr(-12,34,24,180,9,F(m))+''.join(rr(4,y,44,20,6,F(m)) for y in t)+rr(-20,44,40,16,8,F(m))
    g+=f'<path d="M0,-58a58,58 0 1 0 .1,0ZM0,-30a30,30 0 1 1 -.1,0Z" fill="{F(m)}" fill-rule="evenodd"></path>'
    return g+li('M-43,-8A44,44 0 0 1 -6,-43',hl,6,' opacity=".85"')+rr(-7,64,5,140,2.5,hl,' opacity=".7"')
def door3(s,x,y,w,h,m='a',a=None,d=9,op=.24,inside='',hinge='l',fr=16,stud=True,extra='',num=None):
    F=s.f; s.n=getattr(s,'n',0)+1; u=f'{s.u}_dr{s.n}'; A=archp(x,y,w,h)
    g=s.fx('sh',pa(archp(x-fr,y-fr,w+2*fr,h+fr),F('w')))+pa(archp(x-fr+4,y-fr+4,w+2*fr-8,h+fr-4),'none',WH,3)
    hx=x if hinge=='l' else x+w; sk=-7 if hinge=='l' else 7; q=w*.1; far=x+w*(.86 if hinge=='l' else .14)
    lf=pa(A,F(m))+pa(archp(x+q,y+q,w-2*q,h-q*1.8),'none','#090A25',3,' opacity=".4"')+pa(archp(x+q-3,y+q-3,w-2*q,h-q*1.8),'none',WH,3,' opacity=".3"')
    if stud: lf+=''.join(ci(round(x+w*(.2+.15*c),1),round(y+h*v,1),round(w*.026,1),F('bw')) for v in(.5,.7,.9) for c in range(5) if not(v==.7 and c in((4,) if hinge=='l' else (0,))))+pa(star8(x+w/2,y+h*.27,w*.17),'none',WH,4,' opacity=".55"')+pa(star8(x+w/2,y+h*.27,w*.08),WH,e=' opacity=".55"')
    lf+=f'<circle cx="{far:.0f}" cy="{y+h*.69:.0f}" r="{w*.052:.0f}" fill="none" stroke="{F("s")}" stroke-width="{max(6,w*.03):.0f}"></circle>'+pa(A,F('dn'),e=' opacity=".55"')+extra
    if a is not None: lf=s.tf(lf,[(0,'scaleX(1) skewY(0deg)','l'),(a,'scaleX(1) skewY(0deg)','m'),(a+d,f'scaleX({op*.8:.2f}) skewY({sk}deg)','i'),(a+d+4,f'scaleX({op}) skewY({sk}deg)')],(hx,y+h))
    return g+_gr(u+'_i',[(0,'#FFFFFF'),(.6,'#EEF3F8'),(1,'#BFD0DF')])+clip(u,pa(A,f'url(#{u}_i)')+inside+lf,pa(A,'#000'))
def phone3(s,x,y,w,h,scr='',r=40,dark=False):
    s.n=getattr(s,'n',0)+1; u=f'{s.u}_ph{s.n}'; F=s.f; b=12; q=rr(x+b,y+b,w-2*b,h-2*b,r-9,'#000')
    return s.fx('sh',rr(x,y,w,h,r,F('kh')))+rr(x+4,y+4,w-8,h-8,r-4,'#0B0D28')+clip(u,rr(x+b,y+b,w-2*b,h-2*b,r-9,F('kd') if dark else F('w'))+scr,q)+rr(x+w/2-w*.12,y+b+10,w*.24,14,7,'#0B0D28')+li(f'M{x+3},{y+r+20}V{y+h*.4:.0f}','#90A4B7',3,' opacity=".8"')
def head3(s,eyes='open',mouth='smile',shades=False,hair='k'):
    F=s.f; g=f'<ellipse cx="-88" cy="12" rx="17" ry="21" fill="#D3DDE6"></ellipse><ellipse cx="88" cy="12" rx="17" ry="21" fill="#C3D0DC"></ellipse><ellipse cx="0" cy="0" rx="87" ry="97" fill="{F("sk")}"></ellipse>'
    g+=pa('M-92,4C-108,-88 -60,-128 8,-128C76,-128 108,-84 92,4C88,-28 76,-48 56,-60C16,-44 -36,-44 -64,-60C-80,-44 -88,-24 -92,4Z',F(hair))+spec('M-66,-84C-46,-108 -14,-112 20,-110',8,.3)
    g+=f'<ellipse cx="-50" cy="34" rx="17" ry="10" fill="#8FE0FF" opacity=".28"></ellipse><ellipse cx="50" cy="34" rx="17" ry="10" fill="#8FE0FF" opacity=".28"></ellipse>'
    e={'open':ci(-32,6,10.5,K)+ci(32,6,10.5,K)+ci(-29,2,3.4,WH)+ci(35,2,3.4,WH),'wide':ci(-32,4,19,WH)+ci(32,4,19,WH)+ci(-31,6,9,K)+ci(33,6,9,K),'shut':li('M-48,6q16,12 32,0M16,6q16,12 32,0',K,7),'happy':li('M-48,10q16,-18 32,0M16,10q16,-18 32,0',K,7),'tired':li('M-48,4H-16M16,4H48',K,8)+li('M-44,20q12,8 24,0M20,20q12,8 24,0','#A1B1C0',5),'left':ci(-38,6,10.5,K)+ci(26,6,10.5,K),'':''}[eyes]
    if eyes in('open','wide','left'): e=s.blink(e,(0,6))
    if shades: e=rr(-72,-18,64,46,16,F('kd'))+rr(8,-18,64,46,16,F('kd'))+li('M-10,-6H10M-70,-8L-88,-12M70,-8L88,-12',K,8)+spec('M-58,-6l14,-4M22,-6l14,-4',5,.7)
    m={'smile':li('M-28,46q28,25 56,0',K,8),'grin':pa('M-30,42H30C28,78 -28,78 -30,42Z',K)+pa('M-24,44H24V52H-24Z',WH),'flat':li('M-22,56H22',K,8),'sad':li('M-26,64q26,-24 52,0',K,8),'o':f'<ellipse cx="0" cy="58" rx="13" ry="16" fill="{K}"></ellipse>','':''}[mouth]
    return g+e+m
def bust3(s,top='k',shirt='w'):
    F=s.f; return pa('M-200,300V236C-200,150 -120,126 -46,108H46C120,126 200,150 200,236V300Z',F(top))+pa('M-58,110L0,196L58,110Z',F(shirt))+pa('M-58,110L-92,128L-44,232L0,196Z',F('kd'))+pa('M58,110L92,128L44,232L0,196Z',F('kd'))+rr(-36,60,72,82,26,F('wd'))
def finger3(s): # finger tip at 0,0 pointing up
    F=s.f; return pa('M-21,0a21,21 0 0 1 42,0v84l58,14a36,36 0 0 1 27,40l-14,82H-10L-68,148a21,21 0 0 1 30,-29l17,15Z',F('sk'))+li('M21,90v38M58,104l-4,34','#BDCCD9',5)+pa('M-12,-4a12,12 0 0 1 24,0v14h-24Z','#FFFFFF',e=' opacity=".8"')+rr(-28,206,138,190,20,F('k'))+rr(-22,196,126,26,10,F('w'))
def palm3(s,x,y,k,m='k'):
    F=s.f; lv=('M12,-176C-20,-214 -62,-204 -84,-168C-52,-184 -20,-184 12,-172Z','M12,-176C44,-214 86,-204 108,-168C76,-184 44,-184 12,-172Z','M12,-178C-6,-222 -44,-240 -74,-226C-42,-220 -14,-202 10,-174Z','M12,-178C30,-222 68,-240 98,-226C66,-220 38,-202 14,-174Z','M12,-176C-16,-172 -38,-150 -42,-116C-28,-142 -8,-158 14,-168Z','M12,-176C40,-172 62,-150 66,-116C52,-142 32,-158 10,-168Z')
    return T(x,y,pa('M-9,0C-5,-60 -3,-120 5,-176h14C12,-120 11,-60 14,0Z',F('kh' if m=='k' else 'wd'))+s.bob(''.join(pa(d,F(m)) for d in lv),2.4,3.1,(12,-172)),0,k)
def bld(s,x,y,w,h,cols,rows,m='k',on=None,sd=26,ww=None,win='#4E5F7F',glow=False,top=True): # front face plus a side; y = ground
    F=s.f; g=pa(f'M{x+w},{y-h}l{sd},{-sd*.55:.0f}V{y-sd*.3:.0f}L{x+w},{y}Z',F('kd' if m=='k' else 'wd'))+pa(f'M{x},{y-h}l{sd},{-sd*.55:.0f}H{x+w+sd}L{x+w},{y-h}Z','#687A96' if m=='k' else WH)+rr(x,y-h,w,h,0,F(m))
    cw=w/(cols+.6); ch=(h-20)/(rows+.5); a,b=cw*.56,ch*.56; o=[]
    for r in range(rows):
        for c in range(cols): o.append((x+cw*(.3+c)+cw*.22,y-h+18+ch*r,a,b))
    return g,o
def suit3(s,m,label): # wheels on 0,0
    F=s.f; g=rr(-46,-344,14,110,6,F('s'))+rr(32,-344,14,110,6,F('s'))+rr(-52,-356,104,26,13,F('kh'))
    g+=ci(-62,-13,15,F('bk'))+ci(62,-13,15,F('bk'))+s.fx('sh',rr(-100,-256,200,236,30,F(m)))+''.join(rr(x,-246,9,216,4.5,'#090A25',' opacity=".22"')+rr(x+9,-246,3,216,1.5,WH,' opacity=".45"') for x in(-66,-28,18,56))+gloss(s,-100,-256,200,236,24,.4)
    return g+s.fx('s2',rr(-84,-168,168,62,14,F('w')))+tx(0,-125,label,40,K,UI,800,'middle')
def house3(s,k=1,m='w',d='a'): # ground line at y=0, 230 wide
    F=s.f; dk=m=='k'; g=pa('M108,-196l30,-16V-10L108,0Z',F('kd') if dk else F('wd'))+rr(-108,-196,216,196,0,F(m))+pa('M-120,-196l30,-18H150L120,-196Z','#687A96' if dk else WH)+rr(-120,-202,240,18,4,F('k' if not dk else 'c'))
    g+=pa(archp(-28,-92,56,92),F(d))+ci(16,-42,4,WH); return g
def pen3(s): # tip at 0,0, body up
    F=s.f; return pa('M0,0L-15,-54H15Z',F('s'))+li('M0,-6V-38',K,3)+rr(-17,-92,34,42,8,F('kh'))+rr(-20,-250,40,164,12,F('ah'))+rr(-20,-176,40,12,0,F('s'))+rr(-19,-330,38,86,16,F('ah'))+rr(8,-318,8,96,4,F('s'))+rr(-12,-236,6,140,3,'#D1F1FE',' opacity=".7"')
def pencil3(s): 
    F=s.f; return pa('M0,0L-18,-50H18Z',F('wh'))+pa('M0,0L-6.5,-18H6.5Z',K)+rr(-18,-246,36,200,3,F('ah'))+rr(-6,-246,12,200,0,'#87DDFE',' opacity=".6"')+rr(-18,-272,36,28,3,F('s'))+rr(-17,-304,34,36,11,F('wh'))
def crescent(x1,y1,r1,x2,y2,r2):
    d=math.hypot(x2-x1,y2-y1); a=(r1*r1-r2*r2+d*d)/(2*d); h=math.sqrt(r1*r1-a*a); mx,my=x1+a*(x2-x1)/d,y1+a*(y2-y1)/d; ux,uy=(y2-y1)/d*h,-(x2-x1)/d*h
    return f'M{mx+ux:.1f},{my+uy:.1f}A{r1},{r1} 0 1 0 {mx-ux:.1f},{my-uy:.1f}A{r2},{r2} 0 0 1 {mx+ux:.1f},{my+uy:.1f}Z'
def follow(d,a,dur,steps=24,ease=None,turn=True): # [(time, x, y, angle)] along a path at constant speed or eased
    P,L=ppts(d); o=[]
    for i in range(steps+1):
        f=i/steps; f=ease(f) if ease else f; j=next((q for q,l in enumerate(L) if l>=f),len(L)-1); A,B=P[max(0,j-1)],P[min(len(P)-1,j+1)]
        o.append((round(a+dur*i/steps,2),round(P[j][0],1),round(P[j][1],1),round(math.degrees(math.atan2(B[1]-A[1],B[0]-A[0])),1)))
    return o
def wavy(s,g,sec=2,dx=120): return s.g(g,s.an([(0,'transform:none'),(100,f'transform:translateX({-dx}px)')],'',sec))
def hand3(s): # open hand, wrist at 0,0
    F=s.f; return ''.join(rr(-37+i*20,-112+abs(i-1.4)*7,18,64,9,F('sk')) for i in range(4))+T(34,-34,rr(-8,-48,18,58,9,F('sk')),40)+f'<ellipse cx="0" cy="-34" rx="40" ry="42" fill="{F("sk")}"></ellipse>'
