"""Red Stage: the drawing kit. Small functions that return SVG text, the gradients and glows (DEFS), and the icon set.
Everything is drawn in a space of 1080 x 720 (redstage.py puts it on the stage). Black, white, greys and one red; green only for what is right. Never blue."""
import html, math, os, random, re

RED,GRN='#E3131B','#22C55E'
def at(k): return ''.join(f' {a.rstrip("_").replace("_","-")}="{v}"' for a,v in k.items() if v is not None)
def G(*b,**k): return f'<g{at(k)}>'+''.join(b)+'</g>'
def P(d,fill='none',**k): return f'<path d="{d}" fill="{fill}"{at(k)}/>'
def L(d,c='#fff',w=6,**k): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="{k.pop("cap","round")}" stroke-linejoin="round"{at(k)}/>'
def R(x,y,w,h,r=0,fill='url(#k)',**k): return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}"{at(k)}/>'
def C(x,y,r,fill='#fff',**k): return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{at(k)}/>'
def E(x,y,rx,ry,fill='#fff',**k): return f'<ellipse cx="{x:g}" cy="{y:g}" rx="{rx:g}" ry="{ry:g}" fill="{fill}"{at(k)}/>'
def PG(pts,fill,**k): return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="{fill}"{at(k)}/>'
AR=re.compile('[\u0600-\u06ff]')
FONT={'main':'Cairo','accent':'Aref Ruqaa','mono':'JetBrains Mono','wm':900,'wa':700}      # set by the builder: one style per video
def T(x,y,s,size,fill='#fff',f=None,w=None,a='middle',**k):
    """text centred on (x,y). f='sf': the accent serif, f='mono': code. Arabic text runs right to left, so a='start' is its right edge"""
    ar=bool(AR.search(s)); fam=FONT[{'sf':'accent','mono':'mono'}.get(f,'main')]
    w=w or (FONT['wa'] if f=='sf' else 700 if f else FONT['wm']); dy=.36 if not ar else (.30 if f=='sf' else .34)
    return f'<text x="{x:g}" y="{y+dy*size:.1f}" font-family="{fam}" font-weight="{w}" font-size="{size:g}" fill="{fill}" text-anchor="{a}"{" direction=%srtl%s"%(chr(34),chr(34)) if ar else ""}{at(k)}>{html.escape(s)}</text>'
def TW(s,size):   # rough width of a text
    return sum((.27 if c in ' .:،؟!il1' else .30 if c in 'ارزودذأإآ' else .62) for c in s)*size
def pill(x,y,s,size,fill='url(#r)',col='#fff',pad=None,r=None,glow='url(#gr)',w=None,**k):
    h=size*1.72; w=w or TW(s,size)+2*(pad or size*.7); return G(R(x-w/2,y-h/2,w,h,r if r is not None else h*.26,fill,filter=glow),R(x-w/2+2,y-h/2+2,w-4,h*.45,(r if r is not None else h*.26)-2,'url(#gl)'),T(x,y,s,size,col),**k)
def panel(x,y,w,h,r=28,fill='url(#k)',**k): return R(x,y,w,h,r,fill,stroke='url(#ed)',stroke_width=2.5,filter='url(#sh)',**k)
def bars(x,y,ws,h=14,gap=36,fill='#5a5a62',rtl=True): return ''.join(R(x-w if rtl else x,y+i*gap,w,h,h/2,fill) for i,w in enumerate(ws))
def rot(x,y,a,*b,s=1,**k): return G(*b,transform=f'translate({x} {y}) rotate({a}) scale({s})',**k)
def bust(x,y,s,fill='#fff',**k): return G(C(x,y,.31*s,fill),P(f'M{x-.62*s:.1f},{y+1.02*s:.1f}C{x-.62*s:.1f},{y+.6*s:.1f} {x-.36*s:.1f},{y+.4*s:.1f} {x:.1f},{y+.4*s:.1f}S{x+.62*s:.1f},{y+.6*s:.1f} {x+.62*s:.1f},{y+1.02*s:.1f}Z',fill),**k)
ISO={'k':('#55555e','#303036','#1b1b1f'),'r':('#FF555B','#DA161E','#8E0A10'),'g':('#4ade80','#17a34a','#0b6b30'),'w':('#ffffff','#d6d6de','#9d9da9'),'d':('#3a3a41','#222226','#121214'),'rd':('#7d161b','#560b0f','#350508')}
def pt(cx,cy,u,v): return (cx+(u-v)*.866,cy+(u+v)*.5)
def iso(cx,cy,w,d,h,c='k',edge=True,**k):
    """box: (cx,cy) = middle of the top face, w runs down-right, d down-left"""
    t,l,r=ISO[c] if isinstance(c,str) else c; a,b,q,z=(pt(cx,cy,-w/2,-d/2),pt(cx,cy,w/2,-d/2),pt(cx,cy,w/2,d/2),pt(cx,cy,-w/2,d/2)); dn=lambda p:(p[0],p[1]+h)
    s=dict(stroke_linejoin='round',stroke_width=3)
    return G(PG([z,q,dn(q),dn(z)],l,stroke=l,**s),PG([q,b,dn(b),dn(q)],r,stroke=r,**s),PG([a,b,q,z],t,stroke=t,**s),(L(f'M{z[0]:.1f},{z[1]:.1f}L{q[0]:.1f},{q[1]:.1f}L{b[0]:.1f},{b[1]:.1f}','rgba(255,255,255,.4)',2) if edge else ''),**k)
def face(cx,cy,w,d,side,*b):
    """draw on a face of that box; (0,0) = its top left corner"""
    x,y=pt(cx,cy,-w/2,d/2) if side=='l' else pt(cx,cy,w/2,d/2) if side=='r' else pt(cx,cy,-w/2,-d/2)
    m={'l':'.866 .5 0 1','r':'.866 -.5 0 1','t':'.866 .5 -.866 .5'}[side]; return G(*b,transform=f'matrix({m} {x:.1f} {y:.1f})')
def pol(cx,cy,r,a): a=math.radians(a); return cx+r*math.cos(a),cy+r*math.sin(a)
def seg(cx,cy,r1,r2,a0,a1):
    b=1 if a1-a0>180 else 0; p=[pol(cx,cy,r2,a0),pol(cx,cy,r2,a1),pol(cx,cy,r1,a1),pol(cx,cy,r1,a0)]
    return f'M{p[0][0]:.1f},{p[0][1]:.1f}A{r2},{r2} 0 {b} 1 {p[1][0]:.1f},{p[1][1]:.1f}L{p[2][0]:.1f},{p[2][1]:.1f}A{r1},{r1} 0 {b} 0 {p[3][0]:.1f},{p[3][1]:.1f}Z'
def line(pts): return 'M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)
def rough(x,y,w,h,seed=1,n=14,j=5):
    r=random.Random(seed); a=[(x+w*i/n,y+r.uniform(-j,j)) for i in range(n+1)]; b=[(x+w*i/n,y+h+r.uniform(-j,j)) for i in range(n,-1,-1)]; a[0]=(x-r.uniform(2,14),a[0][1]); b[0]=(x+w+r.uniform(2,16),b[0][1]); return line(a+b)+'Z'
def IMG(n,x,y,w,h,fit='xMidYMid meet',**k): return f'<image href="@@{n}@@" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" preserveAspectRatio="{fit}"{at(k)}/>'
def burst(x,y,s,c='#D97757'): return G(''.join(f'<line x1="0" y1="{-16 if q%2 else -18}" x2="0" y2="{-45 if q%2 else -41}" transform="rotate({q*30})"/>' for q in range(12)),C(0,0,17,c,stroke='none'),transform=f'translate({x} {y}) scale({s/100})',stroke=c,stroke_width='7.5',stroke_linecap='round')
# new icon set: thick white shapes, one red part, no part touches another
W_,R_='W','A'
def st(d,c=W_,w=2.5): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def fl(d,c=W_): return f'<path d="{d}" fill="{c}" fill-rule="evenodd"/>'
def ci(x,y,r,c=W_): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def rr(x,y,w,h,r): return f'M{x+r},{y}H{x+w-r}A{r},{r} 0 0 1 {x+w},{y+r}V{y+h-r}A{r},{r} 0 0 1 {x+w-r},{y+h}H{x+r}A{r},{r} 0 0 1 {x},{y+h-r}V{y+r}A{r},{r} 0 0 1 {x+r},{y}Z'
def hole(x,y,r): return f'M{x-r},{y}A{r},{r} 0 1 0 {x+r},{y}A{r},{r} 0 1 0 {x-r},{y}Z'
def rh(x,y,w,h): return f'M{x},{y}V{y+h}H{x+w}V{y}Z'
def KEY(x,y): return f'M{x},{y-1.8}A1.8,1.8 0 0 1 {x+.9},{y+1.55}L{x+1.3},{y+4.2}H{x-1.3}L{x-.9},{y+1.55}A1.8,1.8 0 0 1 {x},{y-1.8}Z'
I={
'user':ci(12,6.8,4.4,R_)+fl('M3 21.6C3 16.4 6.7 13.2 12 13.2S21 16.4 21 21.6Z'),
'cart':st('M2 3.6H4.6L5.4 6.6')+fl('M6 6.4H22L19.8 15.2H8.2Z')+ci(9.8,19.6,2,R_)+ci(18,19.6,2,R_),
'mail':fl('M2 8.6L12 15.2L22 8.6V18.2A1.8,1.8 0 0 1 20.2,20H3.8A1.8,1.8 0 0 1 2,18.2Z')+fl('M3.6 4H20.4A1.6,1.6 0 0 1 21.9,5.9L12 12.4L2.1 5.9A1.6,1.6 0 0 1 3.6,4Z',R_),
'doc':fl('M5.6 2H12.4V9.4H19.8V20.4A1.6,1.6 0 0 1 18.2,22H5.6A1.6,1.6 0 0 1 4,20.4V3.6A1.6,1.6 0 0 1 5.6,2Z'+rh(7.4,12.6,9,1.7)+rh(7.4,16.4,6,1.7))+fl('M14.6 2.2L19.6 7.2H14.6Z',R_),
'check':st('M3.6 13L9.4 18.8L20.4 6','G',3.6),
'x':st('M5 5L19 19M19 5L5 19',R_,3.6),
'play':st('M12 2.4A9.6,9.6 0 1 1 11.99 2.4Z')+fl('M9.4 7.4L17 12L9.4 16.6Z',R_),
'chat':fl('M4 3H20A2,2 0 0 1 22,5V15.6A2,2 0 0 1 20,17.6H11.4L6.4 22V17.6H4A2,2 0 0 1 2,15.6V5A2,2 0 0 1 4,3Z'+hole(7.2,10.3,1.9)+hole(12,10.3,1.9)+hole(16.8,10.3,1.9))+ci(7.2,10.3,1.05,R_)+ci(12,10.3,1.05,R_)+ci(16.8,10.3,1.05,R_),
'bolt':fl('M14.6 1.6L4.4 12.8H11.7Z')+fl('M12.5 11.2H19.8L9.6 22.4Z',R_),
'clock':st('M12 2.6A9.4,9.4 0 1 1 11.99 2.6Z')+st('M12 7.2V12L15.6 14.4',R_,2.3),
'pen':fl('M18.3 2.3L21.7 5.7L19.6 7.8L16.2 4.4Z')+fl('M15.5 5.1L18.9 8.5L11.4 16L8 12.6Z')+fl('M7 13.6L10.4 17L2.6 21.4Z',R_),
'list':ci(4,5.4,2,R_)+ci(4,12,2,R_)+ci(4,18.6,2,R_)+st('M9.4 5.4H20.6M9.4 12H20.6M9.4 18.6H16.6',W_,3),
'folder':fl('M2 10.6H22L20.4 20H3.6Z')+fl('M3.2 8.2V5.2A1.6,1.6 0 0 1 4.8,3.6H9.4L11.8 5.8H19.2A1.6,1.6 0 0 1 20.8,7.4V8.2Z',R_),
'voice':fl('M2.4 8.8V15.2H6.6L12.4 20.4V3.6L6.6 8.8Z')+st('M16 8.6A4.8,4.8 0 0 1 16 15.4M19 5.2A9.4,9.4 0 0 1 19 18.8',R_,2.4),
'calendar':fl('M2.6 11H21.4V19.6A2,2 0 0 1 19.4,21.6H4.6A2,2 0 0 1 2.6,19.6Z'+rh(6,13.6,3,3)+rh(10.6,13.6,3,3))+fl('M4.6 4.4H19.4A2,2 0 0 1 21.4,6.4V8.6H2.6V6.4A2,2 0 0 1 4.6,4.4Z',R_)+st('M7.6 2V2.2M16.4 2V2.2',W_,2.2),
'target':st('M12 2.4A9.6,9.6 0 1 1 11.99 2.4Z',W_,2.4)+st('M12 7A5,5 0 1 1 11.99 7Z',W_,2.2)+ci(12,12,1.7,R_),
'star':fl('M11.3 1.9V18.3L5.4 21.4L6.5 14.8L1.7 10.1L8.3 9.1Z')+fl('M12.7 1.9V18.3L18.6 21.4L17.5 14.8L22.3 10.1L15.7 9.1Z',R_),
'money':fl(rr(1.4,3.6,21.2,13,2)+hole(12,10.1,3.5)+hole(5.2,10.1,1.25)+hole(18.8,10.1,1.25))+ci(12,10.1,2,R_)+st('M4.4 20.2H19.6',R_,2.4),
'question':st('M7.4 8.2A4.7,4.7 0 1 1 14.4 12.2C12.7 13.2 12 14 12 15.6',W_,3.2)+ci(12,20.4,2,R_),
'server':fl(rr(2.6,3,18.8,8,2)+hole(7,7,2)+rh(11,6.2,7,1.6))+fl(rr(2.6,13,18.8,8,2)+hole(7,17,2)+rh(11,16.2,7,1.6))+ci(7,7,1.15,R_)+ci(7,17,1.15,R_),
'shield':fl('M11.3 1.8L3 5V11.4C3 16.4 6.4 20 11.3 22.2Z')+fl('M12.7 1.8L21 5V11.4C21 16.4 17.6 20 12.7 22.2Z',R_),
'lock':st('M7 9V7A5,5 0 0 1 17 7V9')+fl(rr(3.6,11.2,16.8,11,2.2)+KEY(12,15.6),R_),
'globe':st('M12 2.4A9.6,9.6 0 1 1 11.99 2.4Z',W_,2.3)+st('M12 2.6C6.6 7.6 6.6 16.4 12 21.4M12 2.6C17.4 7.6 17.4 16.4 12 21.4',W_,2)+st('M5.6 12H18.4',R_,1.9),
'bug':st('M6.6 12.2L3 9.6M6.4 15.8H2M6.9 18.8L3.6 21.6M17.4 12.2L21 9.6M17.6 15.8H22M17.1 18.8L20.4 21.6M9.8 4.4L8.2 1.8M14.2 4.4L15.8 1.8',W_,1.9)+fl('M11.6 9.6V22C8.8 21.8 7.2 18.4 7.2 15.4C7.2 12.2 8.6 9.8 11.6 9.6Z',R_)+fl('M12.4 9.6V22C15.2 21.8 16.8 18.4 16.8 15.4C16.8 12.2 15.4 9.8 12.4 9.6Z',R_)+fl('M7.8 8.4C7.8 5.8 9.5 4 12 4S16.2 5.8 16.2 8.4Z'),
'gov':fl('M12 1.8L22 7.6H2Z',R_)+st('M5.4 11V17M12 11V17M18.6 11V17',W_,3)+st('M3.4 21H20.6',W_,2.8),
'code':st('M7.4 6L1.9 12L7.4 18M16.6 6L22.1 12L16.6 18',W_,2.8)+st('M13.8 4L10.2 20',R_,2.6),
'bulb':fl('M12 1.8A7.4,7.4 0 0 1 16.6 15C15.8 15.6 15.6 16.2 15.6 16.8H8.4C8.4 16.2 8.2 15.6 7.4 15A7.4,7.4 0 0 1 12 1.8Z')+st('M9.2 19.4H14.8M10.6 22.2H13.4',R_,2),
'app':fl(rr(2.4,2.4,8.6,8.6,2.2))+fl(rr(13,2.4,8.6,8.6,2.2))+fl(rr(2.4,13,8.6,8.6,2.2))+fl(rr(13,13,8.6,8.6,2.2),R_)}
def ic(n,x,y,s,w='#fff',r=RED,**k): return G(I[n].replace('"W"',f'"{w}"').replace('"A"',f'"{r}"').replace('"G"',f'"{GRN}"'),transform=f'translate({x-s/2:.1f} {y-s/2:.1f}) scale({s/24:.3f})',**k)
def grad(i,stops,d='v'):
    x={'v':'x1="0" y1="0" x2="0" y2="1"','h':'x1="0" y1="0" x2="1" y2="0"','d':'x1="0" y1="0" x2="1" y2="1"'}.get(d); s=''.join(f'<stop offset="{o}" stop-color="{c}"{f" stop-opacity={chr(34)}{a}{chr(34)}" if a!=1 else ""}/>' for o,c,a in[(t+(1,))[:3] for t in stops])
    return f'<linearGradient id="{i}" {x}>{s}</linearGradient>' if x else f'<radialGradient id="{i}" {d}>{s}</radialGradient>'
def drop(i,c,b,o,dy=0): return f'<filter id="{i}" x="-60%" y="-60%" width="220%" height="220%"><feDropShadow dx="0" dy="{dy}" stdDeviation="{b}" flood-color="{c}" flood-opacity="{o}"/></filter>'
DEFS={**{i:grad(i,s,d) for i,s,d in[
 ('k',[(0,'#3b3b42'),(1,'#17171a')],'v'),('kd',[(0,'#242428'),(1,'#0d0d0f')],'v'),('ed',[(0,'#fff',.42),(1,'#fff',.08)],'v'),('r',[(0,'#FF3038'),(1,'#B00D14')],'v'),('rd',[(0,'#7d1217'),(1,'#3d0609')],'v'),
 ('g',[(0,'#34d673'),(1,'#0F8A3F')],'v'),('w',[(0,'#ffffff'),(1,'#cfcfd8')],'v'),('gl',[(0,'#fff',.34),(1,'#fff',.02)],'v'),('st',[(0,'#3a3a40'),(.22,'#f1f1f5'),(.5,'#9a9aa5'),(.8,'#4b4b53'),(1,'#1c1c20')],'h'),
 ('rh',[(0,'#6a070c'),(.28,'#ff5a60'),(.55,'#d8141c'),(1,'#5c060a')],'h'),('gh',[(0,'#0a5527'),(.28,'#6ee7a0'),(.55,'#1fb155'),(1,'#0a4f24')],'h'),('kh',[(0,'#141417'),(.28,'#6a6a74'),(.55,'#34343a'),(1,'#101012')],'h'),
 ('fr',[(0,'#FF3038',.75),(1,'#FF3038',0)],'v'),('fw',[(0,'#fff',.55),(1,'#fff',0)],'v'),('fg',[(0,'#22C55E',.6),(1,'#22C55E',0)],'v'),
 ('Lw',[(0,'#fff',.20),(1,'#fff',0)],'cx=".5" cy=".5" r=".5"'),('Lr',[(0,'#E3131B',.42),(1,'#E3131B',0)],'cx=".5" cy=".5" r=".5"'),('Lg',[(0,'#22C55E',.34),(1,'#22C55E',0)],'cx=".5" cy=".5" r=".5"'),
 ('ball',[(0,'#7a7a85'),(.45,'#2e2e34'),(1,'#0e0e10')],'cx=".36" cy=".28" r=".75"'),('ballr',[(0,'#ff8a8e'),(.4,'#e3131b'),(1,'#5c060a')],'cx=".36" cy=".28" r=".78"'),('ballg',[(0,'#a7f3c4'),(.4,'#22c55e'),(1,'#0a4f24')],'cx=".36" cy=".28" r=".78"'),('ballw',[(0,'#fff'),(.55,'#dcdce4'),(1,'#7f7f8c')],'cx=".36" cy=".28" r=".78"')]},
 'gr':drop('gr','#ff1f28',20,.6),'gg':drop('gg','#22C55E',20,.55),'gw':drop('gw','#ffffff',16,.45),'sh':drop('sh','#000',18,.75,16),'s2':drop('s2','#000',7,.7,7),
 'b3':'<filter id="b3" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>','b8':'<filter id="b8" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="8"/></filter>','b20':'<filter id="b20" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="20"/></filter>',
 'ink':'<filter id="ink" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".055" numOctaves="3" seed="4" result="n"/><feColorMatrix in="n" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -8 6.0" result="m"/><feComposite in="SourceGraphic" in2="m" operator="in"/></filter>'}
# --- things several drawings share
i3=lambda n,x,y,s,**k: IMG(n,x-s/2,y-s/2,s,s,**k)      # a picture of a 3D object from pics/
paper=lambda x,y,w,h,r=10,**k: R(x,y,w,h,r,'url(#w)',filter='url(#sh)',**k)
def disc(x,y,r,fill='url(#ball)',glow=None): return C(x,y,r,fill,filter=glow or 'url(#s2)',stroke='rgba(255,255,255,.28)',stroke_width=2)+E(x-r*.12,y-r*.52,r*.56,r*.26,'#fff',opacity='.16')
heart='M0,30C-52,-4 -44,-44 -20,-44C-8,-44 0,-34 0,-26C0,-34 8,-44 20,-44C44,-44 52,-4 0,30Z'
ok=lambda x,y,r=30: C(x,y,r,'url(#ballg)')+L(f'M{x-r*.42:.1f},{y+r*.04:.1f}L{x-r*.1:.1f},{y+r*.36:.1f}L{x+r*.46:.1f},{y-r*.34:.1f}','#fff',r*.22)
no=lambda x,y,r=30: C(x,y,r,'url(#ballr)')+L(f'M{x-r*.36:.1f},{y-r*.36:.1f}L{x+r*.36:.1f},{y+r*.36:.1f}M{x+r*.36:.1f},{y-r*.36:.1f}L{x-r*.36:.1f},{y+r*.36:.1f}','#fff',r*.24)
bad=lambda x,y,r=30: C(x,y,r,'url(#ballw)')+L(f'M{x-r*.36:.1f},{y-r*.36:.1f}L{x+r*.36:.1f},{y+r*.36:.1f}M{x+r*.36:.1f},{y-r*.36:.1f}L{x-r*.36:.1f},{y+r*.36:.1f}','#D3141C',r*.26)      # the cross that also reads on red
def sw(x,y,w,h,s): return P(rough(x,y,w,h,s),'#fff')+P(rough(x+10,y+h*.12,w-24,h*.16,s+1,j=2),'#fff',opacity='.5')
pen=lambda x,y,a,c='url(#rh)': rot(x,y,a,R(-34,-330,68,240,16,c),R(-34,-150,68,20,0,'#2a0305',opacity='.5'),P('M-34,-92H34L22,-44H-22Z','#1b1b1f'),P('M-17,-46H17L13,-4L-13,8Z','#f4f4f7'),filter='url(#sh)')
def leaf(x,y,a,n): return rot(x,y,a,paper(-88,-120,176,250,14),ic(n,0,-34,104,'#26262b'))
def pin(x,y,n,on=True,s=1): return G(E(0,4,26,9,'#000',opacity='.6'),P('M0,0C-14,-34 -44,-52 -44,-88A44,44 0 0 1 44,-88C44,-52 14,-34 0,0Z','url(#w)' if on else 'url(#k)',stroke='#0a0a0c',stroke_width=3),T(0,-88,n,56,'#B00D14' if on else '#d0d0d8',w=900),transform=f'translate({x:.0f} {y:.0f}) scale({s})')
LB='M12 5A3,3 0 1 0 6.003 5.125A4,4 0 0 0 3.477 10.895A4,4 0 0 0 4.033 17.483A4,4 0 1 0 12 18Z'
GB='M8.7 13.4A4.6,4.6 0 0 0 12 9.4M6 5.1C6 6.9 7.4 7.8 9 7.2M3.5 10.9C4.6 10 6.5 10.2 7 12M4 17.5C5.8 17.6 6.9 16.6 6.9 15M8.8 19.4C8.5 17.6 9.8 16.4 12 16.8M9.6 3.9C9.4 4.9 9.9 5.6 10.8 5.9'
def half(f,dk,gv,m): return G(P(LB,dk,transform='translate(0 .75)'),P(LB,f),L(GB,gv,.62),L('M4.9 8.2C4.6 6.4 5.6 5 6.6 4.5M4.1 15.4C3.4 14.2 3.5 13 4 12.2','#fff',.4,opacity='.55'),transform=('translate(-.35 0)' if m>0 else 'translate(24.35 0) scale(-1 1)'))
clipd=lambda a='#E3131B',b='#5c060a',hi='#ff9a9d': G(L('M504,84V226A40,40 0 0 0 584,226V74A58,58 0 0 0 468,74V236',b,20,transform='translate(5 7)'),L('M504,84V226A40,40 0 0 0 584,226V74A58,58 0 0 0 468,74V236',a,18),L('M500,86V222M580,222V76',hi,5),filter='url(#gr)')
# --- the icons for real 3D: W white, A red, G green, D dark
dot=lambda x,y,r,c=R_: fl('M'+'L'.join(f'{x+r*math.cos(k*math.pi/20):.3f},{y+r*math.sin(k*math.pi/20):.3f}' for k in range(40))+'Z',c)
V3={'doc':fl('M5.6 2H12.2V9.6H19.8V20.4A1.6,1.6 0 0 1 18.2,22H5.6A1.6,1.6 0 0 1 4,20.4V3.6A1.6,1.6 0 0 1 5.6,2Z'+rh(6.8,11.9,10.2,3)+rh(6.8,16.2,7.2,3))+fl('M14.8 2.2L19.6 7H14.8Z',R_)+fl(rr(7.5,12.6,8.8,1.6,.3),'D')+fl(rr(7.5,16.9,5.8,1.6,.3),'D'),
 'calendar':fl('M2.6 11.2H21.4V19.6A2,2 0 0 1 19.4,21.6H4.6A2,2 0 0 1 2.6,19.6Z'+rh(5.2,13.6,4.4,4.4)+rh(11,13.6,4.4,4.4))+fl('M4.6 4.4H19.4A2,2 0 0 1 21.4,6.4V8.6H2.6V6.4A2,2 0 0 1 4.6,4.4Z',R_)+st('M7.6 1.9V2.2M16.4 1.9V2.2',W_,2.2)+fl(rr(5.9,14.3,3,3,.4),'D')+fl(rr(11.7,14.3,3,3,.4),'D'),
 'server':''.join(fl(rr(2.6,y,18.8,8.2,2)+hole(7,y+4.1,2.3)+rh(10.8,y+2.4,8.2,3.4))+dot(7,y+4.1,1.5)+fl(rr(11.5,y+3.1,6.8,2,.5),'D') for y in(2.6,13.2)),
 'target':st('M12 2.4A9.6,9.6 0 1 1 11.99 2.4Z',W_,2.4)+st('M12 7A5,5 0 1 1 11.99 7Z',W_,2)+dot(12,12,1.9),
 'question':st('M7.4 8.2A4.7,4.7 0 1 1 14.4 12.2C12.7 13.2 12 14 12 15.6',W_,3.2)+dot(12,20.6,2),
 'chat':fl('M4 3H20A2,2 0 0 1 22,5V15.6A2,2 0 0 1 20,17.6H11.4L6.4 22V17.6H4A2,2 0 0 1 2,15.6V5A2,2 0 0 1 4,3Z'+hole(7,10.3,2.1)+hole(12,10.3,2.1)+hole(17,10.3,2.1))+dot(7,10.3,1.35)+dot(12,10.3,1.35)+dot(17,10.3,1.35),
 'user':dot(12,6.4,4.4)+fl('M3 21.8C3 16.8 6.7 13.6 12 13.6S21 16.8 21 21.8Z'),
 'cart':st('M2 3.6H4.6L5.4 6.6')+fl('M6 6.4H22L19.8 15H8.2Z')+dot(9.8,20,2)+dot(18,20,2),
 'list':dot(3.4,5,1.9)+dot(3.4,12,1.9)+dot(3.4,19,1.9)+st('M10.2 5H21M10.2 12H21M10.2 19H17',W_,2.8),
 'voice':fl('M1.8 8.8V15.2H6L11.6 20.4V3.6L6 8.8Z')+st('M16.2 8.6A4.8,4.8 0 0 1 16.2 15.4M20 5.2A9.4,9.4 0 0 1 20 18.8',R_,2.1),
 'money':fl(rr(1.4,3,21.2,13,2)+hole(12,9.5,3.7)+hole(5.2,9.5,1.25)+hole(18.8,9.5,1.25))+dot(12,9.5,2.5)+st('M4.4 20.6H19.6',R_,2.4),
 'app':fl(rr(2.2,2.2,8.2,8.2,2.2))+fl(rr(13.6,2.2,8.2,8.2,2.2))+fl(rr(2.2,13.6,8.2,8.2,2.2))+fl(rr(13.6,13.6,8.2,8.2,2.2),R_),
 'bulb':fl('M12 1.8A7.4,7.4 0 0 1 16.6 15C15.8 15.6 15.6 16.2 15.6 16.6H8.4C8.4 16.2 8.2 15.6 7.4 15A7.4,7.4 0 0 1 12 1.8Z')+st('M9.4 19.6H14.6M10.8 22.6H13.2',R_,1.8)}
ICON3D={**I,**V3}
