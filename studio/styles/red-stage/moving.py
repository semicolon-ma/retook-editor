"""Red Stage: the 54 MOVING GRAPHICS of move(): startup wins and losses, the tools (PostHog, Expo, OneSignal, Sentry), AI and tech news, CTO stories.
The list with what each is for: STYLE.md.
Each is drawn in 1080 x 720 with its own clock in seconds. m(name, tone, end, say, sounds, flip, rest)(drawing):
  end = the second the last part has landed; say = {second: what happens then}, the moments that times= ties to spoken words; sounds = "family@second:dB";
  flip = it runs in the reading direction, so an English video gets it mirrored (words, icons and logos stay readable); rest = seconds where the clock may wait for a late word.
K(frames, ...) moves a part: frames = [(second, css, ease), ...] with opacity / transform / stroke-dashoffset. A part with cyc= repeats, slowly, and comes to rest with the story (n= says how many times).
How they move: one new thing a second, about a third of the scene nothing moves. A part fades in where it stands or from a few pixels away; only the one that carries the story travels
(the car, the plane, the person), and it lands softly. Nothing shakes, nothing springs back. In a longer scene the story takes about 75 % of the time (Clock), the rest is rest.
Black, white, greys, red for the one thing to look at, green only for what is right. The logos keep their own colours. Never blue."""
import bisect, math, random as _r, re
import drawings as DW
from drawings import C, E, G, GRN, L, P, PG, R, bars, bust, face, iso, line, panel, pol, rot, seg

S, _A, _W = {}, [], {'words':{}, 'old':[], 'wd':None, 'flip':False}
EASE=['out','back','in','io','lin','hold']


# ---- words: a new word takes the place of the old one and is made to fit there
def up(x,*b): return G(*b,transform=f'translate({2*x:g} 0) scale(-1 1)') if _W['flip'] else ''.join(b)      # readable again inside a mirrored drawing, around x
def _new(s,size,room,wide=1.12):
    """the word that stands here now, its size, and the width of the old and the new one"""
    if s not in _W['old']: _W['old'].append(s)
    n=_W['words'].get(s,s)
    if n==s: return s,size,0,0
    a,b=_W['wd'](s)*size/100,_W['wd'](n)*size/100; k=min(1,max(a*wide,room)/max(1,b)); return n,size*k,a,b*k
def T(x,y,s,size,fill='#fff',room=0,**k):
    """room = the width this word may take when it is changed (default: a little more than the old one)"""
    if k.get('f'): _W['old'].append(s); n,z=_W['words'].get(s,s),size      # code and digits keep their size
    else: n,z,_,_=_new(s,size,room)
    return up(x,DW.T(x,y,n,round(z,1),fill,**k))
def pill(x,y,s,size,fill='url(#r)',col='#fff',glow='url(#gr)',room=0):
    n,z,a,b=_new(s,size,room,1.3); h=size*1.72; w=(b if b else DW.TW(s,size))+size*1.4
    return G(R(x-w/2,y-h/2,w,h,h*.26,fill,filter=glow),R(x-w/2+2,y-h/2+2,w-4,h*.45,h*.26-2,'url(#gl)'),up(x,DW.T(x,y,n,round(z,1),col)))
def ic(n,x,y,s,*a): return up(x,DW.ic(n,x,y,s,*a))


# ---- movement: every part writes down its frames; redstage.py plays them
def K(fr,*b,o=(0,0),cyc=None,start=0,clock=False,n=None,**k):
    """a part that moves. o = the point it turns or grows from; cyc = it repeats every cyc seconds, from `start` on (clock: together with the spoken words, else freely); it stops at the end of a round: after n of them, or when the story is over"""
    _A.append((fr,o,cyc,start,clock,n)); return f'<g id="§{len(_A)-1}"{DW.at(k)}>'+''.join(b)+'</g>'
def KE(fr,el,o=(0,0)): _A.append((fr,o,None,0,False,None)); return re.sub(r'^<(\w+) ',lambda m_:f'<{m_[1]} id="§{len(_A)-1}" ',el,count=1)
E1='opacity:1;transform:none'
def pop(t,*b,o=(540,360),d=.3,s=.94): return K([(t,f'opacity:0;transform:scale({s})','out'),(t+d,E1)],*b,o=o)
def frm(t,css,*b,d=.4,e='out',o=(0,0)): return K([(t,'opacity:0;transform:'+css,e),(t+d,E1)],*b,o=o)
def drop(t,*b,y=-40,d=.36): return frm(t,f'translate(0px,{y}px)',*b,d=d)
def slide(t,*b,x=44,d=.36): return frm(t,f'translate({x}px,0px)',*b,d=d)
def fade(t,*b,d=.28): return K([(t,'opacity:0'),(t+d,'opacity:1')],*b)
def go(t,css,*b,d=.6,e='io',o=(0,0)): return K([(t,'transform:'+css,e),(t+d,'transform:none')],*b,o=o)      # there from the start, moves to its place
def dr(t,dd,c='#fff',w=6,d=.6,e='io',**k):      # a line that draws itself
    a='stroke-dashoffset:'; return KE([(t,a+'1.02;opacity:0','hold'),(t+.02,a+'1.02;opacity:1',e),(t+d,a+'0;opacity:1')],L(dd,c,w,pathLength=1,stroke_dasharray='1 1.2',**k))
def osc(per,a,b,*x,o=(0,0),n=None): return K([(0,a,'io'),(per/2,b,'io'),(per,a)],*x,o=o,cyc=per,n=n)      # slowly there and back, for as long as the story runs
def clip(i,shape): return f'<clipPath id="{i}">{shape}</clipPath>'


def _css(c):
    d=dict(q.split(':',1) for q in c.split(';') if q); out={}
    if 'opacity' in d: out['op']=[float(d['opacity'])]
    if 'stroke-dashoffset' in d: out['ds']=[float(d['stroke-dashoffset'])]
    if 'transform' in d:
        v=[0,0,0,0,1,1]
        for f,a in re.findall(r'(\w+)\(([^)]*)\)',d['transform']):
            a=[float(re.sub('px|deg','',q)) for q in a.split(',')]
            if f=='translate': v[0:2]=a
            elif f=='rotate': v[2]=a[0]
            elif f=='skewY': v[3]=a[0]
            elif f=='scaleX': v[4]=a[0]
            elif f=='scaleY': v[5]=a[0]
            else: v[4:6]=a*2 if len(a)==1 else a
        out['tf']=v
    return out


class Clock:
    """from the drawing's own seconds to the seconds of the scene. fixed = [(own second, scene second)] of the moments that are said; between two of them the time runs evenly, or waits at a rest point.
    After the last one it takes its time: up to 1.7 times slower than drawn, so that the story fills about 75 % of the scene and the rest is rest; faster only when the scene is too short for what is left"""
    def __init__(self,fixed,end,room,rest=()):
        ks=[(0.0,0.0)]
        for a,b in fixed:
            p,q=ks[-1]; b=max(b,q+.34*(a-p)); r=[x for x in rest if p<=x<a]
            if r and b-q>1.25*(a-p): x=r[0]; ks+=[(x,q+x-p),(x+1e-6,b-(a-x))]
            ks.append((a,b))
        p,q=ks[-1]; soft=(.8*(room+.3)-q)/(end-p) if end>p else 1; self.speed=1/max(.3,min(1.7,soft) if soft>1 else min(1,(room-q)/(end-p))) if end>p else 1; ks+=[(max(end,p+1e-6),q+(max(end,p+1e-6)-p)/self.speed)]; self.k=ks; self.end=ks[-1][1]
    def __call__(self,t):
        i=min(max(1,bisect.bisect_left(self.k,(t,-1))),len(self.k)-1); (a,b),(c,d)=self.k[i-1:i+1]
        return d+t-c if t>c else b+(t-a)*(d-b)/max(1e-9,c-a)


def _run(fr,ck):
    """frame times on the clock. A short movement (up to .9 s) starts on the clock and keeps about its own speed (at most 1.35 times slower); a long journey follows the clock all the way"""
    ts=[f[0] for f in fr]; out,i=[],0
    while i<len(ts):
        j=i
        while j+1<len(ts) and fr[j+1][2]!=fr[j][2]: j+=1
        s,e=ts[i],ts[j]; a=ck(s); f=min(1.35,(ck(e)-a)/(e-s)) if e>s else 1
        out+=[a+(t-s)*f for t in ts[i:j+1]] if e-s<=.9 else [ck(t) for t in ts[i:j+1]]; i=j+1
    for n in range(1,len(out)): out[n]=max(out[n],out[n-1])
    return out


def parts(ck,length):
    """what the page's player gets for the drawing drawn last: [cycle, start, turning point, turn before shift, opacity, transform, line, rounds], times in the scene's seconds"""
    P_=[]
    for fr,o,cyc,start,clock,n in _A:
        st=ck(start) if start else 0; n=n or (max(1,math.ceil((ck.end-st)/cyc-.35),math.floor((.72*length-st)/cyc)) if cyc else 0)      # a loop ends with the story, always on a full round
        if cyc and clock: fr=[(t+i*cyc,c,*e) for i in range(n) for t,c,*e in fr]; cyc=None
        tr={}
        for t,c,*e in fr:
            for q,v in _css(c).items(): tr.setdefault(q,[]).append([t,EASE.index(e[0] if e else 'lin'),v])
        for q,f in tr.items():
            if not cyc:
                for x,t in zip(f,_run(f,ck)): x[0]=t
            tr[q]=[[round(t,3),e,[round(z,3) for z in v]] for t,e,v in f]
        P_.append([cyc or 0,round(st,3),[round(z,1) for z in o],int(bool(re.search(r'rotate\([^)]*\) translate',fr[0][1]+fr[-1][1]+fr[1][1]))),*(tr.get(q,0) for q in('op','tf','ds')),n if cyc else 0])
    return P_


PLAYER=r"""const blE=[[.215,.61,.355,1],[.2,.75,.3,1],[.55,.06,.68,.19],[.65,0,.35,1]].map(([a,b,c,d])=>p=>{let l=0,h=1,u=p;for(let i=0;i<24;i++){u=(l+h)/2;if(3*(1-u)*(1-u)*u*a+3*(1-u)*u*u*c+u*u*u<p)l=u;else h=u}return 3*(1-u)*(1-u)*u*b+3*(1-u)*u*u*d+u*u*u}).concat([p=>p,p=>0]);
  const blAt=(F,q)=>{let k=0;while(k<F.length-1&&q>=F[k+1][0])k++;const a=F[k],b=F[k+1];if(!b||q<=a[0])return a[2];const p=blE[a[1]]((q-a[0])/(b[0]-a[0]));return a[2].map((v,i)=>v+(b[2][i]-v)*p)};
  const blR=(t,c,n)=>{let u=t/c;const h=Math.min(.5,.5/c),a=n-h;if(u>a){const s=Math.min(1,(u-a)/(2*h));u=a+h*(2*s-s*s)}return u>=n-1e-6?c:(u%1)*c};      // a loop runs n rounds, slows down in the last half second and stands still
  function blMove(id,t0,d,P){const el=P.map((_,i)=>document.getElementById(id+"m"+i)),o={u:0},f=v=>+v.toFixed(3);
    const paint=()=>{const t=o.u*d;P.forEach(([cyc,st,[x,y],rf,op,tf,ds,n],i)=>{const e=el[i],q=cyc?(t<st?0:blR(t-st,cyc,n)):t;
      if(op)e.style.opacity=f(Math.min(1,Math.max(0,blAt(op,q)[0])));if(ds)e.style.strokeDashoffset=f(blAt(ds,q)[0]);
      if(tf){const v=blAt(tf,q).map(f),m=`translate(${v[0]} ${v[1]})`,r=`rotate(${v[2]})`;e.setAttribute("transform",`translate(${x} ${y}) ${rf?r+" "+m:m+" "+r} skewY(${v[3]}) scale(${v[4]} ${v[5]}) translate(${-x} ${-y})`)}})};
    tl.fromTo(o,{u:0},{u:1,duration:d,ease:"none",onUpdate:paint,immediateRender:false},t0);paint()}"""      # the page's player: it sets every part for the time asked, so any frame can be drawn on its own


def draw(name,words=None,wd=None,flip=False):
    """the drawing as SVG (its moving parts are called §0, §1 ...) and the words that stand in it"""
    _A.clear(); _W.update(words=words or {},old=[],wd=wd,flip=flip); b=''.join(S[name]['draw']()); return (f'<g transform="translate(1080 0) scale(-1 1)">{b}</g>' if flip else b),list(dict.fromkeys(_W['old']))
def m(n,tone,end,say,sounds='',flip=False,rest=()): return lambda f: S.__setitem__(n,dict(draw=f,tone=tone,end=end,say=say,flip=flip,rest=rest,sounds=[(a,float(b),float(c or 0)) for a,b,c in re.findall(r'([\w-]+)@([\d.]+)(?::(-?[\d.]+))?',sounds)]))


# ---- shapes several of them share
ball=lambda x,y,r,f='url(#ball)',g='url(#s2)': G(C(x,y,r,f),E(x-r*.25,y-r*.5,r*.42,r*.2,'#fff',opacity='.35'),filter=g)
ok=lambda x,y,r: up(x,C(x,y,r,'url(#ballg)',filter='url(#s2)'),L(f'M{x-r*.42:.1f},{y+r*.04:.1f}L{x-r*.1:.1f},{y+r*.36:.1f}L{x+r*.46:.1f},{y-r*.32:.1f}','#fff',r*.24))
floor=lambda y,x0=60,x1=1020: R(x0,y,x1-x0,8,4,'#4b4b54')
cur=lambda x,y,s=1: G(P('M0,0V62L16,48L27,74L40,68L29,43H50Z','#fff',stroke='#17171a',stroke_width=5,stroke_linejoin='round'),transform=f'translate({x} {y}) scale({s})',filter='url(#s2)')
def phone(x,y,w,h,*b,f='#0f0f11',andr=False): return G(R(x-w/2,y-h/2,w,h,w*.17,'url(#k)',stroke='#8a8a96',stroke_width=4,filter='url(#s2)'),R(x-w/2+9,y-h/2+9,w-18,h-18,w*.13,f),C(x,y-h/2+26,6,'#2a2a30') if andr else R(x-w*.15,y-h/2+18,w*.3,14,7,'#050505'),*b)
# the logos of the tools: (width, height, path), the tile's colour and the logo's colour
LOGO={'posthog': (52, 28, 'm50.02 23.34-.34-.04c-1-.13-1.95-.6-2.66-1.33L35.58 10.11a.5.5 0 0 0-.86.35V27.5c0 .28.22.5.5.5H49c1.48 0 2.67-1.2 2.67-2.67v-.1a1.9 1.9 0 0 0-1.66-1.9m-10.81.2a1.78 1.78 0 1 1 0-3.56 1.78 1.78 0 0 1 0 3.57M0 25.41A2.6 2.6 0 0 0 2.59 28h5.22a.5.5 0 0 0 .37-.84L.87 19.13a.5.5 0 0 0-.87.34zm18.81 1.74a.5.5 0 0 1-.36.85h-7.09a.5.5 0 0 1-.37-.17L8.94 25.5.13 15.82A.5.5 0 0 1 0 15.5V8.75a.5.5 0 0 1 .86-.34zM0 2.68C0 .28 2.92-.91 4.59.82l25.6 26.33a.5.5 0 0 1-.36.85h-7.76a.5.5 0 0 1-.37-.17l-2.1-2.33L.28 5.3A1 1 0 0 1 0 4.6zm10.74 0c0-2.4 2.92-3.59 4.59-1.87L32.5 18.48l.5.51v7.3a.5.5 0 0 1-.86.35l-1.12-1.14L11.3 5.23a2 2 0 0 1-.57-1.4zM33 7.46v7.8a.5.5 0 0 1-.85.36l-9.61-9.89a2 2 0 0 1-.57-1.4V2.69c0-2.4 2.92-3.59 4.59-1.86z'), 'sentry': (50.1, 44, 'M29,2.26a4.67,4.67,0,0,0-8,0L14.42,13.53A32.21,32.21,0,0,1,32.17,40.19H27.55A27.68,27.68,0,0,0,12.09,17.47L6,28a15.92,15.92,0,0,1,9.23,12.17H4.62A.76.76,0,0,1,4,39.06l2.94-5a10.74,10.74,0,0,0-3.36-1.9l-2.91,5a4.54,4.54,0,0,0,1.69,6.24A4.66,4.66,0,0,0,4.62,44H19.15a19.4,19.4,0,0,0-8-17.31l2.31-4A23.87,23.87,0,0,1,23.76,44H36.07a35.88,35.88,0,0,0-16.41-31.8l4.67-8a.77.77,0,0,1,1.05-.27c.53.29,20.29,34.77,20.66,35.17a.76.76,0,0,1-.68,1.13H40.6q.09,1.91,0,3.81h4.78A4.59,4.59,0,0,0,50,39.43a4.49,4.49,0,0,0-.62-2.28Z'), 'expo': (25, 22.2, 'M11.891,8.269C12.08,7.993 12.287,7.957 12.455,7.957C12.623,7.957 12.903,7.993 13.092,8.269C14.582,10.3 17.042,14.345 18.857,17.328C20.041,19.274 20.95,20.769 21.136,20.959C21.837,21.673 22.797,21.228 23.355,20.418C23.904,19.621 24.056,19.061 24.056,18.464C24.056,18.057 16.098,3.378 15.297,2.156C14.526,0.98 14.275,0.684 12.956,0.684H11.969C10.654,0.684 10.464,0.98 9.693,2.156C8.892,3.378 0.934,18.057 0.934,18.464C0.934,19.061 1.086,19.621 1.636,20.418C2.194,21.228 3.154,21.673 3.854,20.959C4.04,20.769 4.95,19.274 6.133,17.328C7.948,14.345 10.4,10.3 11.891,8.269Z')}
BG={'posthog':('#1D1F27','#fff'),'sentry':('#362D59','#fff'),'expo':('#ffffff','#000'),'onesignal':('#E54B4D','#fff')}; NM={'posthog':'PostHog','sentry':'Sentry','expo':'Expo','onesignal':'OneSignal'}
def mark(n,x,y,s,c='#fff'):
    if n=='onesignal': return up(x,G(f'<circle cx="16" cy="16" r="9" fill="none" stroke="{c}" stroke-width="2.6" stroke-dasharray="44 13" transform="rotate(-40 16 16)"/>',P('M14.4 12.6h2.8v7.8h-2.1v-5.9h-1.3z',c),transform=f'translate({x-s*.72:.1f} {y-s*.72:.1f}) scale({s*1.44/32:.3f})'))
    w,h,d=LOGO[n]; k=s/max(w,h*1.15); return up(x,G(P(d,c),transform=f'translate({x-w*k/2:.1f} {y-h*k/2:.1f}) scale({k:.3f})'))
def tile(n,x,y,s,fl='url(#s2)'): b,c=BG[n]; return G(R(x-s/2,y-s/2,s,s,s*.24,b,stroke='rgba(255,255,255,.28)',stroke_width=max(2,s*.018),filter=fl),mark(n,x,y,s*.62,c))


# ======== startup wins and losses
def bill(x,y,w,h): return G(R(x,y,w,h,18,'url(#w)'),R(x+16,y+16,w-32,h-32,10,'none',stroke='#9d9da9',stroke_width=4),C(x+w/2,y+h/2,h*.27,'none',stroke='#8a8a96',stroke_width=6),T(x+w/2,y+h/2,'$',h*.36,'#3a3a41'),C(x+64,y+h/2,13,'#9d9da9'),C(x+w-64,y+h/2,13,'#9d9da9'))
rocket=lambda: G(osc(.8,'transform:scaleY(1)','transform:scaleY(.9)',P('M-46,118C-64,190 -22,236 0,320C22,236 64,190 46,118Z','#FF3038',filter='url(#gr)'),P('M-22,118C-30,166 -10,192 0,238C10,192 30,166 22,118Z','#fff'),o=(0,118)),
 P('M-80,20L-152,112V152L-80,112Z','url(#r)'),P('M80,20L152,112V152L80,112Z','url(#r)'),R(-44,106,88,22,6,'#3a3a41'),P('M0,-214C70,-152 84,-60 84,20V112H-84V20C-84,-60 -70,-152 0,-214Z','url(#w)'),P('M0,-214C70,-152 84,-60 84,20V112H34V10C34,-80 24,-160 0,-214Z','#000',opacity='.13'),P('M0,-214C36,-182 58,-142 70,-100H-70C-58,-142 -36,-182 0,-214Z','url(#r)'),C(0,-14,40,'#17171a',stroke='#8a8a96',stroke_width=10),P('M-22,-26A26,26 0 0 1 4,-40','none',stroke='#fff',stroke_width=6,stroke_linecap='round',opacity='.7'),transform='translate(540 270)')
puff=lambda x,y,r,t,c='#d6d6de': K([(t,'opacity:0;transform:scale(.8)','out'),(t+.8,'opacity:1;transform:none')],C(x,y,r,c),o=(540,650))
m('startup-rocket','r',2.4,{.35:'it lifts off'},'whoosh-big@.35')(lambda: (L('M790,664V210M880,664V210'+''.join(f'M790,{y}L880,{y-76}M880,{y}L790,{y-76}' for y in range(664,280,-76))+'M790,210H880','#44444c',9),L('M790,250H700M790,420H700','#6a6a74',10),floor(664),
 clip('sky',R(-80,-200,1240,866,0,'#fff')),G(go(.35,'translate(0px,150px)',rocket(),d=2),puff(380,640,58,.5,'#8a8a96'),puff(700,640,58,.55,'#8a8a96'),puff(450,646,66,.42),puff(630,646,66,.46),puff(290,656,40,.7,'#5a5a62'),puff(790,656,40,.72,'#5a5a62'),puff(540,660,60,.38,'#fff'),clip_path='url(#sky)')))
m('startup-iceberg','n',3.2,{.7:'the red part rises',1.5:'first word',2.2:'second word',2.9:'third word'},'whoosh-soft@.7 pop@1.5 pop@2.2 pop@2.9')(lambda: (G(PG([(420,236),(486,150),(536,52),(604,118),(676,236)],'url(#w)',filter='url(#gw)'),PG([(536,52),(604,118),(676,236),(566,236)],'#c3c3ce'),
  go(.7,'translate(0px,-40px)',fade(.7,PG([(404,252),(692,252),(836,372),(772,548),(560,686),(380,604),(262,410)],'url(#rd)',stroke='#FF3038',stroke_width=4,filter='url(#gr)'),PG([(560,252),(692,252),(836,372),(772,548),(560,686),(610,460)],'#000',opacity='.22'),d=.5),d=.8,e='out')),
 L('M-80,244C-40,232 0,232 40,244C130,226 210,262 300,244S390,238 404,244M692,244C760,230 850,262 930,244S1010,236 1040,244S1120,250 1160,240','#fff',6),T(870,140,'النجاح',62,room=270),L((lambda b: f'M{870-b/2-14 if b else 756:.0f},146L690,156')(_new('النجاح',62,270)[3]),'#8a8a96',5),pop(1.5,T(548,336,'الفشل',78,room=380),o=(548,336)),pop(2.2,T(548,446,'الأخطاء',64,'#ffd0d2',room=360),o=(548,446)),pop(2.9,T(556,546,'السهر',56,'#ff9ea2',room=270),o=(556,546))))
plane=lambda: G(P('M-150,10C-160,-24 -110,-46 -60,-46H120L168,-112H206L186,-30C196,-14 190,14 160,18L-90,26C-124,26 -146,24 -150,10Z','url(#w)'),P('M168,-112H206L186,-30L122,-44Z','url(#r)'),P('M10,4H78L142,84H100Z','#9d9da9'),*[C(-70+i*36,-16,8,'#3a3a41') for i in range(5)],P('M-128,-22C-116,-34 -100,-38 -88,-38V-16H-130Z','#3a3a41'))
sign=lambda x,n,f,t=0: G(L(f'M{x},560V500','#6a6a74',10),R(x-46,412,92,92,18,'url(#k)',stroke='#5a5a62',stroke_width=3),fade(t,R(x-46,412,92,92,18,f,filter='url(#s2)')),T(x,458,n,58))
m('startup-runway','r',3.0,{.2:'it rolls',1.85:'it takes off',2.7:'the question'},'whoosh-soft@.2 tick@.5 tick@1.1 tick@1.5 whoosh-big@1.8 pop@2.7',flip=True)(lambda: (P('M300,560H1170V730H360C340,680 350,640 326,610Z','url(#kd)',stroke='#4b4b54',stroke_width=4),R(300,556,870,14,4,'#8a8a96'),*[R(x,590,70,10,5,'#4b4b54') for x in range(420,1170,130)],sign(930,'3','url(#k)',.5),sign(690,'2','url(#k)',1.1),sign(450,'1','url(#r)',1.5),
 L('M300,600V716','#FF3038',6,stroke_dasharray='4 20'),K([(.2,'transform:translate(480px,252px) rotate(-13deg)','in'),(1.5,'transform:translate(190px,252px) rotate(-13deg)','lin'),(1.85,'transform:translate(92px,196px) rotate(-6deg)','out'),(2.7,'transform:none')],G(plane(),transform='translate(230 238) rotate(13)'),o=(230,238)),pop(2.7,T(800,250,'شحال باقي؟',74,room=440),o=(800,250))))
def flame(x,y,s,p): return osc(1.9*p,'transform:scale(1,1)','transform:scale(.95,1.07)',P(f'M{x},{y}C{x-40*s},{y-30*s} {x-18*s},{y-70*s} {x+4*s},{y-116*s}C{x+14*s},{y-70*s} {x+44*s},{y-40*s} {x},{y}Z','#FF3038',filter='url(#gr)'),P(f'M{x},{y}C{x-18*s},{y-14*s} {x-8*s},{y-34*s} {x+2*s},{y-60*s}C{x+8*s},{y-34*s} {x+20*s},{y-18*s} {x},{y}Z','#fff'),o=(x,y))
def _burn():
    _r.seed(5); jag=[(330+_r.uniform(-26,26),60+i*40) for i in range(16)]
    return (clip('nb',KE([(.2,'transform:translate(-190px,0px)','out'),(3.6,'transform:none')],PG(jag+[(1200,660),(1200,60)],'#fff'))),rot(540,380,-7,G(G(bill(-370,-170,740,340),transform='translate(540 380)'),clip_path='url(#nb)',transform='translate(-540 -380)')),
 K([(.2,'transform:translate(-190px,23px)','out'),(3.6,'transform:none')],L(line([(a-4,b+18) for a,b in jag[4:14]]),'#17171a',26),L(line([(a+8,b+18) for a,b in jag[4:14]]),'#FF5A3C',8),flame(318,574,1.5,.5),flame(262,520,1.1,.6),flame(306,470,2.0,.42),flame(252,410,1.3,.56),flame(320,372,1.9,.46),flame(270,300,1.5,.52),flame(338,250,1.6,.4)),
 *[K([(0,'opacity:0;transform:translate(0px,0px)'),(.3,'opacity:1;transform:translate(6px,-30px)'),(2.4+i*.4,f'opacity:0;transform:translate({-30+i*16}px,-190px)')],C(250+i*34,250-i%3*30,7-i%3,'#FF7A50' if i%2 else '#8a8a96'),cyc=2.4+i*.4,n=1) for i in(1,4)])
m('startup-burn','r',3.6,{.2:'it starts to burn'},'whoosh-soft@.2')(_burn)
_zz='M350,120'+''.join(f'L{350+19*(i+1)},{120-(16 if i%2==0 else 0)}' for i in range(20))+'V600H350Z'
m('startup-first-sale','g',2.6,{.2:'the receipt prints',2.0:'paid'},'typing@.2 money@2.2',flip=True)(lambda: (clip('pp',R(300,40,480,488,0,'#fff')),G(K([(.2,'transform:translate(0px,430px)','io'),(1.0,'transform:translate(0px,200px)','hold'),(1.4,'transform:translate(0px,200px)','io'),(2.2,'transform:none')],P(_zz,'url(#w)'),T(540,190,'أول كليان',74,'#17171a',room=320),bars(690,262,[150,190],14,40,'#b4b4bc'),bars(390,262,[60,46],14,40,'#8a8a96',False),L('M388,352H692','#8a8a96',4,stroke_dasharray='10 10'),fade(2.2,R(388,380,304,108,18,'url(#g)'),T(596,434,'تخلص',60,room=170),up(453,L('M424,434L444,456L482,410','#fff',12)))),clip_path='url(#pp)'),
 R(230,508,620,34,17,'#0b0b0c',stroke='#5a5a62',stroke_width=4),P('M210,526H870L900,664A20,20 0 0 1 880,684H200A20,20 0 0 1 180,664Z','url(#k)',stroke='url(#ed)',stroke_width=2.5,filter='url(#sh)'),osc(1.6,'opacity:1','opacity:.4',C(262,604,13,GRN,filter='url(#gg)')),bars(330,590,[130,90],12,30,'#4b4b54',False),R(700,584,130,48,14,'#2a2a30')))
def _domino():
    H,W,sp=250,46,112      # height and width of a piece, the space between two
    def lean(nx):      # how far a piece leans when it rests on the next one
        lo,hi=0,math.radians(80); f=lambda a:(lambda px,py,qx,qy: (px-qx)*math.cos(nx)+(py-qy)*math.sin(nx))(-H*math.sin(a),H*math.cos(a),-sp+W*math.cos(nx),W*math.sin(nx))
        for _ in range(50): mid=(lo+hi)/2; lo,hi=(mid,hi) if f(mid)>0 else (lo,mid)
        return lo
    an=[0]
    for i in range(6): an.append(lean(an[-1]))
    an=[math.degrees(a) for a in an][::-1]; dm=[]
    for i,a in enumerate(an):
        x=800-i*sp; last=i==6; f='url(#g)' if last else 'url(#r)' if i==0 else 'url(#w)'; c='#fff' if i==0 else '#3a3a41'; t=.5+i*.34
        b=G(R(x,600-H,W,H,9,f,filter='url(#gg)' if last else 'url(#s2)'),*([] if last else [L(f'M{x+10},{600-H/2}H{x+W-10}','#fff' if i==0 else '#9d9da9',4),C(x+W/2,600-H*.75,7,c),C(x+W/2,600-H*.25,7,c)]))
        dm.append(b if last else G(K([(t,'transform:rotate(%.1fdeg)'%a,'io'),(t+.44,'transform:rotate(%.1fdeg)'%(a-an[5]),'lin'),(2.72,'transform:none')],b,o=(x,600)),transform=f'rotate({-a:.1f} {x} 600)'))
    return (*dm,R(60,600,960,16,8,'#4b4b54'),pop(2.85,ok(800-6*sp+23,280,44),o=(151,280)),K([(.1,'transform:translate(48px,0px)','io'),(.6,'transform:none')],P('M872,400L950,356V384H980V416H950V444Z','#fff')))
m('startup-domino','r',3.15,{.5:'the first one falls',2.85:'the last one holds'},'click@.9 click@1.6 impact@2.6:-4 success@2.9',flip=True,rest=(0,2.75))(_domino)
m('startup-bucket','r',3.6,{.05:'they come in',1.9:'they leak out'},'whoosh-soft@.1 whoosh-soft@1.9')(lambda: (L('M330,250C350,90 730,90 750,250','#8a8a96',14),E(540,250,214,44,'#0b0b0c',stroke='#8a8a96',stroke_width=8),*[K([(.05+i*.3,'opacity:0;transform:translate(0px,-110px)','io'),(.05+i*.3+.55,'opacity:1;transform:none')],bust(400+i*70,214+abs(2-i)*-6,58,'#fff' if i%2 else '#d6d6de')) for i in range(5)],
 P('M326,250C330,306 750,306 754,250L696,626C694,652 386,652 384,626Z','url(#kh)',filter='url(#sh)'),P('M336,318C380,350 700,350 744,318','none',stroke='rgba(255,255,255,.28)',stroke_width=6),
 *[G(C(x,y,17,'#050505',stroke='#8a8a96',stroke_width=5),K([(1.9+n*.5,'opacity:0;transform:translate(%dpx,%dpx) scale(.7)'%(-dx*.8,-dy),'out'),(2.2+n*.5,'opacity:1;transform:translate(%dpx,%dpx) scale(.85)'%(-dx*.4,-dy*.85),'io'),(2.75+n*.5,'opacity:1;transform:none')],bust(x+dx,y+dy,52,'url(#r)'),o=(x+dx,y+dy))) for n,(x,y,dx,dy) in enumerate([(372,452,-130,110),(716,398,140,150),(690,560,110,44)])],R(220,650,640,10,5,'#2a2a30')))
def _pivot():
    rail=lambda p,c,c2: L(line(p),c2,62,cap='butt',stroke_dasharray='14 26')+L(line(p),'#0b0b0c',38,cap='butt')+L(line(p),c,44,cap='butt')+L(line(p),'#0e0e10',30,cap='butt')
    bz=lambda a,b,c,e,n=24:[tuple((1-t)**3*a[k]+3*(1-t)**2*t*b[k]+3*(1-t)*t*t*c[k]+t**3*e[k] for k in(0,1)) for t in[i/n for i in range(n+1)]]
    A=bz((540,740),(540,430),(300,420),(272,110)); B=bz((540,740),(540,430),(790,420),(812,60)); at='opacity:1;transform:translate(-359px,-100px) rotate(-52deg)'
    way=[(0,at,'io'),(.35,at,'in'),(1.0,'opacity:1;transform:translate(-206px,55px) rotate(-62deg)','out'),(1.6,'opacity:1;transform:translate(-127px,232px) rotate(-34deg)','hold'),(1.9,'opacity:1;transform:translate(-127px,232px) rotate(-34deg)','in'),(2.4,'opacity:1;transform:translate(-90px,110px) rotate(-18deg)','out'),(3.1,'opacity:1;transform:none')]
    return (rail(A,'#5a5a62','#2a2a30'),rail(B,GRN,'#1d3a28'),dr(1.0,line(B[6:]),GRN,8,1.6,filter='url(#gg)'),
 G(R(196,84,152,34,8,'url(#r)'),*[PG([(204+i*50,118),(224+i*50,84),(244+i*50,84),(224+i*50,118)],'#fff') for i in range(3)],L('M220,118V160M324,118V160','#6a6a74',10),filter='url(#s2)'),T(170,220,'الفكرة 1',44,'#8a8a96',room=200),dr(.8,'M84,222H256','#FF3038',9,.3),pop(3.0,pill(926,236,'الفكرة 2',46,'url(#g)',glow='url(#gg)'),o=(926,236)),
 K(way,rot(667,418,34,R(-46,-74,92,148,26,'url(#w)',filter='url(#s2)'),R(-30,-54,60,34,10,'#17171a'),R(-30,34,60,14,7,'#E3131B')),o=(667,418)))
m('startup-pivot','g',3.4,{.35:'the cart backs out',1.0:'the new track',3.0:'the new idea'},'rewind@.35 swipe@1.0 whoosh-soft@1.9 success@3.0',rest=(0,))(_pivot)
def _win():
    _r.seed(3); cf=[]
    for i in range(26):
        a=_r.choice([_r.uniform(-196,-118),_r.uniform(-62,16)]); q=_r.uniform(290,500); x,y=540+q*math.cos(math.radians(a)),350+q*math.sin(math.radians(a))*.7
        cf.append(K([(.9+i%3*.12,f'opacity:0;transform:translate({(540-x)*.22:.0f}px,{(330-y)*.22:.0f}px) rotate(-40deg)','out'),(1.75+i%3*.12,E1,'in'),(3.0+i%3*.1,'opacity:0;transform:translate(0px,52px) rotate(24deg)')],R(x-13,y-8,24+i%3*7,16,4,['#E3131B','#fff','#8a8a96'][i%3]),o=(x,y)))
    return (*cf,drop(.25,L('M392,170C270,150 270,340 430,352M688,170C810,150 810,340 650,352','#b4b4bc',26),P('M380,120H700C704,300 660,420 540,436C420,420 376,300 380,120Z','url(#w)',filter='url(#gw)'),P('M600,120H700C704,300 660,420 540,436C610,390 612,240 600,120Z','#000',opacity='.14'),E(540,120,160,24,'#8a8a96'),P('M510,430H570L584,520H496Z','#b4b4bc'),P('M540,186L563,236L617,242L577,279L588,332L540,305L492,332L503,279L463,242L517,236Z','url(#r)')),drop(.05,R(376,516,328,120,20,'url(#k)',stroke='url(#ed)',stroke_width=2.5,filter='url(#sh)'),T(540,576,'ربحنا',72,room=280),y=30),floor(640,240,840))
m('startup-win','r',3.2,{.25:'the cup lands',.9:'the confetti'},'impact@.4:-3 shimmer@.95')(_win)
_cr=[[(0,0),(430,0),(470,420),(520,640),(0,720)],[(430,0),(640,0),(600,330),(470,420)],[(640,0),(1080,0),(1080,720),(700,560),(600,330)],[(470,420),(600,330),(700,560),(720,720),(500,720)]]
_bowl=G(P('M250,250H830C826,470 700,590 540,590S254,470 250,250Z','url(#w)'),P('M640,250H830C826,470 700,590 540,590C640,520 660,380 640,250Z','#000',opacity='.13'),E(540,250,290,46,'#5a5a62'),E(540,256,262,34,'#2a2a30'),P('M450,580H630L650,640H430Z','#c3c3ce'))
m('startup-mended','g',2.8,{.9:'the pieces join',1.7:'the cracks turn green',2.4:'what it taught'},'whoosh-soft@.9 stamp@1.5:-3 swipe@1.75 success@2.4')(lambda: (*[clip(f'c{i}',PG(q,'#fff')) for i,q in enumerate(_cr)],*[go(.9,f'translate({x}px,{y}px) rotate({a}deg)',G(_bowl,clip_path=f'url(#c{i})'),d=.8,o=(540,420)) for i,(x,y,a) in enumerate([(-70,20,-8),(-6,-58,6),(76,14,8),(6,50,-5)])],
 dr(1.7,'M432,262L470,420L520,640',GRN,11,.5,filter='url(#gg)'),dr(1.85,'M632,262L600,330L470,420',GRN,11,.4,filter='url(#gg)'),dr(2.0,'M600,330L700,540',GRN,11,.4,filter='url(#gg)'),pop(2.4,pill(540,130,'تعلمنا',60,'url(#g)',glow='url(#gg)',room=620),o=(540,130)),floor(642,330,750)))
m('startup-back-up','n',3.0,{.5:'the punch',1.2:'it comes back up'},'impact@.6:-3 whoosh-soft@1.25',rest=(0,1.2))(lambda: (K([(.5,'transform:none','io'),(1.2,'transform:rotate(-40deg) translate(-36px,0px)','io'),(2.3,'transform:rotate(6deg)','io'),(3.0,'transform:none')],G(P('M540,150C610,150 636,200 640,250C720,310 750,390 750,470C750,580 660,644 540,644S330,580 330,470C330,390 360,310 440,250C444,200 470,150 540,150Z','url(#w)',filter='url(#sh)'),P('M330,470C330,580 420,644 540,644S750,580 750,470C750,450 748,430 744,410C680,450 400,450 336,410C332,430 330,450 330,470Z','url(#r)'),P('M640,250C720,310 750,390 750,470C750,580 660,644 540,644C680,570 690,380 600,240Z','#000',opacity='.13'),C(504,232,12,'#17171a'),C(576,232,12,'#17171a'),L('M500,272C520,296 560,296 580,272','#17171a',9),ok(540,520,52)),o=(540,560)),floor(648,140,940),
 K([(.05,'transform:translate(120px,0px)','io'),(.8,'transform:translate(-70px,0px)','io'),(1.6,'transform:none')],L('M1170,330H1080L1030,300L990,360L950,300L910,360','#8a8a96',12),P('M900,250C840,240 800,280 802,330C804,390 840,420 900,414Z','url(#r)',filter='url(#gr)'),P('M850,262C826,230 850,206 880,216C900,222 904,246 900,262Z','#B00D14'),R(892,244,34,176,12,'#fff')),fade(2.3,L('M286,250C250,310 236,380 246,440M236,214C190,290 176,380 188,460','#5a5a62',8))))
flap=lambda x,s,f,t0: G(R(x-120,230,240,300,24,'url(#k)',stroke='url(#ed)',stroke_width=3),K([(t0,'transform:scaleY(0)','out'),(t0+.45,'transform:none')],T(x,384,s,250,f,room=210),o=(x,380)),R(x-120,376,240,8,0,'#0b0b0c'),R(x-128,362,14,36,5,'#8a8a96'),R(x+114,362,14,36,5,'#8a8a96'))
m('startup-score','n',1.9,{.4:'the wins',1.4:'the losses'},'click@.5 click@1.5',flip=True)(lambda: (L('M250,0V120M830,0V120','#5a5a62',10),panel(130,110,820,500,36,'url(#kd)'),T(738,174,'ربح',68,GRN,room=300),T(342,174,'خسارة',68,'#FF3038',room=300),flap(738,'3',GRN,.4),flap(342,'2','#FF3038',1.4),C(540,340,13,'#fff'),C(540,420,13,'#fff')))
_canopy=G(P('M270,270C280,90 410,40 540,40S800,90 810,270C780,236 720,236 690,270C650,232 580,232 540,270C500,232 430,232 390,270C360,236 300,236 270,270Z','url(#g)',filter='url(#gg)'),P('M390,270C400,150 470,60 540,40C610,60 680,150 690,270C650,232 580,232 540,270C500,232 430,232 390,270Z','#fff',opacity='.2'),L('M272,272L470,440M390,272L500,440M690,272L580,440M808,272L610,440','#b4b4bc',5))
m('startup-parachute','g',2.4,{.9:'the parachute opens'},'whoosh-soft@.95')(lambda: (K([(0,'transform:translate(0px,-190px)','out'),(2.4,'transform:none')],osc(3.2,'transform:none','transform:rotate(2deg)',K([(.9,'opacity:0;transform:scale(.6,.8)','out'),(1.4,E1)],_canopy,o=(540,440)),R(440,436,200,130,20,'url(#k)',stroke='url(#ed)',stroke_width=3,filter='url(#s2)'),R(440,436,200,24,12,'#5a5a62'),T(540,512,'المشروع',46,room=170),o=(540,60))),*[PG([(x,720),(x+36,640+i%2*18),(x+72,720)],'url(#r)') for i,x in enumerate(range(-72,1152,72),1)]))


# ======== the tools: PostHog, Expo, OneSignal, Sentry
m('tools-box','r',2.7,{.6:'PostHog',1.15:'Expo',1.7:'OneSignal',2.25:'Sentry'},'panel@.1 pop@.6 pop@1.15 pop@1.7 pop@2.25')(lambda: (go(.1,'translate(0px,80px) scale(1,.2)',P('M250,440L300,372H780L830,440Z','url(#rd)',stroke='#8E0A10',stroke_width=4),d=.35,o=(540,440)),*[K([(.6+i*.55,f'opacity:0;transform:translate({(540-x)*.2:.0f}px,{(470-y)*.4:.0f}px) scale(.9)','out'),(1.05+i*.55,E1)],rot(x,y,a,tile(n,0,0,158),T(0,112,NM[n],30)),o=(x,y)) for i,((n,x,y),a) in enumerate(zip([('posthog',240,292),('expo',440,214),('onesignal',640,214),('sentry',840,292)],(-9,-3,3,9)))],
 R(220,456,640,214,26,'url(#r)',filter='url(#gr)'),R(224,460,632,60,22,'url(#gl)'),R(220,540,640,16,0,'#8E0A10'),R(482,516,116,64,14,'url(#w)'),R(512,536,56,24,8,'#3a3a41'),floor(672,160,920)))
def _stack():
    out=[]
    for i,n in enumerate(['sentry','posthog','onesignal','expo']):
        y=488-i*106; out+=[drop(.2+i*.55,G(iso(330,y,262,262,58,'r' if i==3 else 'k'),face(330,y,262,262,'t',G(mark(n,131,131,150,'#fff'),transform='rotate(-45 131 131)') if i==3 else R(36,36,190,190,28,'rgba(255,255,255,.05)')),filter='url(#s2)'),y=-56),fade(.4+i*.55,L(f'M578,{y+32}H650','#5a5a62',5),tile(n,712,y+32,86),T(778,y+32,NM[n],46,a='start'))]
    return out
m('tools-stack','n',2.3,{.2:'Sentry',.75:'PostHog',1.3:'OneSignal',1.85:'Expo'},'panel@.4 panel@.95 panel@1.5 panel@2.05')(_stack)
tub=lambda x,w,h: G(R(x,300-h/2,w,h,h*.2,'rgba(255,255,255,.07)',stroke='#8a8a96',stroke_width=5),R(x+14,300-h/2+12,w-28,h*.12,6,'rgba(255,255,255,.18)'))
m('posthog-steps','r',3.5,{.8:'they sign up',1.6:'they stop',2.5:'who goes through',3.2:'the place gets its name'},'whoosh-soft@.05 whoosh-soft@.8 whoosh-soft@1.6 pop@2.55 stamp@3.2:-4',flip=True)(lambda: (tile('posthog',104,104,116),tub(726,300,190),tub(410,300,190),tub(70,300,74),R(702,186,28,228,10,'url(#k)',stroke='#8a8a96',stroke_width=3),R(386,186,28,228,10,'url(#r)',filter='url(#gr)'),
 *[K([(.1+.05*i,'opacity:0;transform:translate(48px,0px)','out'),(.1+.05*i+.4,E1)],bust(790+i%4*62,236+i//4*78,50,'#fff' if i%3 else '#c3c3ce')) for i in range(8)],*[K([(.8+.05*i,'opacity:0;transform:translate(48px,0px)','out'),(1.2+.05*i,E1)],bust(480+i%4*62,236+i//4*78,50,'#fff' if i%2 else '#c3c3ce')) for i in range(8)],
 *[K([(1.6+.12*i,'opacity:0;transform:translate(%dpx,%dpx)'%(40-i*8,-130),'io'),(2.15+.12*i,E1)],bust(x,y,56,'url(#r)')) for i,(x,y) in enumerate([(330,510),(400,532),(470,510),(366,452),(438,456)])],K([(2.5,'opacity:0;transform:translate(120px,0px)','out'),(3.0,E1)],bust(210,282,42,GRN)),
 T(876,470,'دخلو',46,room=250),T(620,470,'تسجلو',46,room=210),T(180,470,'خلصو',46,GRN,room=220),pop(3.2,pill(400,632,'هنا كيمشيو',46,room=560),o=(400,632))))
m('posthog-replay','r',3.5,{.4:'the mouse moves',2.0:'it clicks, nothing happens',3.1:'it is broken'},'mouse@2.0 stamp@3.1:-4')(lambda: (panel(110,60,860,600,30,'url(#kd)'),C(156,98,9,'#5a5a62'),C(184,98,9,'#5a5a62'),C(212,98,9,'#5a5a62'),L('M112,132H968','#3a3a41',3),R(690,170,220,150,18,'#2a2a30'),bars(630,186,[170,130,150],14,34,'#3a3a41'),R(170,170,200,150,18,'#2a2a30'),R(266,384,240,84,22,'url(#k)',stroke='#8a8a96',stroke_width=3),T(346,426,'خلص',44,room=130),
 dr(.4,'M880,170C700,150 740,330 600,300S470,220 446,434','#FF3038',6,1.6),*[K([(2.05+i*.2,'opacity:0;transform:scale(.8)','out'),(2.45+i*.2,'opacity:1;transform:none')],C(446,436,56+i*26,'none',stroke='#FF3038',stroke_width=7-i*1.5,opacity=1-i*.25),o=(446,436)) for i in range(3)],
 K([(.4,'transform:translate(434px,-264px)','io'),(.9,'transform:translate(270px,-200px)','lin'),(1.3,'transform:translate(154px,-134px)','lin'),(1.7,'transform:translate(20px,-160px)','out'),(2.0,'transform:none')],cur(446,434,1.05)),
 R(150,560,780,70,20,'#0b0b0c',stroke='#3a3a41',stroke_width=3),PG([(184,574),(184,616),(218,595)],'#fff'),R(250,588,560,14,7,'#3a3a41'),KE([(.3,'transform:scale(.4,1)','out'),(3.4,'transform:none')],R(250,588,430,14,7,'#E3131B'),o=(250,595)),K([(.3,'transform:translate(-258px,0px)','out'),(3.4,'transform:none')],C(680,595,15,'#fff')),tile('posthog',882,595,52,None),pop(3.1,pill(720,440,'ماكيخدمش!',46,room=330),o=(720,440))))
def wave(s): return P(f'M300,96C400,{96-34*s} 480,{96+34*s} 590,{96-8*s}V290C480,{290+34*s} 400,{290-34*s} 300,290Z','url(#r)',filter='url(#gr)')
m('posthog-flag','r',2.9,{.2:'the flag goes up',1.7:'how many get it'},'whoosh-soft@.2 pop@1.7 notify@2.2')(lambda: (L('M286,60V648','#9d9da9',16),C(286,52,18,'#fff'),R(216,640,140,28,12,'#3a3a41'),K([(.2,'transform:translate(0px,330px)','io'),(1.5,'transform:none')],osc(2.8,'transform:none','transform:skewY(-2deg)',wave(1),mark('posthog',446,192,170),o=(300,190))),
 T(820,150,'غير لـ',52,'#b4b4bc',room=360),pop(1.7,T(820,252,'20%',120,room=380),o=(820,252)),*[G(bust(480+i%5*118,430+i//5*132,84,'#3a3a41'),*([K([(2.2+(4-i)*.35,'opacity:0','lin'),(2.45+(4-i)*.35,'opacity:1')],bust(480+i%5*118,430+i//5*132,84,'url(#r)',filter='url(#gr)'),o=(480+i%5*118,470))] if i in(3,4) else [])) for i in range(10)]))
def jar(x,h,f,l,t,c): return G(clip('j'+l,R(x-120,120,240,440,44,'#fff')),R(x-120,120,240,440,44,'rgba(255,255,255,.05)'),G(K([(t,f'transform:translate(0px,{h}px)','io'),(t+1.6,'transform:none')],R(x-120,560-h,240,h+10,0,f),osc(2.6,'transform:none','transform:translate(8px,0px)',E(x,560-h,150,14,c))),clip_path=f'url(#j{l})'),R(x-120,120,240,440,44,'none',stroke='#b4b4bc',stroke_width=7),R(x-96,150,18,340,9,'#fff',opacity='.2'),R(x-140,104,280,32,14,'url(#k)',stroke='#8a8a96',stroke_width=3),T(x,622,l,84,room=400))
m('posthog-ab','g',2.6,{.3:'they fill up',2.2:'B wins'},'data@.3 success@2.2')(lambda: (jar(310,170,'#6a6a74','A',.3,'#9d9da9'),jar(770,362,'url(#g)','B',.3,'#4ade80'),tile('posthog',540,340,120),pop(2.2,ok(770,380,70),o=(770,380))))
def ui(x,y,w,k=1): return G(R(x-w/2,y,w,70*k,12,'url(#r)'),R(x-w/2,y+84*k,w*.46,60*k,10,'#3a3a41'),R(x+w*.04,y+84*k,w*.46,60*k,10,'#3a3a41'),R(x-w/2,y+160*k,w,16,8,'#5a5a62'),R(x-w/2,y+188*k,w*.7,16,8,'#3a3a41'))
m('expo-two-phones','r',2.75,{.2:'the code',1.2:'it runs down',1.8:'the iPhone',2.4:'the Android phone'},'typing@.2 swipe@1.2 pop@1.8 pop@2.4')(lambda: (panel(330,40,420,240,26,'url(#kd)'),*[KE([(.2+i*.18,'transform:scale(0,1)','out'),(.45+i*.18,'transform:none')],R(x,86+i*34,w,16,8,c),o=(x,94+i*34)) for i,(x,w,c) in enumerate([(372,120,'#E3131B'),(408,220,'#d6d6de'),(408,150,'#8a8a96'),(444,190,'#d6d6de'),(372,90,'#E3131B')])],tile('expo',686,104,86,None),
 dr(1.2,'M540,284V326C540,360 300,330 268,360','#FF3038',9,.5),dr(1.2,'M540,284V326C540,360 780,330 812,360','#FF3038',9,.5),pop(1.8,phone(230,520,190,320,ui(230,410,140,.9)),T(424,440,'iPhone',42),o=(230,520)),pop(2.4,phone(850,520,190,320,ui(850,410,140,.9),andr=True),T(656,440,'Android',42),o=(850,520)),T(540,590,'كود واحد',66,room=380)))
m('expo-update','g',2.5,{.4:'the update flies',1.95:'it lands'},'whoosh-fast@.4 success@1.95')(lambda: (dr(.5,'M860,250C780,90 620,40 470,90C370,130 310,230 290,340','#5a5a62',7,1.2),R(540,330,250,340,16,'url(#k)',stroke='#8a8a96',stroke_width=4,filter='url(#s2)'),R(520,316,290,44,14,'#5a5a62'),T(665,420,'Store',62,room=220),ic('clock',665,530,120),
 P('M800,300C760,300 740,262 764,234C756,186 816,164 846,192C872,156 940,166 944,214C990,220 992,300 936,300Z','url(#w)',filter='url(#s2)'),mark('expo',866,244,62,'#000'),phone(250,500,220,380,ui(250,390,164,1.05)),
 K([(.4,'opacity:0;transform:translate(610px,-110px) scale(.4)','out'),(.7,'opacity:1;transform:translate(560px,-230px)','lin'),(1.0,'opacity:1;transform:translate(420px,-300px) rotate(-10deg)','lin'),(1.3,'opacity:1;transform:translate(240px,-300px) rotate(-6deg)','lin'),(1.6,'opacity:1;transform:translate(90px,-200px) rotate(4deg)','in'),(1.95,'opacity:1;transform:none')],R(194,300,112,100,16,'url(#r)',filter='url(#gr)'),R(238,300,24,100,0,'#fff',opacity='.85'),o=(250,350)),pop(2.1,ok(352,330,48),o=(352,330)),floor(692,100,900)))
def qr(x,y):
    _r.seed(11); n=21; u=18; fnd=lambda a,b: any(p<=a<p+8 and q<=b<q+8 for p,q in((0,0),(n-8,0),(0,n-8)))
    eye=lambda a,b: G(R(x+a*u,y+b*u,7*u,7*u,22,'#0b0b0c'),R(x+a*u+u,y+b*u+u,5*u,5*u,14,'#fff'),R(x+a*u+2*u,y+b*u+2*u,3*u,3*u,10,'#E3131B'))
    return G(R(x-30,y-30,n*u+60,n*u+60,34,'#fff',filter='url(#s2)'),P(''.join(f'M{x+a*u+1},{y+b*u+1}h{u-2}v{u-2}h{2-u}Z' for a in range(n) for b in range(n) if _r.random()<.48 and not fnd(a,b) and not(7<a<13 and 7<b<13)),'#17171a'),eye(0,0),eye(n-7,0),eye(0,n-7),tile('expo',x+n*u/2,y+n*u/2,92,None))
m('expo-scan','r',2.3,{.2:'it scans',1.9:'the app opens'},'focus@.25 success@1.9')(lambda: (qr(590,150),K([(.2,'transform:translate(0px,0px)','io'),(1.0,'transform:translate(0px,400px)','io'),(1.8,'transform:none')],R(548,140,462,10,5,'#FF3038',filter='url(#gr)')),G(phone(290,370,290,580,K([(1.9,'opacity:0;transform:scale(.96)','out'),(2.25,E1)],R(154,90,272,560,38,'url(#r)'),ok(290,300,74),T(290,440,'تحلات',72,room=230),o=(290,370)))),*[L(q,'#fff',10) for q in('M536,190V120H606','M952,120H1022V190','M536,520V590H606','M952,590H1022V520')]))
ringing=lambda x,y,a,t: rot(x,y,a,phone(0,0,130,230),R(-46,24,92,14,7,'#2a2a30'),R(-46,50,60,14,7,'#2a2a30'),K([(t,'opacity:0;transform:translate(0px,-22px)','out'),(t+.36,E1)],R(-60,-66,120,62,16,'url(#r)',filter='url(#gr)'),C(-34,-35,12,'#fff'),R(-12,-46,56,9,4,'#fff'),R(-12,-30,38,9,4,'#fff',opacity='.7'),o=(0,-35)))
m('onesignal-all','r',1.9,{.05:'one send',.9:'every phone'},'whoosh-soft@.1 notify@.95')(lambda: (K([(0,'opacity:0;transform:scale(.4)'),(.4,'opacity:.8;transform:scale(.58)','out'),(2.0,'opacity:0;transform:scale(1.15)')],P('M310,190A230,230 0 0 0 770,190','none',stroke='#FF3038',stroke_width=8),o=(540,190),cyc=2.0,n=1),*[P(f'M{540-r},{196}A{r},{r} 0 0 0 {540+r},{196}','none',stroke='#FF3038',stroke_width=6,opacity=o) for r,o in((150,.8),(220,.5),(290,.28))],pop(.05,tile('onesignal',540,150,190,'url(#gr)'),o=(540,150)),*[ringing(x,y,a,.9+d) for x,y,a,d in[(128,470,9,.6),(330,536,4.5,.3),(540,560,0,0),(750,536,-4.5,.3),(952,470,-9,.6)]]))
def _time():
    hr=lambda h: -90+h*15; night=f'transform:rotate({hr(3.4)-hr(20)}deg)'; ring=lambda a,b,c,**k: P(seg(374,370,196,274,hr(a)+1,hr(b)-1),c,**k)
    return (C(374,370,300,'url(#kd)',stroke='#5a5a62',stroke_width=4,filter='url(#sh)'),ring(0,7,'url(#r)'),ring(7,18,'#3a3a41'),ring(18,22,'url(#g)',filter='url(#gg)'),ring(22,24,'#3a3a41'),*[T(*pol(374,370,236,hr(h)),s,36,c) for h,s,c in((3.4,'3:00','#fff'),(12,'12:00','#b4b4bc'),(20,'20:00','#fff'))],K([(.3,night,'hold'),(.9,night,'io'),(2.1,'transform:none')],L(line([(374,370),pol(374,370,176,hr(20))]),'#fff',14),o=(374,370)),C(374,370,30,'#fff'),C(374,370,12,'#E3131B'),
 phone(850,400,230,430),K([(2.2,'opacity:0;transform:translate(0px,-36px)','out'),(2.6,E1)],R(710,290,280,120,26,'url(#w)',filter='url(#s2)'),tile('onesignal',770,350,76,None),R(826,326,132,16,8,'#3a3a41'),R(826,358,90,16,8,'#9d9da9')),pop(2.75,ok(976,292,36),o=(976,292)),pop(2.7,T(850,500,'دابا',64,GRN,room=190),o=(850,500)))
m('onesignal-time','g',3.1,{.9:'the hand moves',2.2:'the message comes'},'whoosh-soft@.9 notify@2.2')(_time)
beam=lambda a: P('M540,330L{:.0f},{:.0f}L{:.0f},{:.0f}Z'.format(*pol(540,330,900,a-13),*pol(540,330,900,a+13)),'url(#bm)')
m('sentry-alarm','r',2.4,{1.1:'the word comes'},'error@1.1:-2')(lambda: ('<radialGradient id="bm" gradientUnits="userSpaceOnUse" cx="540" cy="330" r="470"><stop offset=".3" stop-color="#FF3038" stop-opacity=".5"/><stop offset=".68" stop-color="#FF3038" stop-opacity=".22"/><stop offset="1" stop-color="#FF3038" stop-opacity="0"/></radialGradient>',K([(0,'transform:rotate(-96deg)','out'),(2.4,'transform:rotate(-28deg)')],beam(0),beam(180),o=(540,330)),osc(1.5,'opacity:1','opacity:.5',C(540,330,250,'#E3131B',opacity='.35',filter='url(#b20)')),P('M400,470V320A140,140 0 0 1 680,320V470Z','url(#r)',filter='url(#gr)'),P('M430,440V322A110,110 0 0 1 500,222','none',stroke='#fff',stroke_width=14,stroke_linecap='round',opacity='.5'),E(540,370,46,62,'#fff',opacity='.9'),R(360,466,360,56,20,'url(#w)'),P('M320,522H760L800,664H280Z','url(#k)',stroke='url(#ed)',stroke_width=3),mark('sentry',540,594,96),pop(1.1,G(T(890,430,'مشكل!',72,room=300),transform='rotate(-6 890 430)'),o=(890,430)),floor(664,200,880)))
m('sentry-radar','r',2.8,{1.7:'it finds the bug',2.4:'the client saw nothing'},'data@.2:-3 notify@1.7 pop@2.4')(lambda: (C(470,360,320,'url(#kd)',stroke='#8a8a96',stroke_width=6,filter='url(#sh)'),*[C(470,360,r,'none',stroke='#3a3a41',stroke_width=4) for r in(230,150,70)],L('M150,360H790M470,40V680','#2e2e34',4),K([(.1,'transform:rotate(-250deg)','lin'),(1.9,'transform:rotate(20deg)','out'),(2.8,'transform:rotate(80deg)')],P(seg(470,360,0,316,-100,-44),'#fff',opacity='.14'),L(line([(470,360),pol(470,360,316,-44)]),'#fff',7),o=(470,360)),
 K([(1.7,'opacity:0','out'),(1.95,'opacity:1')],C(604,232,52,'#E3131B',opacity='.35',filter='url(#gr)'),C(604,232,38,'url(#ballr)'),ic('bug',604,232,46,'#fff','#fff')),K([(1.8,'opacity:0;transform:scale(.8)','out'),(2.2,'opacity:1;transform:none')],C(604,232,74,'none',stroke='#FF3038',stroke_width=6),o=(604,232)),C(470,360,14,'#fff'),
 tile('sentry',918,150,130),bust(918,360,120,'#8a8a96'),T(918,532,'الكليان',52,'#b4b4bc',room=230),pop(2.4,T(918,604,'ما شاف والو',42,GRN,room=250),o=(918,604))))
m('sentry-line','r',2.5,{.9:'the line',1.5:'the frame locks on it',2.1:'Sentry'},'swipe@.9 focus@1.6 pop@2.1')(lambda: (*[drop(.1+i*.12,R(130+i*26,90+i*70,560,150,22,'url(#kd)',stroke='#5a5a62',stroke_width=3,filter='url(#s2)'),T(184+i*26,126+i*70,str(39+i),34,'#6a6a74',f='mono'),R(236+i*26,120+i*70,[300,220,340][i],14,7,'#4b4b54'),y=-36) for i in range(3)],
 K([(.9,'opacity:0;transform:translate(-60px,0px)','out'),(1.35,E1)],R(178,300,740,130,26,'url(#r)',filter='url(#gr)'),T(246,365,'42',56,f='mono'),T(610,365,'user.name',62,f='mono')),*[slide(1.5+i*.1,R(236+i*26,446+i*70,560,150,22,'url(#kd)',stroke='#5a5a62',stroke_width=3),T(290+i*26,482+i*70,str(43+i),34,'#6a6a74',f='mono'),R(342+i*26,476+i*70,[260,330][i],14,7,'#4b4b54'),x=-44) for i in range(2)],
 K([(1.6,'opacity:0;transform:scale(1.06)','out'),(2.0,E1)],*[L(q,'#fff',10) for q in('M150,330V272H210','M886,272H946V330','M150,400V458H210','M886,458H946V400')],o=(548,365)),pop(2.1,tile('sentry',900,170,150),o=(900,170))))


# ======== AI and tech news
globe=lambda x,y,r: G(C(x,y,r,'url(#ball)',stroke='#8a8a96',stroke_width=4),*[E(x,y,r*k,r,'none',stroke='#8a8a96',stroke_width=3) for k in(.35,.72)],L(f'M{x-r},{y}H{x+r}M{x-r*.86},{y-r*.5}H{x+r*.86}M{x-r*.86},{y+r*.5}H{x+r*.86}','#8a8a96',3))
m('news-breaking','r',2.2,{.7:'the word comes'},'whoosh-soft@.25 impact@.75:-3',flip=True,rest=(0,))(lambda: (L('M400,640L330,700M680,640L750,700','#5a5a62',14),R(90,40,900,600,36,'url(#k)',stroke='url(#ed)',stroke_width=4,filter='url(#sh)'),R(116,66,848,548,20,'#0e0e10'),clip('tv',R(116,66,848,548,20,'#fff')),G(globe(340,286,128),bust(700,190,220,'#d6d6de'),R(540,416,320,20,10,'#4b4b54'),
  fade(.25,R(116,436,848,104,0,'url(#r)')),R(116,540,848,74,0,'#fff'),up(540,K([(0,'transform:none','out'),(2.6,'transform:translate(-150px,0px)')],*[R(130+i*190,568,[120,150,90,140][i%4],18,9,'#3a3a41') for i in range(8)])),pop(.7,T(800,488,'عاجل',84,room=216),o=(800,488)),fade(1.4,bars(660,462,[380,270],16,36,'#fff')),clip_path='url(#tv)'),
 G(R(150,96,150,56,14,'url(#r)'),osc(1.8,'opacity:1','opacity:.35',C(182,124,10,'#fff')),T(238,124,'LIVE',32,room=90))))
m('news-front-page','r',1.8,{.1:'the paper comes in',1.1:'the headline is underlined'},'paper@.1 marker@1.15',flip=True)(lambda: (G(K([(.1,'opacity:0;transform:translate(0px,48px) rotate(3deg)','out'),(.6,E1)],rot(540,372,-5,R(-296,-300,600,620,8,'#8a8a96'),R(-306,-310,600,620,8,'#b4b4bc'),R(-316,-320,632,640,8,'url(#w)',filter='url(#sh)'),T(0,-264,'أخبار التقنية',64,'#17171a',room=560),L('M-284,-212H284M-284,-202H284','#17171a',4),T(0,-150,'خبر اليوم',98,'#E3131B',room=560),R(-284,-46,330,206,8,'#2a2a30'),ic('bolt',-119,57,140),bars(284,-44,[210]*6,14,38,'#8a8a96'),bars(284,192,[568,568,400],14,36,'#b4b4bc')),o=(540,372)),
 dr(1.15,'M368,317L716,286','#E3131B',12,.55),transform='translate(540 360) scale(.94) translate(-540 -372)'),))
_tr=[q for i in range(5) for q in((lambda y: f'M390,{y}H{250-(i%2)*40}L{180-(i%2)*40},{y+(i-2)*46}H{-90}')(230+i*65),(lambda y: f'M690,{y}H{830+(i%2)*40}L{900+(i%2)*40},{y+(i-2)*46}H{1170}')(230+i*65),(lambda x: f'M{x},210V{120-(i%2)*20}L{x+(i-2)*34},{70-(i%2)*10}V20')(410+i*65),(lambda x: f'M{x},510V{600+(i%2)*20}L{x+(i-2)*34},{650+(i%2)*10}V700')(410+i*65))]
m('news-chip','r',2.4,{.6:'the current runs out'},'data@.6')(lambda: (*[L(q,'#3a3a41',9) for q in _tr],*[dr(.6+i%4*.12,q,'#FF3038',7,1.3) for i,q in enumerate(_tr)],*[R(394+i*65,190,32,340,6,'#8a8a96') for i in range(5)],*[R(370,214+i*65,340,32,6,'#8a8a96') for i in range(5)],G(R(392,212,296,296,30,'url(#k)',stroke='#b4b4bc',stroke_width=5,filter='url(#sh)'),osc(2.4,'opacity:1','opacity:.8',R(426,246,228,228,22,'url(#r)',filter='url(#gr)')),T(540,364,'AI',140,room=205))))
def _model():
    nd=[[(x,360+(i-(k-1)/2)*(116 if k>3 else 160)) for i in range(k)] for x,k in[(880,3),(650,5),(420,5),(190,1)]]; hot=[1,3,1,0]; at=lambda l: nd[l][hot[l]]
    return (*[L(f'M{a[0]},{a[1]:.0f}L{b[0]},{b[1]:.0f}','#34343a',4) for l in range(3) for a in nd[l] for b in nd[l+1]],*[dr(.5+l*.55,'M{},{:.0f}L{},{:.0f}'.format(*at(l),*at(l+1)),'#FF3038',11,.5) for l in range(3)],*[pop(.05*l+.04*i,ball(x,y,38),o=(x,y)) for l,a in enumerate(nd[:3]) for i,(x,y) in enumerate(a)],*[pop(.4+l*.55,ball(*at(l),46,'url(#ballr)','url(#gr)'),o=at(l)) for l in range(3)],pop(2.1,ball(190,360,92,'url(#ballr)','url(#gr)'),T(190,362,'الجواب',50,room=160),o=(190,360)),T(880,96,'سؤال',56,'#b4b4bc',room=360))
m('news-model','r',2.5,{.4:'the question',2.1:'the answer'},'pop@.4 pop@.95 pop@1.5 success@2.1',flip=True)(_model)
def pod(x,y,l,f,c='#fff'): return G(P(f'M{x-130},{y}C{x-100},{y-52} {x-20},{y-58} {x+70},{y-54}Q{x+112},{y-50} {x+112},{y}T{x+70},{y+54}C{x-20},{y+58} {x-100},{y+52} {x-130},{y}Z',f,filter='url(#s2)'),P(f'M{x-92},{y}C{x-76},{y-24} {x-50},{y-32} {x-30},{y-32}V{y+32}C{x-50},{y+32} {x-76},{y+24} {x-92},{y}Z','#17171a'),R(x+84,y-66,22,132,8,'#3a3a41'),T(x+28,y,l,54,c,room=100))
m('news-race','r',3.15,{1.4:'B gets ahead',2.8:'the first one'},'whoosh-soft@.1 whoosh-fast@1.4 success@2.8',flip=True)(lambda: (R(-90,90,1260,540,0,'#111113'),L('M-90,90H1170M-90,630H1170','#8a8a96',8),L('M-70,270H1170M-70,450H1170','#4b4b54',7,stroke_dasharray='50 40'),*[R(70+c*30,90+q*30,30,30,0,'#fff' if (c+q)%2 else '#17171a') for c in range(3) for q in range(18)],
 K([(.1,'transform:translate(200px,0px)','out'),(1.8,'transform:none')],pod(620,180,'A','url(#w)','#17171a')),K([(.1,'transform:translate(400px,0px)','out'),(1.3,'transform:translate(250px,0px)','io'),(2.6,'transform:none')],pod(330,360,'B','url(#r)'),osc(1.3,'opacity:.9;transform:scaleX(1)','opacity:.6;transform:scaleX(.8)',L('M456,334h120M456,360h170M456,386h90','#fff',7,opacity='.6'),o=(456,360))),K([(.1,'transform:translate(130px,0px)','out'),(1.8,'transform:none')],pod(790,540,'C','#6a6a74')),pop(2.8,pill(330,238,'الأول',46,'#fff','#17171a',glow='url(#s2)',room=260),o=(330,238))))
slide_=lambda x,y,*b: G(R(-92,-74,184,148,20,'url(#w)',filter='url(#s2)'),*b,transform=f'translate({x} {y})')
m('news-machine','r',3.4,{.5:'the idea goes in',1.5:'first result',2.2:'second result',2.9:'third result'},'paper@.5 pop@1.6 pop@2.3 pop@3.0',flip=True)(lambda: (R(60,566,960,40,20,'url(#kd)',stroke='#5a5a62',stroke_width=4),*[go(1.5,'rotate(150deg)',C(100+i*110,586,13,'#8a8a96'),R(97+i*110,576,6,20,3,'#17171a'),d=1.9,o=(100+i*110,586)) for i in range(9)],
 K([(.1,'opacity:0;transform:translate(10px,-60px)','out'),(.45,'opacity:1;transform:translate(6px,-40px)','io'),(1.05,'opacity:1;transform:translate(0px,90px)','out'),(1.2,'opacity:0;transform:translate(0px,90px)')],rot(790,112,5,R(-100,-50,200,100,16,'url(#w)',filter='url(#s2)'),T(0,0,'فكرة',58,'#17171a',room=170))),
 G(P('M670,166H910L866,250H714Z','url(#k)',stroke='#8a8a96',stroke_width=4),R(620,246,340,330,34,'url(#k)',stroke='url(#ed)',stroke_width=4,filter='url(#sh)'),osc(1.8,'opacity:1','opacity:.75',R(664,290,252,150,22,'url(#r)',filter='url(#gr)')),T(790,368,'AI',104,room=230),C(690,506,15,GRN),R(724,496,150,20,10,'#4b4b54'),R(606,430,34,140,8,'#0b0b0c')),
 *[K([(1.5+i*.7,'opacity:0;transform:translate(%dpx,0px)'%min(150,600-x),'out'),(2.0+i*.7,E1)],slide_(x,478,g),o=(x,478)) for i,(x,g) in enumerate([(142,ic('code',0,0,104,'#17171a')),(340,ic('play',0,0,104,'#17171a')),(536,G(P('M-66,46L-20,-22L14,26L34,2L66,46Z','#17171a'),C(36,-30,15,'#E3131B')))])],T(320,330,'3 حوايج',84,room=480),T(320,240,'فكرة وحدة',56,'#b4b4bc',room=480)))
def coin(x,y,f='w'): a,b,c={'w':('#ffffff','#b4b4bc','#8a8a96'),'r':('#FF555B','#B00D14','#7d1217')}[f]; return G(P(f'M{x-130},{y}V{y+44}A130,40 0 0 0 {x+130},{y+44}V{y}Z',b),E(x,y,130,40,a),E(x,y,92,26,'none',stroke=c,stroke_width=5),*[L(f'M{x+k},{y+math.sqrt(max(0,1-(k/130)**2))*40+8:.1f}v30',c,4) for k in(-100,-60,-20,20,60,100)])
m('news-price','r',2.5,{1.2:'the hammer hits'},'impact@1.2:-2 money@1.7',rest=(0,))(lambda: (E(600,626,190,46,'#0b0b0c',stroke='#4b4b54',stroke_width=6),coin(600,570),coin(600,520),K([(1.2,'transform:translate(314px,46px) rotate(14deg)','out'),(2.0,'transform:none')],rot(0,0,-14,coin(170,480,'r')),o=(286,446)),go(1.5,'translate(0px,-50px)',coin(600,470),coin(600,420),T(600,300,'الثمن',86,room=330),d=.5),
 K([(.3,'transform:none','io'),(.85,'transform:rotate(16deg)','in'),(1.2,'transform:none')],L('M860,500L1030,690','#8a8a96',24),rot(838,476,48,R(-46,-86,92,172,18,'url(#r)',filter='url(#gr)'),R(-52,-60,104,22,8,'#fff'),R(-52,38,104,22,8,'#fff')),o=(1060,720)),
 K([(2.1,'opacity:0;transform:translate(0px,-36px)','out'),(2.5,E1)],L('M860,130V286M800,230L860,292L920,230',GRN,26,filter='url(#gg)')),fade(1.4,L('M446,462L398,470M446,500H392M446,538L402,532','#fff',8))))
def _hype():
    ct=[(0,640),(60,632),(150,590),(260,500),(370,360),(470,256),(560,222),(650,256),(730,360),(800,490),(880,580),(980,632),(1080,640)]; sk=[(0,640)]
    for i in range(1,len(ct)-2):
        a,b,c,e=ct[i-1:i+3]; sk+=[tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-e[q])*t*t+(3*b[q]-a[q]-3*c[q]+e[q])*t**3) for q in(0,1)) for t in[k/10 for k in range(10)]]
    sk+=ct[-2:]; on=lambda i: (sk[i],math.degrees(math.atan2(*(sk[min(len(sk)-1,i+2)][q]-sk[max(0,i-2)][q] for q in(1,0))))); (fx,fy),fa=on(52); kf=[]
    for j,(i,t) in enumerate(zip([4,14,24,34,42,48,52],[.1,.55,1.05,1.6,2.15,2.7,3.2])): (x,y),a=on(i); kf.append((t,f'transform:translate({x-fx:.0f}px,{y-fy:.0f}px) rotate({a-fa:.0f}deg)' if i<52 else 'transform:none','out' if j==5 else 'lin'))
    car=G(P('M-104,-16H104L88,-74H52L40,-40H-4L-16,-74H-52L-64,-40H-96Z','url(#r)',filter='url(#gr)'),bust(18,-118,50,'#fff'),bust(-70,-118,50,'#fff'),R(-104,-34,208,24,10,'#B00D14'),C(-62,-8,14,'#17171a',stroke='#fff',stroke_width=5),C(62,-8,14,'#17171a',stroke='#fff',stroke_width=5))
    lay=[(-90,640)]+sk+[(1170,640)]
    return (*[L(f'M{x:.0f},{y+14:.0f}V700','#3a3a41',9) for x,y in sk[8:120:9] if y<610],L(line([(x,y+30) for x,y in lay]),'#5a5a62',8),L(line(lay),'#fff',12),K(kf,G(car,transform=f'translate({fx:.0f} {fy:.0f}) rotate({fa:.0f})'),o=(fx,fy)),pop(2.3,T(230,220,'الهيب',104,room=400),o=(230,220)),pop(3.3,T(884,290,'ومن بعد؟',60,'#FF3038',room=310),o=(884,290)))
m('news-hype','r',3.7,{.1:'the car climbs',2.3:'the top',3.3:'what comes next'},'whoosh-soft@.1 tick@.7 tick@1.2 tick@1.7 pop@2.3 pop@3.3')(_hype)
m('news-reveal','r',2.1,{.5:'the cloth lifts',1.7:'the word'},'whoosh-big@.6 shimmer@1.3')(lambda: (P('M430,0H650L860,640H220Z','#fff',opacity='.10'),E(540,630,320,54,'#1d1d21',stroke='#5a5a62',stroke_width=4),P('M360,520H720L744,628H336Z','url(#k)',stroke='url(#ed)',stroke_width=3),E(540,520,180,30,'#4b4b54'),
 K([(.5,'transform:scale(.55)','io'),(1.35,'transform:none')],G(R(462,250,156,268,30,'url(#r)',filter='url(#gr)',transform='rotate(6 540 384)'),R(474,262,132,244,22,'#17171a',transform='rotate(6 540 384)'),T(540,384,'؟',120,'#FF3038',room=110)),o=(540,500)),K([(.5,'transform:translate(0px,226px) scale(1.05,1.5)','io'),(1.35,'transform:none')],P('M540,60C470,70 440,130 404,214C392,246 416,240 430,226C446,250 470,250 484,228C500,252 524,252 540,230C556,252 580,252 596,228C610,250 634,250 650,226C664,240 688,246 676,214C640,130 610,70 540,60Z','url(#w)',filter='url(#s2)'),L('M520,96C490,130 474,170 466,206M560,96C590,130 606,170 614,206M540,92V200','#b4b4bc',5),o=(540,60)),L('M540,0V62','#8a8a96',6),
 pop(1.7,pill(836,330,'جديد',62,room=300),o=(836,330)),*[pop(1.5+i*.1,L(f'M{x},{y-22}V{y+22}M{x-22},{y}H{x+22}','#fff',7),o=(x,y)) for i,(x,y) in enumerate([(300,300),(370,420),(720,470),(260,460)])]))
def king(x,y,s,f): return G(G(P('M-14,-262H14V-236H40V-208H14V-176H-14V-208H-40V-236H-14Z',f),P('M-58,-170C-84,-150 -66,-100 -46,-76H46C66,-100 84,-150 58,-170C30,-186 -30,-186 -58,-170Z',f),R(-58,-78,116,24,10,f),P('M-40,-54H40C44,20 60,60 80,92H-80C-60,60 -44,20 -40,-54Z',f),R(-98,90,196,30,12,f),R(-112,118,224,34,12,f),filter='url(#s2)'),P('M10,-54H40C44,20 60,60 80,92H40C22,50 12,10 10,-54Z','#000',opacity='.14'),transform=f'translate({x} {y}) scale({s})')
m('news-chess','r',2.2,{1.15:'the other one falls'},'whoosh-soft@.3 impact@1.9:-4',rest=(0,))(lambda: (*[PG([(150+i*97.5,520),(247.5+i*97.5,520),(202.5+i*112.5,580),(90+i*112.5,580)],'#d6d6de' if i%2 else '#2a2a30') for i in range(-2,10)],*[PG([(90+i*112.5,580),(202.5+i*112.5,580),(135+i*135,700),(i*135,700)],'#2a2a30' if i%2 else '#d6d6de') for i in range(-2,10)],
 K([(1.15,'transform:rotate(-74deg) translate(0px,0px)','io'),(2.0,'transform:none')],G(king(0,0,1.12,'url(#k)'),transform='translate(700 470) rotate(74)'),o=(700,560)),K([(.3,'transform:translate(-170px,0px)','io'),(1.2,'transform:none')],king(330,440,1.32,'url(#r)')),K([(1.2,'opacity:0;transform:scale(.9)','out'),(1.5,E1)],L('M560,200L600,150M586,250L650,226M520,170L530,110','#fff',9),o=(520,260))))
m('news-bought','r',2.0,{1.6:'it is right behind'},'whoosh-soft@.1 bass@1.4')(lambda: (K([(0,'transform:translate(190px,0px)','io'),(2.0,'transform:none')],P('M330,350C420,150 700,130 850,300L1000,180C1022,290 1022,430 1000,530L850,410C700,580 420,560 330,370Z','url(#r)',filter='url(#gr)'),P('M850,300L1000,180C1022,290 1022,430 1000,530L850,410Z','#000',opacity='.2'),P('M600,200C640,120 720,110 780,130C760,170 756,210 762,244Z','#B00D14'),C(500,276,30,'#fff'),C(490,278,15,'#17171a'),P('M600,360C650,330 690,340 710,370C690,400 650,410 600,360Z','#8E0A10'),osc(1.6,'transform:rotate(0deg)','transform:rotate(-5deg)',P('M326,356L470,360L446,430C400,430 350,400 326,356Z','#060606'),P('M322,366C350,430 420,470 480,470L470,362Z','#B00D14'),PG([(338,372),(356,344),(372,368)],'#fff'),PG([(382,370),(400,342),(416,366)],'#fff'),o=(470,362))),
 osc(2,'transform:translate(0px,0px)','transform:translate(-8px,4px)',G(P('M-190,0C-120,-120 60,-130 170,-30L250,-104C262,-50 262,50 250,104L170,30C60,130 -120,120 -190,0Z','url(#w)'),transform='translate(210 360) scale(.42)'),C(160,350,8,'#17171a')),*[K([(0,'opacity:0;transform:translate(0px,40px)'),(.4,'opacity:.8'),(2.4+i*.4,'opacity:0;transform:translate(0px,-110px)')],C(110+i*34,260+i*20,10+i*4,'none',stroke='#fff',stroke_width=4),cyc=2.4+i*.4,n=1) for i in range(3)],T(220,520,'الصغير',58,room=380),T(690,628,'الكبير',72,room=560)))
m('news-robot-code','r',2.0,{.6:'the arm moves',1.7:'the line is in its place'},'typing@.1 whoosh-soft@.7 panel@1.7')(lambda: (panel(60,90,560,540,28,'url(#kd)'),C(102,128,9,'#5a5a62'),C(130,128,9,'#5a5a62'),C(158,128,9,'#5a5a62'),L('M62,160H618','#3a3a41',3),*[KE([(.1+i*.12,'transform:scaleX(0)','out'),(.35+i*.12,'transform:none')],R(x,196+i*62,w,30,15,c),o=(x,210)) for i,(x,w,c) in enumerate([(104,220,'#d6d6de'),(148,330,'#6a6a74'),(148,250,'#8a8a96')])],R(104,382,470,34,17,'none',stroke='#5a5a62',stroke_width=4,stroke_dasharray='12 12'),R(148,444,290,30,15,'#4b4b54'),R(148,506,220,30,15,'#4b4b54'),R(104,568,120,30,15,'#6a6a74'),
 K([(.6,'transform:rotate(30deg)','io'),(2.0,'transform:none')],L('M900,560L800,300','#b4b4bc',58),L('M900,560L800,300','#6a6a74',26),K([(.6,'transform:rotate(-36deg)','io'),(2.0,'transform:none')],L('M800,300L560,330','#d6d6de',46),L('M800,300L560,330','#8a8a96',20),R(520,304,60,50,12,'#3a3a41'),L('M530,350L500,384M570,350L590,384','#8a8a96',16),R(104,378,470,42,21,'url(#r)',filter='url(#gr)'),o=(800,300)),C(800,300,46,'url(#ball)',stroke='#d6d6de',stroke_width=6),C(800,300,16,'#E3131B'),o=(900,560)),
 P('M800,690V610A100,80 0 0 1 1000,610V690Z','url(#k)',stroke='#8a8a96',stroke_width=4),C(900,560,40,'url(#ball)',stroke='#d6d6de',stroke_width=6),floor(686,700,1040),T(880,130,'AI',110,room=300)))
def _down():
    rows=[]
    for q in range(4):
        for i in range(24):
            bad=(15+q%2<=i<=20) if q in(1,2) else i in(17,18,19) if q==3 else False; x=136+(23-i)*34.4; t=.15+i*.03+q*.1
            rows.append(K([(t,'opacity:0'),(t+.3,'opacity:1')],R(x,196+q*112,24,70,8,'#34343a' if bad else '#1f9d4d'),o=(x,266+q*112)))
            if bad: rows.append(K([(1.5+abs(i-18)*.14+q*.08,'opacity:0'),(1.8+abs(i-18)*.14+q*.08,'opacity:1')],R(x-1,192+q*112,26,78,8,'url(#r)',filter='url(#gr)'),o=(x+12,230+q*112)))
    return (panel(90,50,900,620,34,'url(#kd)'),*rows,T(780,116,'حالة الخدمة',52,'#b4b4bc',room=360),K([(2.5,'opacity:0;transform:scale(.94)','out'),(2.8,E1)],pill(270,116,'طاحت!',56,room=250),o=(270,116)))
m('news-down','r',2.8,{1.5:'the red spreads',2.5:'the word'},'data@.15:-2 error@1.5:-2 stamp@2.55:-4',flip=True)(_down)


# ======== CTO journeys and stories
def _climb():
    way=[(150,640),(270,560),(230,486),(380,430),(340,360),(480,300),(450,232),(560,150)]; far=[0]
    for a,b in zip(way,way[1:]): far.append(far[-1]+math.dist(a,b))
    tm=[.3+2.3*c/far[-1] for c in far]
    return (PG([(20,690),(330,330),(430,430),(560,150),(700,340),(770,280),(1060,690)],'url(#k)',stroke='#5a5a62',stroke_width=4),PG([(560,150),(630,245),(588,232),(560,270),(526,236),(508,262)],'#fff'),PG([(560,150),(700,340),(770,280),(1060,690),(640,690)],'#000',opacity='.25'),L(line(way),'#5a5a62',9,stroke_dasharray='2 20'),dr(.3,line(way),'#FF3038',10,2.3,'lin'),*[pop(tm[i+1],C(x,y,13,'#fff'),o=(x,y)) for i,(x,y) in enumerate(way[1:-1])],
 K([(t,f'transform:translate({x-560}px,{y-150}px)','lin') for t,(x,y) in zip(tm,way)],bust(560,84,58,'#fff',filter='url(#s2)')),K([(2.75,'opacity:0;transform:scale(1,.7)','out'),(3.1,E1)],L('M606,150V20','#d6d6de',9),P('M612,22L720,52L612,84Z','url(#r)',filter='url(#gr)'),o=(606,150)),T(880,170,'القمة',74,room=290),T(330,640,'البداية',46,'#b4b4bc',room=230))
m('cto-climb','r',3.1,{.3:'the start',2.75:'the top'},'whoosh-soft@.3 tick@.7 tick@1.2 tick@1.8 success@2.75')(_climb)
def _night():
    digit=lambda x,a,b: (K([(1.95,'opacity:0'),(2.15,'opacity:1')],T(x,160,b,120,'#FF3038',f='mono',filter='url(#gr)')),K([(1.85,'opacity:1'),(1.98,'opacity:0')],T(x,160,a,120,'#FF3038',f='mono')))
    return (R(110,50,360,300,16,'#0d0d12',stroke='#5a5a62',stroke_width=10),C(350,150,52,'#fff',filter='url(#gw)'),C(326,136,46,'#0d0d12'),*[C(x,y,4,'#fff') for x,y in((170,110),(230,190),(180,270),(420,260),(290,290),(420,96))],L('M290,50V350M110,200H470','#5a5a62',8),
 R(560,70,400,170,24,'#0b0b0c',stroke='#5a5a62',stroke_width=5,filter='url(#s2)'),*digit(660,'02','03'),osc(2,'opacity:1','opacity:.3',T(760,150,':',110,'#FF3038',f='mono')),*digit(860,'59','00'),
 R(40,640,1000,16,8,'#5a5a62'),P('M330,430H750A18,18 0 0 1 768,448V622H312V448A18,18 0 0 1 330,430Z','url(#k)',stroke='#8a8a96',stroke_width=4),R(334,450,412,158,8,'#0e0e10'),*[K([(.2+i*.55,'transform:scaleX(0)','lin'),(.7+i*.55,'transform:none')],R(356+(i%3)*26,470+i*26,[190,240,130,210,150][i],12,6,'#E3131B' if i==3 else '#8a8a96'),o=(356+(i%3)*26,470)) for i in range(5)],P('M270,622H810L830,642H250Z','#b4b4bc'),
 P('M866,540H966V600A40,40 0 0 1 926,640H906A40,40 0 0 1 866,600Z','url(#w)'),P('M966,556H980A26,26 0 0 1 980,608H962','none',stroke='#d6d6de',stroke_width=11),*[K([(0,'opacity:0;transform:translate(0px,22px)'),(.5,'opacity:.7'),(2.6+i*.3,'opacity:0;transform:translate(0px,-26px)')],L(f'M{890+i*26},520C{876+i*26},496 {906+i*26},486 {890+i*26},460','#d6d6de',7),cyc=2.6+i*.3,n=1) for i in range(3)])
m('cto-night','r',2.4,{2.0:'the clock turns to 03:00'},'typing@.2 click@2.0 bass@2.0:-3')(_night)
cap=lambda y,f: G(P(f'M430,{y}C430,{y-92} 650,{y-92} 650,{y}Z',f),P(f'M640,{y-14}C720,{y-14} 770,{y-2} 784,{y+14}H430V{y-6}Z',f),R(430,y-10,220,24,8,'#000',opacity='.25'),filter='url(#s2)')
m('cto-hats','r',2.85,{.3:'first hat',1.0:'second hat',1.7:'third hat',2.4:'fourth hat'},'panel@.5 panel@1.2 panel@1.9 stamp@2.6:-4')(lambda: (P('M320,720C320,600 420,560 540,560S760,600 760,720Z','#fff'),R(490,500,100,90,30,'#c3c3ce'),P('M440,400A100,100 0 0 1 640,400V440A100,100 0 0 1 440,440Z','#fff'),C(502,440,9,'#17171a'),C(578,440,9,'#17171a'),L('M508,490Q540,506 572,490','#17171a',7),
 *[K([(.3+i*.7,'opacity:0;transform:translate(0px,-56px)','out'),(.72+i*.7,E1)],cap(356-i*76,f),T(540,330-i*76,s,44,c,room=170),o=(540,360)) for i,(s,f,c) in enumerate([('كود','url(#w)','#17171a'),('سيرفر','#8a8a96','#fff'),('توظيف','url(#k)','#fff'),('سوبور','url(#r)','#fff')])],T(920,250,'كلشي',66,room=250),T(920,346,'أنا',96,'#FF3038',room=250)))
def _debt():
    bl=lambda x,y,w,f,h=52: G(R(x,y,w,h,9,f),R(x+4,y+4,w-8,12,5,'#fff',opacity='.22'),filter='url(#s2)'); tw=[]
    for i in range(10): y=606-i*56; tw+=[bl(400,y,92,'#d6d6de')] if i==3 else [bl(400+k*95,y,92,'#d6d6de' if k!=1 else '#c3c3ce') for k in range(3)] if i%2 else [bl(400,y,282,'#e9e9ee')]
    return (osc(3.2,'transform:none','transform:rotate(1.4deg)',*tw,o=(541,660)),K([(.5,'transform:translate(-218px,0px)','io'),(2.5,'transform:none')],bl(712,438,240,'url(#r)'),T(832,464,'من بعد',40,room=200)),floor(662,240,860),pop(2.6,T(210,250,'الدين',84,room=280),o=(210,250)),pop(3.0,T(210,350,'التقني',84,'#FF3038',room=280),o=(210,350)),fade(2.6,L('M700,90C740,96 764,120 770,150M690,40C770,46 820,96 826,160','#8a8a96',9)))
m('cto-debt','r',3.3,{.5:'the piece comes out',2.6:'its name'},'swipe@.5 whoosh-soft@1.2 stamp@2.6')(_debt)
arrow=lambda x,y,w,d,f,s,c: G(PG([(x,y-58),(x+d*w,y-58),(x+d*(w+62),y),(x+d*w,y+58),(x,y+58)],f,filter='url(#s2)'),T(x+d*w/2+d*8,y,s,66,c,room=330))
m('cto-build-or-buy','n',2.0,{.2:'build it',.9:'buy it',1.7:'the question'},'panel@.3 panel@1.0 pop@1.7')(lambda: (R(522,60,36,620,10,'url(#st)'),floor(680,340,740),E(540,56,30,14,'#d6d6de'),K([(.2,'transform:rotate(5deg);opacity:0','out'),(.6,E1)],arrow(560,200,360,1,'url(#w)','نصايبوه','#17171a'),o=(540,200)),K([(.9,'transform:rotate(-5deg);opacity:0','out'),(1.3,E1)],arrow(520,360,360,-1,'url(#r)','نشريوه','#fff'),o=(540,360)),
 pop(1.7,T(420,520,'؟',150),o=(420,520)),bust(280,520,150,'#d6d6de'),ic('code',750,340,110),ic('cart',330,220,110)))
dot=lambda x,y,f,r=26: C(x,y,r,f,stroke='#fff',stroke_width=7,filter='url(#s2)')
m('cto-git','g',3.2,{.45:'the red detour',1.2:'the mistake',2.0:'the way back',2.8:'today'},'swipe@.45 stamp@1.3 rewind@1.75 success@2.7',flip=True)(lambda: (L('M1160,470H60','#8a8a96',12),dr(.45,'M860,470C800,470 800,230 730,230H560C500,230 500,470 440,470','#FF3038',12,1.2),dr(2.0,'M330,470C290,470 290,300 230,300H140',GRN,12,.7),*[pop(t,dot(x,470,'#3a3a41'),o=(x,470)) for x,t in((940,.05),(860,.25),(640,1.2),(440,1.8),(330,2.1))],*[pop(t,dot(x,230,'url(#r)',30),o=(x,230)) for x,t in((720,.8),(580,1.2))],pop(2.6,dot(140,300,'url(#g)',36),o=(140,300)),
 T(940,550,'النهار 1',46,'#b4b4bc',room=240),pop(1.3,T(650,140,'الخطأ',62,'#FF3038',room=460),o=(650,140)),pop(2.0,T(440,550,'رجعنا',46,'#b4b4bc',room=360),o=(440,550)),pop(2.8,T(190,200,'دابا',68,GRN,room=260),o=(190,200))))
m('cto-friday','r',2.5,{.4:'the cover lifts',1.9:'the button is pressed'},'panel@.4 whoosh-soft@1.2 impact@1.9',rest=(0,1.1))(lambda: (P('M250,560H830L890,690H190Z','url(#k)',stroke='url(#ed)',stroke_width=3,filter='url(#sh)'),E(540,560,250,64,'#2a2a30',stroke='#8a8a96',stroke_width=6),K([(1.8,'transform:none','io'),(2.05,'transform:translate(0px,26px)','io'),(2.45,'transform:none')],P('M360,470V530A180,50 0 0 0 720,530V470Z','#8E0A10'),E(540,470,180,56,'url(#r)',filter='url(#gr)'),T(540,472,'DEPLOY',64,room=300)),
 K([(.4,'transform:translate(0px,150px)','io'),(1.2,'transform:none')],P('M330,240C330,20 750,20 750,240L742,300H338Z','#fff',opacity='.13',stroke='#fff',stroke_width=5),P('M372,220C380,120 440,90 490,82','none',stroke='#fff',stroke_width=12,stroke_linecap='round',opacity='.5')),
 K([(1.25,'opacity:0;transform:translate(90px,70px)','out'),(1.75,'opacity:1;transform:none','io'),(2.05,'opacity:1;transform:translate(0px,24px)','io'),(2.45,E1)],cur(690,486,2)),R(70,90,220,200,24,'url(#w)',filter='url(#s2)'),P('M70,140V114A24,24 0 0 1 94,90H266A24,24 0 0 1 290,114V140Z','url(#r)'),T(180,214,'الجمعة',54,'#17171a',room=190),L('M126,74V106M234,74V106','#8a8a96',12),*[K([(2.1,'opacity:0;transform:scale(.92)','out'),(2.45,E1)],L(q,'#FF3038',10),o=(540,480)) for q in('M280,430L220,400','M300,360L250,310','M800,430L860,400','M780,360L830,310')]))
def _juggling():
    out=[]
    def orb(p):      # up and over from hand to hand, then back low in front of the chest
        if p<.78: a=math.pi*(1+p/.78); return 540+300*math.cos(a),474+350*math.sin(a)
        u=(p-.78)/.22; return 840-600*u,474+150*math.sin(math.pi*u)
    for i,(n,f) in enumerate([('server','url(#k)'),('user','url(#k)'),('bug','url(#r)'),('money','url(#k)'),('chat','url(#k)')]):
        q=[(.2+k*.1,*orb((.6*(1-math.cos(math.pi*k/32))/2+i/5)%1)) for k in range(33)]; x0,y0=q[-1][1:]; out.append(K([(a,f'transform:translate({x-x0:.0f}px,{y-y0:.0f}px)','lin') for a,x,y in q],C(x0,y0,60,f,stroke='#d6d6de',stroke_width=4,filter='url(#s2)'),ic(n,x0,y0,66,'#fff','#fff' if f=='url(#r)' else DW.RED)))
    return (C(540,400,66,'#fff'),P('M420,720C420,590 460,500 540,500S660,590 660,720Z','#fff'),osc(1.1,'transform:translate(0px,0px)','transform:translate(0px,-10px)',L('M470,560C410,600 320,600 250,540','#fff',44)),osc(1.1,'transform:translate(0px,0px)','transform:translate(0px,10px)',L('M610,560C670,600 760,600 830,540','#fff',44)),*out)
m('cto-juggling','r',3.4,{},'whoosh-soft@.1')(_juggling)
plank=lambda x,t: K([(t,'opacity:0;transform:translate(0px,-44px)','out'),(t+.36,E1)],R(x,414,76,30,6,'url(#r)' if x==252+3*82 else '#d6d6de',filter='url(#s2)'),o=(x+38,430))
m('cto-bridge','g',3.6,{.2:'the planks land',2.1:'somebody crosses',3.6:'the product is there'},'click@.4 click@.95 click@1.5 whoosh-soft@2.1 success@3.6',flip=True)(lambda: (P('M-90,430H250L214,730H-90Z','url(#k)',stroke='#5a5a62',stroke_width=4),P('M1170,430H830L866,730H1170Z','url(#k)',stroke='#5a5a62',stroke_width=4),L('M250,380Q540,440 830,380M250,300Q540,370 830,300','#6a6a74',7),*[L(f'M{x},{y1}V{y2}','#6a6a74',6) for x,y1,y2 in[(250,280,430),(830,280,430),(395,330,416),(540,336,416),(685,330,416)]],*[plank(252+(6-i)*82,.2+i*.26) for i in range(7)],
 ic('bulb',950,240,150),T(956,370,'الفكرة',50,room=160),R(50,120,150,200,24,'url(#g)',filter='url(#gg)'),up(126,L('M92,222L116,248L160,194','#fff',16)),T(125,366,'المنتج',48,room=165),K([(2.1,'transform:translate(500px,0px)','io'),(3.6,'transform:none')],bust(310,316,92,'#fff',filter='url(#s2)'))))
def _team():
    seat=lambda i,f,t: (lambda x,y: pop(t,G(C(x,y,56,f,stroke='#fff',stroke_width=5,filter='url(#s2)'),C(x,y-14,17,'#fff'),P(f'M{x-32},{y+32}C{x-30},{y+6} {x+30},{y+6} {x+32},{y+32}A56,56 0 0 1 {x-32},{y+32}Z','#fff')),o=(x,y)))(*pol(400,360,278,90+45*i))
    return (C(400,360,190,'url(#kd)',stroke='#8a8a96',stroke_width=6,filter='url(#sh)'),C(400,360,150,'none',stroke='#3a3a41',stroke_width=4),*[C(*pol(400,360,278,90+45*i),50,'none',stroke='#4b4b54',stroke_width=5,stroke_dasharray='10 12') for i in range(8)],seat(0,'url(#r)',.1),*[seat(i,'url(#k)',t) for i,t in((1,.9),(7,1.0),(2,1.6),(6,1.7),(3,2.15),(5,2.25),(4,2.6))],
 *[K([(a,'opacity:0'),(a+.22,E1)]+([(b,E1,'hold'),(b+.01,'opacity:0;transform:none')] if b else []),T(400,360,s,170,c,room=250),o=(400,360)) for a,b,s,c in((.1,.9,'1','#FF3038'),(.9,1.6,'3','#fff'),(1.6,2.15,'5','#fff'),(2.15,None,'8','#fff'))],T(900,300,'من واحد',56,'#b4b4bc',room=290),pop(2.7,T(908,394,'لفريق',84,room=250),o=(900,394)))
m('cto-team','r',3.0,{.1:'1',.9:'3',1.6:'5',2.15:'8',2.7:'a team'},'pop@.1 pop@.9 pop@1.6 pop@2.15 success@2.7')(_team)
blaze=lambda x,y,s,p: osc(2.4*p,'transform:scale(1,1)','transform:scale(.95,1.07)',P(f'M{x},{y}C{x-60*s},{y-40*s} {x-30*s},{y-100*s} {x+4*s},{y-160*s}C{x+16*s},{y-100*s} {x+62*s},{y-50*s} {x},{y}Z','#FF3038',filter='url(#gr)'),P(f'M{x},{y}C{x-26*s},{y-20*s} {x-12*s},{y-50*s} {x+2*s},{y-84*s}C{x+10*s},{y-50*s} {x+28*s},{y-24*s} {x},{y}Z','#fff'),o=(x,y))
rack=lambda y: G(R(130,y,400,116,16,'url(#k)',stroke='#8a8a96',stroke_width=4),C(176,y+58,13,'#FF3038'),C(216,y+58,13,'#5a5a62'),*[R(280+i*44,y+34,24,48,6,'#0b0b0c') for i in range(5)])
m('cto-fire','r',3.2,{1.2:'the foam arrives'},'glitch@.05:-4 whoosh-big@1.2')(lambda: (rack(280),rack(410),rack(540),K([(1.6,'transform:none','io'),(3.2,'transform:scale(.62)')],blaze(200,290,1.0,.5),blaze(450,290,1.1,.44),blaze(330,296,1.6,.56),o=(330,290)),
 *[K([(0,'opacity:0;transform:translate(%dpx,%dpx) scale(.2)'%(660-x,330-y)),(.3,'opacity:.95'),(1.7+i%3*.2,'opacity:0;transform:translate(%dpx,%dpx) scale(1.3)'%(-40,(-1)**i*16))],C(x,y,40+i%3*10,'#fff'),o=(x,y),cyc=1.7+i%3*.2,start=1.2+i*.2) for i,(x,y) in enumerate([(520,280),(470,250),(560,320),(430,300),(500,220),(590,260)])],
 G(P('M800,270V240H900V270Z','#3a3a41'),R(770,268,160,392,60,'url(#rh)',filter='url(#s2)'),R(770,430,160,110,0,'#fff'),T(850,486,'CTO',62,'#17171a',room=140),L('M850,240V196M810,196H912','#8a8a96',18),L('M812,214C740,214 720,260 684,316','#3a3a41',22),PG([(706,290),(676,274),(640,318),(676,348)],'#17171a')),floor(660,80,1000)))
m('cto-chapter','r',1.85,{1.22:'the clapper hits'},'stamp@1.22:-3',rest=(.28,))(lambda: (G(R(190,270,700,390,24,'url(#k)',stroke='#8a8a96',stroke_width=4,filter='url(#sh)'),R(190,230,700,70,14,'#fff'),*[PG([(210+i*140,300),(270+i*140,300),(330+i*140,230),(270+i*140,230)],'#17171a') for i in range(4)],K([(.3,'transform:none','io'),(.85,'transform:rotate(-6deg)','in'),(1.25,'transform:rotate(8deg)')],G(R(190,150,700,70,14,'#fff'),*[PG([(270+i*140,220),(330+i*140,220),(270+i*140,150),(210+i*140,150)],'url(#r)') for i in range(4)],transform='rotate(-8 210 220)'),o=(210,220)),C(214,226,14,'#8a8a96'),
 T(540,392,'القصة',72,'#b4b4bc',room=420),pop(1.5,T(540,520,'1',190,room=260),o=(540,520)),bars(840,470,[150,110],14,44,'#4b4b54'),bars(240,470,[150,110],14,44,'#4b4b54',False),*[K([(1.28,'opacity:0;transform:scale(.9)','out'),(1.58,'opacity:1;transform:none')],L(q,'#fff',9),o=(880,130)) for q in('M930,120L980,90','M930,170L990,176','M900,80L922,30')],transform='translate(540 690) scale(.88) translate(-540 -690)'),))
m('cto-compass','g',3.2,{.2:'the needle swings',2.75:'it settles'},'whoosh-soft@.2 tick@1.1 success@2.8')(lambda: (C(540,370,310,'url(#st)',filter='url(#sh)'),C(540,370,278,'#0e0e10'),*[L('M{:.0f},{:.0f}L{:.0f},{:.0f}'.format(*pol(540,370,262,a),*pol(540,370,262-(34 if a%90==0 else 16),a)),'#fff' if a%90==0 else '#5a5a62',8 if a%90==0 else 5) for a in range(0,360,15)],P(seg(540,370,206,226,-74,-34),'url(#g)',filter='url(#gg)'),
 K([(.2,'transform:rotate(-150deg)','io'),(1.9,'transform:rotate(9deg)','io'),(2.7,'transform:none')],G(PG([(0,-196),(34,0),(-34,0)],'url(#r)',filter='url(#gr)'),PG([(0,196),(34,0),(-34,0)],'#fff'),PG([(0,-196),(34,0),(0,0)],'#000',opacity='.18'),transform='translate(540 370) rotate(36)'),o=(540,370)),C(540,370,24,'#b4b4bc'),C(540,370,9,'#17171a'),R(500,20,80,44,14,'none',stroke='#b4b4bc',stroke_width=12),pop(2.8,T(926,170,'منا',88,GRN,room=170),o=(926,170)),fade(2.8,L('M770,206L830,182',GRN,9))))
puller=lambda x,d,f: G(C(x,330,46,f),P(f'M{x-d*30},{392}L{x+d*52},{398}L{x+d*150},{560}L{x+d*84},{580}Z',f,stroke=f,stroke_width=16,stroke_linejoin='round'),L(f'M{x},410L{x-d*96},430M{x+d*6},440L{x-d*70},442',f,30),L(f'M{x+d*110},{560}L{x+d*60},{650}M{x+d*120},{560}L{x+d*190},{650}',f,36))
m('cto-fast-or-clean','r',3.0,{},'whoosh-soft@.1')(lambda: (K([(.1,'transform:none','io'),(1.0,'transform:translate(34px,0px)','io'),(2.1,'transform:translate(-24px,0px)','io'),(3.0,'transform:none')],L('M240,436H840','#b4b4bc',14),L('M240,436H840','#5a5a62',14,stroke_dasharray='6 22'),PG([(540,430),(500,500),(540,486),(580,500)],'url(#r)'),R(528,416,24,40,6,'#E3131B'),puller(262,-1,'#fff'),puller(818,1,'#E3131B')),L('M540,560V650','#fff',7,stroke_dasharray='14 14'),floor(666,40,1040),T(850,180,'السرعة',84,'#FF3038',room=380),T(230,180,'النقاوة',84,room=380),T(540,180,'؟',110,'#8a8a96')))

# the Arabic words in the drawings, for a video in English (move uses them by itself)
EN={'النجاح':'Success','الفشل':'Failure','الأخطاء':'Mistakes','السهر':'Late nights','شحال باقي؟':'How long left?','أول كليان':'First client','تخلص':'Paid','الفكرة 1':'Idea 1','الفكرة 2':'Idea 2','ربحنا':'We won','تعلمنا':'We learned','ربح':'Wins','خسارة':'Losses','المشروع':'The project',
 'دخلو':'Came in','تسجلو':'Signed up','خلصو':'Paid','هنا كيمشيو':'They leave here','خلص':'Pay','ماكيخدمش!':'Not working!','غير لـ':'Only for','كود واحد':'One code','تحلات':'Open','دابا':'Now','مشكل!':'Problem!','الكليان':'The client','ما شاف والو':'Saw nothing',
 'عاجل':'Breaking','أخبار التقنية':'Tech news','خبر اليوم':'Big story','الجواب':'Answer','سؤال':'Question','الأول':'First','فكرة':'Idea','3 حوايج':'3 results','فكرة وحدة':'One idea','الثمن':'The price','الهيب':'The hype','ومن بعد؟':'What next?','؟':'?','جديد':'New','الصغير':'The small one','الكبير':'The big one','حالة الخدمة':'Service status','طاحت!':'Down!',
 'القمة':'The top','البداية':'The start','كود':'Code','سيرفر':'Servers','توظيف':'Hiring','سوبور':'Support','كلشي':'Everything','أنا':'Me','من بعد':'Later','الدين':'Technical','التقني':'debt','نصايبوه':'Build it','نشريوه':'Buy it','النهار 1':'Day 1','الخطأ':'The mistake','رجعنا':'We went back','الجمعة':'Friday','الفكرة':'The idea','المنتج':'The product','من واحد':'From one','لفريق':'to a team','القصة':'Chapter','منا':'This way','السرعة':'Speed','النقاوة':'Quality'}
