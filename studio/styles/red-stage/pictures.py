"""Red Stage: ready pictures. Each one tells one idea; K.pic(...) puts it on the stage, moves it and swaps its words.
D[name] = the parts of the drawing, from back to front. MOVE[name] (at the end) = how each part comes in."""
import random as _r
from drawings import *

D,TONE={},{}
def d(n,tone,*b): D[n]=list(b); TONE[n]=tone

# --- security and code -------------------------------------------------------------------
def fig(x,y,s,c,**k): return G(C(0,-150,27,c),P('M-40,-112Q0,-128 40,-112L48,-20L34,-18L30,-70L32,96H8L0,-6L-8,96H-32L-30,-70L-34,-18L-48,-20Z',c,stroke=c,stroke_width=8,stroke_linejoin='round'),transform=f'translate({x} {y}) scale({s})',**k)
# login: the door is open, somebody walks in
d('login-window','n',R(0,560,1080,160,0,'#0b0b0d'),'<g transform="translate(140 0)">',R(388,60,304,504,10,'#2c2c32'),R(404,76,272,488,4,'#FF3038'),R(404,76,272,488,4,'url(#dw)'),'<radialGradient id="dw" cx=".5" cy=".55" r=".6"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".45" stop-color="#ff7b80" stop-opacity=".9"/><stop offset="1" stop-color="#E3131B" stop-opacity="0"/></radialGradient>',
 P('M404,564H676L820,720H20Z','url(#fr)',filter='url(#b8)'),P('M524,566H560L540,720H380Z','#000',opacity='.7',filter='url(#b8)'),fig(542,466,1.02,'#0a0a0c'),
 G(P('M676,76L872,24V640L676,564Z','url(#k)',stroke='#77777f',stroke_width=3),P('M872,24L888,30V644L872,640Z','#0c0c0e'),P('M706,110L842,78V270L706,284Z','none',stroke='rgba(255,255,255,.14)',stroke_width=4),P('M706,360L842,366V590L706,540Z','none',stroke='rgba(255,255,255,.14)',stroke_width=4),C(706,326,17,'url(#ballw)'),filter='url(#sh)'),
 '</g>',G(R(60,150,390,330,30,'#0a0a0c',transform='translate(0 10)'),R(60,150,390,330,30,'url(#k)',stroke='url(#ed)',stroke_width=2.5),T(255,212,'Password',60,'#fff',w=700),R(92,262,326,84,18,'#0b0b0d',stroke='#8e8e99',stroke_width=3,stroke_dasharray='10 9'),R(118,282,6,44,3,'#8e8e99'),R(92,368,326,84,18,'url(#r)'),T(255,410,'OPEN',50),filter='url(#sh)'))
# PHP cube
def cube(crack=True,x=540,y=190,s=330):
    o=[E(x,y+s*1.0+110,360,60,'#000',opacity='.8',filter='url(#b20)'),iso(x,y,s,s,s*.92,'k')]
    o+=[face(x,y,s,s,'l',T(s/2,s*.46,'PHP',132,'#fff')),face(x,y,s,s,'r',T(s/2,s*.46,'PHP',132,'#8e8e99'))]
    return ''.join(o)
CR='M452,118L500,182L470,232L540,300L498,370L560,430L516,496L556,560L540,656'
def crack(c1='#ff3038',c2='#fff',w=30): return G(L(CR,'#1a0203',w+14),L(CR,c1,w),L('M470,232L392,262L350,250M498,370L420,398L396,450M560,430L650,410L700,440M540,300L620,270','#1a0203',18),L('M470,232L392,262L350,250M498,370L420,398L396,450M560,430L650,410L700,440M540,300L620,270',c1,10),L(CR,c2,w*.36),filter='url(#gr)')
d('cracked-block','r',cube(),crack(),*[iso(x,y,s,s,s*.9,'d') for x,y,s in[(190,470,44),(248,560,28),(880,500,50),(820,590,30),(160,250,26),(930,300,30),(330,640,24)]],C(500,180,60,'#ff3038',opacity='.25',filter='url(#b20)'))
# seventy percent: the globe fills up
d('seven-sites-of-ten','r','<clipPath id="gb"><circle cx="540" cy="360" r="286"/></clipPath>',C(540,360,300,'#0a0a0c',filter='url(#gr)'),C(540,360,286,'url(#ball)'),
 G(P('M240,250C330,206 420,206 540,248S750,294 840,246V660H240Z','#8E0A10'),P('M240,262C330,310 420,310 540,262S750,218 840,264V660H240Z','url(#r)'),clip_path='url(#gb)'),
 G(*[E(540,360,rx,286,'none',stroke='#fff',stroke_width=4,opacity='.42') for rx in(110,212)],L('M540,74V646M254,360H826M290,218H790M290,502H790','#fff',4,opacity='.42'),clip_path='url(#gb)'),C(540,360,286,'none',stroke='#fff',stroke_width=9),E(440,180,120,54,'#fff',opacity='.16',transform='rotate(-28 440 180)'),
 G(T(540,378,'70%',230,'#fff',w=900),filter='url(#sh)'))
# sites switched off: the building is dark, its plug is out
cols=''.join(R(x,262,58,250,4,'url(#kh)')+R(x-10,248,78,18,4,'#4b4b54')+R(x-10,506,78,18,4,'#4b4b54') for x in(250,362,474,586,698))
d('sites-switched-off','r',G(P('M170,226L503,60L836,226Z','url(#k)',stroke='#77777f',stroke_width=3),P('M270,204L503,92L736,204Z','#101012'),R(180,226,646,24,4,'#4b4b54'),R(200,250,606,274,0,'#0a0a0c'),cols,R(170,524,666,30,4,'#3a3a41'),R(140,554,726,32,4,'#2a2a2f'),R(110,586,786,34,4,'#1d1d21'),filter='url(#sh)'),ic('globe',503,162,70,'#5a5a63','#5a5a63'),
 rot(503,384,-5,G(R(-330,-74,660,148,20,'#16090a',stroke='#FF3038',stroke_width=9),filter='url(#gr)'),G(T(0,2,'OFFLINE',128,'#ff4a50',w=900),filter='url(#gr)')),
 L('M850,604C930,660 1030,640 1010,560C1004,520 1000,520 986,490','#8b8b96',15),rot(966,440,-28,R(-46,-60,92,84,16,'url(#w)'),R(-30,-104,14,48,4,'url(#st)'),R(16,-104,14,48,4,'url(#st)')),L('M906,300l-8,-36M944,286l12,-34M868,326l-26,-22','#FF3038',8))
# shield: it holds, the arrows stay in it
def dart(x,y,a,l=230): return rot(x,y,a,L(f'M0,0H{-l}','url(#st)' if 0 else '#d6d6de',10),P('M12,0L-44,-24L-34,0L-44,24Z','#E3131B'),*[P(f'M{-l+k*30},0L{-l-34+k*30},-30H{-l-4+k*30}L{-l+30+k*30},0L{-l-4+k*30},30H{-l-34+k*30}Z','#d6d6de' if k else '#a2a2ad') for k in(0,1)])
d('shield-under-attack','r',i3('3d-shield',540,356,760),ic('server',528,340,210,'#26262b',RED),*[G(dart(x,y,a,l),filter='url(#s2)') for x,y,a,l in[(392,250,22,250),(660,226,154,280),(668,462,196,250)]],G(L('M400,492L318,532','#d6d6de',10),P('M412,486L352,492L366,510L374,534Z','#E3131B'),rot(280,604,-58,L('M-86,0L70,0','#d6d6de',10),*[P(f'M{-90+k*30},0L{-124+k*30},-30H{-94+k*30}L{-60+k*30},0L{-94+k*30},30H{-124+k*30}Z','#d6d6de' if k else '#a2a2ad') for k in(0,1)]),L('M296,546l-28,0M336,560l4,28','#fff',6),filter='url(#s2)'))
# ten years: ten rings of a tree
def ringp(cx,cy,r,seed,k=.94):
    q=_r.Random(seed); a=[q.uniform(-1,1) for _ in range(5)]; pts=[]
    for i in range(72): t=i/72*2*math.pi; m=1+.03*sum(a[j]*math.sin((j+2)*t+a[j]*6) for j in range(5)); pts.append((cx+r*m*math.cos(t),cy+r*m*k*math.sin(t)))
    return line(pts)+'Z'
trunk='M84,236C104,360 92,470 24,590C62,572 96,584 118,628C160,574 206,590 236,652C288,596 346,600 384,664C428,602 484,596 524,646C552,588 604,578 640,616C660,580 690,572 726,584C660,470 646,360 660,236Z'
d('ten-year-ring','n',E(370,640,370,40,'#000',opacity='.8',filter='url(#b20)'),G(P(trunk,'url(#bk)'),filter='url(#sh)'),'<linearGradient id="bk" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1b1b1f"/><stop offset=".28" stop-color="#77777f"/><stop offset=".6" stop-color="#3a3a41"/><stop offset="1" stop-color="#0d0d0f"/></linearGradient>',
 *[L(f'M{x},{330+30*math.sin((x-84)/183):.0f}C{x+a},{420} {x-a},{480} {x+(x-370)*.12:.0f},{e}','#0d0d0f',w,opacity='.75') for x,a,e,w in[(128,10,540,9),(176,-14,560,6),(222,12,600,10),(276,-10,570,6),(326,14,600,9),(376,-12,630,7),(428,10,590,10),(480,-14,610,6),(530,12,580,9),(580,-10,570,7),(622,8,540,6)]],
 P(ringp(372,238,296,3,.5),'#2a2a2f',stroke='#8e8e99',stroke_width=4),P(ringp(372,236,272,3,.5),'#dcdce4'),*[P(ringp(372-k*3,236-k*2,(258-k*24),3+k%3*0,.5),'none',stroke=['#c9a4a6','#cf8d90','#d6777b','#db6266','#df4d52','#e2393f','#e3262d','#e3131b','#e3131b','#e3131b'][k],stroke_width=6) for k in range(10)],
 P('M372,226L640,196L648,214L376,238Z','#1b1b1f'),P('M360,232L214,342L236,350L372,242Z','#1b1b1f',opacity='.85'),G(E(345,218,54,34,'url(#ballr)'),'<g transform="translate(345 216) scale(1 .66)">',ic('bug',0,0,72,'#fff','#fff'),'</g>',filter='url(#gr)'),
 G(T(860,300,'10',260,'#fff',w=900),filter='url(#gr)'),T(860,470,'سنين',110,'#FF4A50'))
# magnifier: the lens really enlarges
cl=lambda s,x0,y0,g:''.join(R(x0+x*s,y0+i*g*s,w*s,15*s,7*s,c) for i,row in enumerate([[(0,130,'#8e8e99'),(150,220,'#4c4c55')],[(40,190,'#4c4c55'),(250,120,'#6c6c76'),(390,200,'#4c4c55')],[(40,90,'#6c6c76'),(150,300,'#4c4c55')],[(80,330,'#7d1217')],[(80,160,'#4c4c55'),(260,240,'#6c6c76')],[(40,280,'#4c4c55'),(340,90,'#8e8e99')],[(40,110,'#6c6c76')],[(0,230,'#4c4c55'),(250,130,'#6c6c76')],[(0,80,'#8e8e99')]]) for x,w,c in row)
d('magnifier-on-code','r',R(60,40,960,640,30,'url(#kd)',stroke='#2c2c32',stroke_width=2),*[T(110,104+i*64,str(41+i),28,'#5a5a63',w=600) for i in range(9)],cl(1,190,96,64),'<clipPath id="ln"><circle cx="500" cy="318" r="214"/></clipPath>',
 rot(500,318,42,R(226,-30,60,60,10,'url(#st)'),R(270,-42,262,84,42,'url(#v3)'),R(290,-30,214,16,8,'#fff',opacity='.35')),'<linearGradient id="v3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff5a60"/><stop offset=".5" stop-color="#D8141C"/><stop offset="1" stop-color="#5c060a"/></linearGradient>',
 C(500,318,232,'#0a0a0c',filter='url(#sh)'),G(C(500,318,214,'#1d1d21'),cl(1.7,230,40,64)[0:0],R(330,130,300,30,15,'#5a5a63'),R(290,190,230,30,15,'#6c6c76'),R(250,262,500,112,0,'url(#r)'),T(500,318,'use-after-free',56),R(310,420,320,30,15,'#5a5a63'),R(350,482,220,30,15,'#6c6c76'),clip_path='url(#ln)'),
 C(500,318,223,'none',stroke='url(#v4)',stroke_width=22),'<linearGradient id="v4" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#9a9aa5"/><stop offset="1" stop-color="#3a3a41"/></linearGradient>',P('M330,250A190,190 0 0 1 460,138','none',stroke='#fff',stroke_width=12,stroke_linecap='round',opacity='.55'))
# wall: bricks leave one by one while the clock runs
def wall():
    q=_r.Random(8); o=[]; t=[]
    for r in range(-1,10):
        for c in range(-1,8):
            x=c*158+(79 if r%2 else 0)-20; y=r*78-2; cx,cy=x+75,y+35; m=math.hypot((cx-540)*.94,cy-356)+q.uniform(-26,26)
            if m<236: continue
            br=lambda a=0:R(-75,-29,150,70,8,'#0c0c0e')+R(-75,-35,150,70,8,'url(#wb)',stroke='rgba(255,255,255,.28)',stroke_width=2)
            if m<318: k=(318-m)/82; t.append(rot(cx+(cx-540)*.05*k,cy+(cy-356)*.05*k+8*k,k*q.choice((-11,-7,8,12)),br()))
            else: o.append(rot(cx,cy,0,br()))
    return ''.join(o)+''.join(t)
d('wall','n',C(540,356,330,'#3d0609'),C(540,356,330,'url(#rg)'),'<radialGradient id="rg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FF3038"/><stop offset=".7" stop-color="#8E0A10"/><stop offset="1" stop-color="#2a0305"/></radialGradient><linearGradient id="wb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6c6c76"/><stop offset="1" stop-color="#34343a"/></linearGradient><radialGradient id="vg" cx=".5" cy=".5" r=".72"><stop offset=".45" stop-color="#060606" stop-opacity="0"/><stop offset="1" stop-color="#060606" stop-opacity=".95"/></radialGradient>',G(wall(),filter='url(#sh)'),R(0,0,1080,720,0,'url(#vg)'),
 *[rot(x,y,a,R(-44,-24,88,48,6,'url(#wb)',stroke='rgba(255,255,255,.35)',stroke_width=2),s=k,filter='url(#s2)') for x,y,a,k in((372,560,24,.8),(700,566,-32,.7),(330,200,-18,.55),(752,212,30,.5))],
 '<g transform="translate(540 356) scale(1.24) translate(-470 -350)">',G(C(470,350,140,'#0a0a0c'),C(470,350,132,'url(#w)'),P(f'M470,350V234A116,116 0 1 1 {470-116*math.sin(math.radians(60)):.1f},{350-116*math.cos(math.radians(60)):.1f}Z','url(#r)'),*[L(f'M{470+100*math.sin(a):.1f},{350-100*math.cos(a):.1f}L{470+116*math.sin(a):.1f},{350-116*math.cos(a):.1f}','#17171a',7) for a in[k*math.pi/6 for k in range(12)]],L(f'M470,350V262M470,350L{470-84*math.sin(math.radians(60)):.1f},{350-84*math.cos(math.radians(60)):.1f}','#17171a',13),C(470,350,13,'#17171a'),filter='url(#sh)'),'</g>')
# terminal: a laptop, the answer jumps out of the screen
d('terminal','r',G(P('M210,520H870L980,640H100Z','url(#w)'),P('M100,640H980V654A16,16 0 0 1 964,670H116A16,16 0 0 1 100,654Z','#8b8b96'),P('M262,536H818L866,592H214Z','#2a2a2f'),*[L(f'M{258-k*15},{550+k*15}H{822+k*15}','#55555e',3) for k in range(3)],P('M450,604H630L642,632H438Z','#b9b9c3'),filter='url(#sh)'),
 G(R(196,50,688,474,26,'#8b8b96'),R(200,50,680,470,24,'#0a0a0c'),R(222,74,636,424,8,'url(#kd)')),T(262,140,'$',64,'#22C55E','mono',a='start'),T(330,140,'php -v',64,'#fff','mono',a='start'),R(582,108,30,62,3,'#fff',opacity='.8'),
 rot(560,330,-5,G(R(-370,-92,740,196,28,'#5c060a',transform='translate(0 14)'),R(-370,-98,740,196,28,'url(#r)'),R(-366,-94,732,84,24,'url(#gl)'),T(0,2,'PHP 8.?.?',146,w=900),filter='url(#gr)')))
# --- openings -----------------------------------------------------
def rack(x,w=230): return G(R(x,20,w,720,16,'url(#k)',stroke='#4b4b54',stroke_width=3),*[R(x+18,44+k*84,w-36,68,8,'#0b0b0d',stroke='#3a3a41',stroke_width=2)+C(x+42,78+k*84,7,'#FF3038' if (k+int(x))%3 else '#5a5a63')+C(x+64,78+k*84,7,'#5a5a63')+''.join(R(x+92+q*18,64+k*84,8,28,3,'#2c2c32') for q in range(5)) for k in range(8)])
d('hacker-inside-the-server','r',rack(20),rack(830),C(540,300,330,'url(#Lr)'),G(P('M540,60C410,60 348,190 350,330C330,430 210,470 168,740H912C870,470 750,430 730,330C732,190 670,60 540,60Z','#141417',stroke='#FF3038',stroke_width=5),filter='url(#gr)'),P('M540,60C410,60 348,190 350,330C346,400 300,430 260,470C330,440 380,420 400,360C380,220 440,120 540,110C640,120 700,220 680,360C700,420 750,440 820,470C780,430 734,400 730,330C732,190 670,60 540,60Z','#2c2c32'),
 P('M540,132C450,140 402,240 414,344C426,440 490,500 540,500S654,440 666,344C678,240 630,140 540,132Z','#050506'),G(P('M446,300L512,326Q478,350 452,332Z','#FF3038'),P('M634,300L568,326Q602,350 628,332Z','#FF3038'),filter='url(#gr)'),
 G(T(540,616,'الباب محلول',96,'#fff'),L('M330,690H750','#FF3038',9),filter='url(#gr)'))
d('open-lock','r',i3('3d-open-lock',540,262,590),*[rot(x,600,0,R(-206,-62,412,124,24,'#050506',transform='translate(0 12)'),R(-206,-62,412,124,24,'url(#k)',stroke='rgba(255,255,255,.35)',stroke_width=2.5),T(0,0,s,70,'#fff'),L('M-176,16L176,-16','#FF3038',8),filter='url(#sh)') for x,s in[(286,'Login'),(794,'Password')]])
# switches: whoever holds the strings
hand=G(P('M452,-20H628L612,70H468Z','#17171a'),R(456,52,168,26,8,'#E3131B'),P('M478,76H602V108H478Z','#f1f1f5'),P('M466,98Q540,72 616,98L626,150Q628,190 600,190H480Q452,190 456,150Z','#26262b',stroke='#8e8e99',stroke_width=4),*[L(f'M{x},128V188','#0a0a0c',6) for x in(500,540,580)],L('M610,122Q662,132 648,168Q626,178 596,160','#8e8e99',36),L('M610,122Q662,132 648,168Q626,178 596,160','#26262b',29),filter='url(#sh)')
d('switches','r',*[L(p,'#c9c9d2',4) for p in('M250,150C250,220 220,260 216,330','M540,166C540,250 540,300 540,400','M830,150C830,220 860,250 866,300')],
 G(P('M196,96L884,60L890,112L202,150Z','url(#r)'),P('M202,150L890,112V132L202,170Z','#5c060a'),filter='url(#gr)'),hand,
 *[rot(x,y,a,R(-128,0,256,250,30,'#0a0a0c',transform='translate(0 14)'),R(-128,0,256,250,30,'url(#k)',stroke='url(#ed)',stroke_width=2.5),C(0,0,11,'#c9c9d2'),ic(n,0,92,104),T(0,196,s,50),filter='url(#sh)') for x,y,a,n,s in[(216,330,7,'user','الحسابات'),(540,400,-2,'list','البيانات'),(866,300,-7,'doc','الملفات')]])
# question for the viewer: a poll
d('site-with-a-question','w',rot(540,350,-3,G(R(-420,-270,840,520,44,'#050506',transform='translate(0 16)'),R(-420,-270,840,520,44,'url(#k)',stroke='url(#ed)',stroke_width=3),filter='url(#sh)'),G(C(0,-270,72,'url(#ballr)',filter='url(#gr)'),ic('globe',0,-270,84,'#fff','#fff')),T(0,-110,'السيت ديالك بـ PHP؟',84,'#fff'),
 G(R(20,10,350,170,30,'#5c060a',transform='translate(0 10)'),R(20,10,350,170,30,'url(#r)'),R(24,14,342,72,26,'url(#gl)'),T(195,95,'اه',92),filter='url(#gr)'),R(-370,10,350,170,30,'#8b8b96',transform='translate(0 10)'),R(-370,10,350,170,30,'url(#w)'),T(-195,95,'لا',92,'#17171a')),P('M850,520L850,672L888,638L912,694L942,681L918,626L968,624Z','#fff',stroke='#0a0a0c',stroke_width=7,stroke_linejoin='round',filter='url(#sh)'))
# offline: the shutter is down
d('offline-stamp','r',R(120,40,840,96,14,'url(#k)',stroke='#77777f',stroke_width=2.5),T(540,88,'government.gov',50,'#e4e4ea',w=700),R(140,136,800,540,0,'#050506'),*[R(160,150+k*48,760,46,4,'url(#sl)') for k in range(10)],'<linearGradient id="sl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a5a63"/><stop offset=".35" stop-color="#3a3a41"/><stop offset="1" stop-color="#1b1b1f"/></linearGradient>',
 R(132,136,28,540,0,'url(#st)'),R(920,136,28,540,0,'url(#st)'),R(150,630,780,40,6,'url(#w)'),rot(540,384,-6,G(R(-352,-104,704,208,18,'none',stroke='#FF3038',stroke_width=17),T(0,4,'OFFLINE',164,'#FF3038',w=900),filter='url(#ink)')),
 G(L('M506,628V596A34,34 0 0 1 574,596V628','url(#st)',16),R(486,622,108,84,14,'url(#r)'),C(540,658,11,'#2a0305'),R(536,660,8,24,3,'#2a0305'),filter='url(#sh)'))
# cut line: scissors through the cable
def cable(p): return L(p,'#0a0a0c',62)+L(p,'#3a3a41',54)+L(p,'#77777f',10,transform='translate(0 -14)',opacity='.7')
d('cut-line','r',cable('M170,300C260,300 330,250 428,262'),cable('M910,300C820,300 750,250 652,262'),*[L(f'M{x},{262+k*9}L{x+d*(30-abs(k)*4)},{262+k*14}','#fff' if k%2==0 else '#FF5A60',6) for x,d in((430,1),(650,-1)) for k in(-2,-1,0,1,2)],
 G(disc(140,300,104)+ic('globe',140,300,124),disc(940,300,104)+ic('gov',940,296,124)),
 G(P('M556,470L470,96Q500,86 516,120L584,452Z','url(#st)'),P('M524,470L610,96Q580,86 564,120L496,452Z','url(#w)'),C(540,404,17,'#3a3a41',stroke='#fff',stroke_width=4),*[G(L('M0,-134V-70',c,w,cap='butt'),E(0,0,54,76,'none',stroke=c,stroke_width=w),transform=f'translate({x} 572) rotate({a})') for x,a in((462,24),(618,-24)) for c,w in(('#5c060a',44),('#E3131B',34))],*[L(f'M{x},{544}q{d},24 0,52','#ff9a9d',6) for x,d in((424,-14),(656,14))],filter='url(#gr)'))
# hidden bug: ten layers down
def layer(k):
    y=236+k*42; w=[14*math.sin(k*1.7+x/140) for x in range(0,1081,60)]; t=line([(x,y+w[i]) for i,x in enumerate(range(0,1081,60))]); c=['#77777f','#6a6a72','#5d5d65','#515158','#46464c','#3b3b41','#313136','#27272b','#1d1d20','#131315'][k]
    return P(t+'L1080,760L0,760Z',c)+L(t,'rgba(255,255,255,.20)',2.5)
d('hidden-bug','n',*[layer(k) for k in range(10)],L('M400,250V540','#FF3038',5,stroke_dasharray='3 17'),iso(400,104,170,170,84,'w'),face(400,104,170,170,'l',T(85,42,'PHP',58,'#17171a')),face(400,104,170,170,'r',T(85,42,'PHP',58,'#4c4c55')),
 E(400,622,170,90,'#0a0a0c'),E(400,622,200,120,'url(#Lr)'),i3('3d-bug',400,604,300),G(T(722,450,'10 سنين',116,'#fff'),filter='url(#sh)'),G(L('M1004,262V640','#FF3038',10),L('M974,612L1004,646L1034,612','#FF3038',10),filter='url(#gr)'))
# three versions: one hole through all of them
def slabv(x,n): return G(P(f'M{x-96},120L{x+70},76V566L{x-96},640Z','url(#k)',stroke='#77777f',stroke_width=3),P(f'M{x+70},76L{x+104},92V584L{x+70},566Z','#0c0c0e',stroke='#3a3a41',stroke_width=2),P(f'M{x-96},120L{x+70},76L{x+104},92L{x-62},138Z','#6c6c76'),T(0,0,n,190,'#fff',w=900,transform=f'matrix(1 -.26 0 1 {x-14} 236)'),E(x-12,452,52,68,'#1a0203',stroke='#FF3038',stroke_width=8),filter='url(#sh)')
bm=lambda a,b: G(R(a,430,b-a,44,0,'#FF3038'),R(a,443,b-a,16,0,'#fff'),filter='url(#gr)')
d('three-versions','r',bm(850,1130),slabv(880,'8'),bm(590,868),slabv(610,'7'),bm(320,598),slabv(340,'5'),bm(140,328),i3('3d-bug',124,452,330))
# torch
def bug(x,y,s,c='url(#ballr)'): return G(L('M-46,-20L-92,-52L-104,-92M-52,14H-108L-130,-4M-44,50L-88,78L-96,118M46,-20L92,-52L104,-92M52,14H108L130,-4M44,50L88,78L96,118M-18,-84L-34,-122M18,-84L34,-122','#17171a',12),P('M-34,-52A34,36 0 0 1 34,-52Z','#17171a'),E(0,20,56,74,c),L('M0,-50V92','#3d0609',6),*[C(a,b,9,'#3d0609') for a,b in((-28,-8),(28,-8),(-26,34),(26,34))],E(-20,-14,12,26,'#fff',opacity='.35',transform='rotate(20)'),transform=f'translate({x} {y}) scale({s})')
d('torch','n',P('M353,405L640,104Q552,190 556,300Q572,440 700,492L423,560Z','url(#bmg)',filter='url(#b3)'),'<linearGradient id="bmg" gradientUnits="userSpaceOnUse" x1="350" y1="510" x2="1000" y2="250"><stop offset="0" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity=".14"/></linearGradient>',E(790,280,236,226,'#fff',opacity='.75',filter='url(#b20)'),
 G(bug(0,0,1,'#000'),transform='translate(836 322) rotate(18) scale(1.35)',opacity='.45',filter='url(#b8)'),rot(796,276,18,bug(0,0,1.35)),
 rot(300,520,-23,P('M-20,-54H40L96,-86V86L40,54H-20Z','url(#v5)'),E(96,0,20,86,'#fff',filter='url(#gw)'),R(-300,-48,290,96,18,'url(#v6)'),R(-14,-58,18,116,4,'#E3131B'),R(-190,-62,66,22,10,'#E3131B'),*[R(-280+k*22,-48,8,96,2,'#000',opacity='.35') for k in range(4)],'<linearGradient id="v5" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3a41"/><stop offset=".3" stop-color="#f1f1f5"/><stop offset=".6" stop-color="#8b8b96"/><stop offset="1" stop-color="#1c1c20"/></linearGradient><linearGradient id="v6" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1b1f"/><stop offset=".3" stop-color="#77777f"/><stop offset=".6" stop-color="#34343a"/><stop offset="1" stop-color="#0d0d0f"/></linearGradient>',filter='url(#sh)'))
# patched: the same cube, plastered
def plaster(a): return G(R(-250,-52,500,104,52,'#0a4f24',transform='translate(0 9)'),R(-250,-52,500,104,52,'url(#g)'),R(-74,-52,148,104,0,'#0F8A3F'),*[C(x,y,6,'#0a4f24') for x in(-44,-15,15,44) for y in(-26,0,26)],R(-240,-44,480,26,13,'#fff',opacity='.18'),transform=f'rotate({a})')
d('patched-block','g',cube(),G(L(CR,'#0a0a0c',24),L(CR,'#3d0609',9)),G(G(plaster(-22),transform='translate(520 250) scale(.86)'),G(plaster(-22),transform='translate(556 438) scale(.86)'),filter='url(#gg)'),G(C(800,560,92,'#060606'),ok(800,560,80),filter='url(#gg)'))
# --- building something --------------------------------------------------------------------
def lattice(x0,y0,x1,y1,w,n,c='#D8141C'):
    a=math.atan2(y1-y0,x1-x0); nx,ny=-math.sin(a)*w/2,math.cos(a)*w/2; p=[(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n) for i in range(n+1)]; z=[(x+nx*(1 if i%2 else -1),y+ny*(1 if i%2 else -1)) for i,(x,y) in enumerate(p)]
    return L(line(z),c,7)+L(f'M{x0+nx:.0f},{y0+ny:.0f}L{x1+nx:.0f},{y1+ny:.0f}M{x0-nx:.0f},{y0-ny:.0f}L{x1-nx:.0f},{y1-ny:.0f}',c,10)
d('app-being-built','r',G(lattice(170,700,170,130,64,11),lattice(60,130,980,130,54,17),L('M170,20L60,104M170,20L620,104','#D8141C',7),R(140,96,60,70,8,'#8E0A10'),R(36,150,96,74,8,'#3a3a41'),P('M170,104V20','none',stroke='#D8141C',stroke_width=10),filter='url(#sh)'),L('M660,156V252','#c9c9d2',6),L('M660,252L500,300M660,252L820,300','#c9c9d2',5),
 G(R(420,470,480,300,40,'#0a0a0c',stroke='#8a8a95',stroke_width=5),R(448,506,136,120,18,'url(#k)'),R(598,506,136,120,18,'url(#k)'),R(748,506,124,120,18,'none',stroke='#5a5a63',stroke_width=4,stroke_dasharray='12 12'),R(448,644,424,60,18,'url(#k)'),ic('user',516,566,66),ic('chat',666,566,66),ic('money',810,566,60,'#5a5a63','#5a5a63'),filter='url(#sh)'),
 rot(660,358,-3,G(R(-236,-58,472,116,24,'#5c060a',transform='translate(0 12)'),R(-236,-58,472,116,24,'url(#r)'),R(-232,-54,464,50,20,'url(#gl)'),T(34,0,'كتصايبها بـ AI',58),burst(-190,0,60,'#fff'),filter='url(#gr)')))
# app with a stamp: nobody came, the spider did
def web(x,y,sx,sy): return G(*[L(f'M0,0L{300*math.cos(a):.0f},{300*math.sin(a):.0f}','#8e8e99',2.5) for a in[0,.4,.8,1.2,1.57]],*[L('M'+' '.join((f'{r*math.cos(a):.0f},{r*math.sin(a):.0f}' if i==0 else f'Q{r*.86*math.cos(a-.2):.0f},{r*.86*math.sin(a-.2):.0f} {r*math.cos(a):.0f},{r*math.sin(a):.0f}') for i,a in enumerate([0,.4,.8,1.2,1.57])),'#8e8e99',2.5) for r in(60,115,170,225,280)],transform=f'translate({x} {y}) scale({sx} {sy})',opacity='.75')
d('app-with-a-stamp','r',G(R(330,40,400,720,60,'#0a0a0c',stroke='#a2a2ad',stroke_width=6),R(350,62,360,700,44,'url(#kd)'),*[R(384+c*108,110+r*128,84,84,22,'#2c2c32') for r in range(4) for c in range(3)],filter='url(#sh)'),web(352,64,1,1.1),web(710,64,-.7,.8),L('M942,-10V204','#8e8e99',3),
 G(C(0,0,25,'#17171a',stroke='#8e8e99',stroke_width=3),C(0,-28,14,'#17171a',stroke='#8e8e99',stroke_width=3),L('M-20,-10L-56,-34L-62,0M-24,4L-62,16L-64,46M20,-10L56,-34L62,0M24,4L62,16L64,46','#8e8e99',5),C(-5,-30,3.5,'#FF3038'),C(5,-30,3.5,'#FF3038'),transform='translate(942 236) scale(1.25)'),
 *[G(R(x-108,300,216,250,26,'#050506',transform='translate(0 14)'),R(x-108,300,216,250,26,'url(#k)',stroke='url(#ed)',stroke_width=3),R(x-108,300,216,124,26,'url(#gl)',opacity='.5'),T(x,424,'0',250,'#FF3038' if x==780 else '#fff',w=900),R(x-108,421,216,8,0,'#050506'),R(x-120,406,20,38,6,'url(#st)'),R(x+100,406,20,38,6,'url(#st)'),filter='url(#gr)' if x==780 else 'url(#sh)') for x in(300,540,780)],T(540,632,'clients',100))
# code on hold: the pause key
def key(u,v,w,dp,c='k',lift=0,lab=''): x,y=pt(540,330,u,v); return iso(x,y-lift,w,dp,46+lift,c)+(face(x,y-lift,w,dp,'t',lab) if lab else '')
def keys():
    o=[]
    for r in range(-2,3):
        for c in range(-3,4):
            if r in(-1,0,1) and c in(-1,0,1): continue
            o.append(((c+r),key(c*128,r*128,112,112,'k',0,T(56,56,'constapp={};()=>x/*01'[(r+2)*7%22+c+3-3 if 0 else ((r+2)*7+c+3)%21],50,'#8e8e99','mono'))))
    o.append((0.5,key(0,0,360,360,'r',70,R(98,70,54,220,14,'#fff')+R(208,70,54,220,14,'#fff')))); return ''.join(s for _,s in sorted(o,key=lambda z:z[0]))
d('code-editor-on-hold','r',G(iso(540,372,980,740,40,'d'),keys()),E(540,330,330,200,'url(#Lr)'),face(540,260,360,360,'l',T(180,62,'PAUSE',84,w=900)))
# three seats, three people
def person(x,n):
    b=lambda c:P(f'M{x-112},450C{x-112},356 {x-78},322 {x},322S{x+112},356 {x+112},450Z',c); k=R(x-20,280,40,60,16,'#c9c9d2')+C(x,232,56,'#f4f4f7')
    if n=='1': return b('#17171a')+k+P(f'M{x-62},236C{x-70},150 {x+70},150 {x+62},236C{x+44},206 {x+10},196 {x-20},204S{x-52},220 {x-62},236Z','#17171a')+P(f'M{x-26},326L{x},366L{x+26},326Z','#f4f4f7')
    if n=='2': return P(f'M{x-70},238C{x-78},146 {x+78},146 {x+70},238C{x+74},300 {x+84},340 {x+70},372H{x-70}C{x-84},340 {x-74},300 {x-70},238Z','#17171a')+b('#f4f4f7')+k+P(f'M{x-58},236C{x-54},176 {x+54},176 {x+58},236C{x+30},220 {x+4},206 {x-8},192C{x-18},212 {x-38},228 {x-58},236Z','#17171a')
    return b('#c9c9d2')+k+P(f'M{x-58},222A58,58 0 0 1 {x+58},222Q{x},204 {x-58},222Z','#17171a')+P(f'M{x-30},326Q{x},352 {x+30},326L{x+22},322H{x-22}Z','#8e8e99')
def seat(x,n): return G(P(f'M{x-120},-10H{x+120}L{x+165},470H{x-165}Z','url(#fg)',opacity='.6'),R(x-128,150,256,330,60,'#0a4f24'),R(x-118,156,236,320,54,'url(#gh)'),f'<g transform="translate({x} 470) scale(1.24) translate({-x} -446)">',person(x,n),'</g>',filter='url(#sh)')
d('three-seats','g',seat(880,'1'),seat(540,'2'),seat(200,'3'),G(P('M50,452H1030L1062,520H18Z','#6ee7a0'),R(18,518,1044,170,0,'url(#g)'),R(18,518,1044,10,0,'#0a4f24',opacity='.5'),filter='url(#sh)'),*[G(R(x-74,496,148,132,14,'url(#w)',filter='url(#s2)'),T(x,564,n,112,'#0b6b30',w=900)) for x,n in((880,'1'),(540,'2'),(200,'3'))])
# change the idea: bin the old one
q=_r.Random(4); cr=[pol(0,0,100+q.uniform(-15,12),k*18) for k in range(20)]; mid=[pol(0,0,52+q.uniform(-14,14),k*40+10) for k in range(9)]
ball_=P(line(cr)+'Z','#ececf1',stroke='#fff',stroke_width=3)+''.join(PG([cr[(k*2)%20],cr[(k*2+1)%20],cr[(k*2+2)%20],mid[k%9]],['#dcdce4','#f7f7fa','#c9c9d2','#e9e9ef','#d3d3dc'][k%5]) for k in range(10))+''.join(PG([mid[k],mid[(k+1)%9],(q.uniform(-16,16),q.uniform(-16,16))],['#f7f7fa','#dcdce4','#e9e9ef'][k%3]) for k in range(9))+L(' '.join(f'M{mid[k][0]:.0f},{mid[k][1]:.0f}L{cr[(k*2+1)%20][0]:.0f},{cr[(k*2+1)%20][1]:.0f}' for k in range(9)),'#9a9aa5',3)+L('M-44,-22L-6,-34L30,-24M-52,4L-14,-6L44,2M-30,32L10,24','#77777f',5)
d('change-the-idea','n',L('M560,170C640,40 800,40 846,196','#77777f',6,stroke_dasharray='3 18'),G(P('M690,400H1010L970,690H730Z','url(#kh)',stroke='#77777f',stroke_width=3),*[L(f'M{x},420L{850+(x-850)*.76:.0f},680','rgba(255,255,255,.16)',4) for x in range(720,1000,36)],E(850,400,162,34,'#0a0a0c',stroke='#8e8e99',stroke_width=6),filter='url(#sh)'),rot(850,290,12,ball_,filter='url(#sh)'),no(938,214,42),T(850,552,'هاد الفكرة',50,'#fff'),
 rot(310,350,-4,G(R(-220,-270,440,540,26,'#0a4f24',transform='translate(0 14)'),R(-220,-270,440,540,26,'url(#g)'),R(-216,-266,432,200,22,'url(#gl)'),filter='url(#gg)'),*[L(f'M{150*math.cos(a):.0f},{-60+150*math.sin(a):.0f}L{190*math.cos(a):.0f},{-60+190*math.sin(a):.0f}','#fff',11) for a in[math.pi+k*math.pi/6 for k in range(7)]],ic('bulb',0,-40,210,'#fff','#d8ffe6'),T(0,184,'فكرة أخرى',76)))
# under the line -> a peak just below the line
def peak(x,y,w,h,c1,c2,snow=None):
    a=f'M{x-w},{y+h}L{x},{y}L{x+w*.12:.0f},{y+h*.3:.0f}L{x-w*.1:.0f},{y+h*.55:.0f}L{x+w*.1:.0f},{y+h}Z'; b=f'M{x},{y}L{x+w},{y+h}H{x+w*.1:.0f}L{x-w*.1:.0f},{y+h*.55:.0f}L{x+w*.12:.0f},{y+h*.3:.0f}Z'
    return P(a,c1)+P(b,c2)+(P(f'M{x},{y}L{x-w*.22:.0f},{y+h*.22:.0f}L{x-w*.1:.0f},{y+h*.19:.0f}L{x-w*.03:.0f},{y+h*.27:.0f}L{x+w*.06:.0f},{y+h*.2:.0f}L{x+w*.14:.0f},{y+h*.26:.0f}L{x+w*.22:.0f},{y+h*.22:.0f}Z',snow) if snow else '')
d('under-the-line','r',peak(230,330,300,400,'#26262b','#151518'),peak(860,300,330,430,'#2c2c32','#17171a'),G(peak(540,190,400,540,'#FF3A42','#9a0c12','#fff'),filter='url(#gr)'),L('M50,128H1030','#fff',7,stroke_dasharray='4 22'),T(60,72,'Perfection',74,a='start'),L('M640,140V206M622,160L640,140L658,160M622,186L640,206L658,186','#fff',8),rot(760,428,0,G(R(-138,-52,276,104,20,'#fff'),T(0,0,'Reality',68,'#B00D14'),filter='url(#sh)')),L('M560,214L664,378','#fff',5))
# stairs in space
def stair():
    o=[]
    for k in range(5): X=300+k*106; Y=640-k*101; o.append((k,iso(X,Y,270,122,760-Y,('#FF6A6F','#E3131B','#8E0A10') if k==4 else (['#5f5f69','#6e5b61','#8d4a4f','#b9474c'][k],['#3a3a41','#4a2d31','#66191d','#94131a'][k],['#1b1b1f','#25161a','#360c10','#560b0f'][k]))))
    return ''.join(s for k,s in sorted(o,reverse=True))
d('stairs','r',C(724,150,230,'url(#Lw)'),stair(),G(fig_:=G(C(0,-150,27,'#fff'),P('M-40,-112Q0,-128 40,-112L78,-186L92,-178L52,-70L32,96H8L0,-6L-8,96H-32L-30,-70L-78,-178L-64,-186Z','#fff',stroke='#fff',stroke_width=8,stroke_linejoin='round')),transform='translate(724 226) scale(.86)',filter='url(#gw)'))
# roots
def grow(x,y,a,l,w,dep,q,o,c,sp=.5,sh=.76):
    if dep==0: return
    if c!='#fff' and y+l*math.sin(a)<330: a=.12 if math.cos(a)>0 else math.pi-.12
    x2,y2=x+l*math.cos(a),y+l*math.sin(a); mx,my=(x+x2)/2+q.uniform(-.14,.14)*l,(y+y2)/2+q.uniform(-.14,.14)*l; o.append((dep,L(f'M{x:.0f},{y:.0f}Q{mx:.0f},{my:.0f} {x2:.0f},{y2:.0f}',c,round(w,1)),(x2,y2)))
    for s in((-1,1) if dep>1 else ()): grow(x2,y2,a+s*sp*q.uniform(.6,1.15),l*sh*q.uniform(.88,1.1),w*.68,dep-1,q,o,c,sp,sh)
q=_r.Random(21); up,dn=[],[]; grow(540,300,-math.pi/2,78,20,5,q,up,'#fff',.55)
ROOTS=[]       # the six main roots with their branches, from the right side over the middle to the left side
for a in(.35,.85,1.35,1.8,2.3,2.8): grow(540,306,a,116,18,5,q,dn,'#FF3038',.42,.8); ROOTS.append(''.join(s for _,s,_ in dn)[sum(map(len,ROOTS)):])
d('roots','r',P('M-80,306H1160V720H-80Z','#101012'),L('M-80,306H1160','#8e8e99',4),*[C(q.uniform(20,1060),q.uniform(330,700),q.uniform(2,5),'#2c2c32') for _ in range(70)],*[C(p[0]+q.uniform(-6,6),p[1],q.uniform(15,25),'#fff',opacity='.92') for dp,_,p in up if dp<=2],*[s for _,s,_ in up],G(*[s for _,s,_ in dn],filter='url(#gr)'),P('M500,312Q530,290 530,236H550Q550,290 580,312Z','#fff'))
# no more time: the last grains
d('alarm-clock','r',E(540,672,260,26,'#000',opacity='.8',filter='url(#b8)'),G(P('M360,96H720C720,250 580,300 566,352C580,404 720,454 720,612H360C360,454 500,404 514,352C500,300 360,250 360,96Z','rgba(255,255,255,.07)',stroke='#e4e4ea',stroke_width=9),P('M470,262Q540,292 610,262C584,300 562,326 556,352H524C518,326 496,300 470,262Z','url(#r)'),P('M372,604C376,520 440,476 540,430C640,476 704,520 708,604Z','url(#r)',filter='url(#gr)'),L('M540,352V436','#FF3038',9,stroke_dasharray='2 13'),P('M392,120C400,220 440,262 480,296','none',stroke='#fff',stroke_width=14,stroke_linecap='round',opacity='.35'),P('M396,590C404,540 420,510 450,484','none',stroke='#fff',stroke_width=12,stroke_linecap='round',opacity='.4')),
 *[G(R(310,y,460,46,16,'url(#v7)'),filter='url(#sh)') for y in(54,610)],'<linearGradient id="v7" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#9a9aa5"/><stop offset="1" stop-color="#2a2a2f"/></linearGradient>',R(328,96,18,518,9,'url(#st)'),R(734,96,18,518,9,'url(#st)'),'')
# marked test
def test(extra='',head=T(-206,-262,'The test',46,'#17171a',a='start')): return paper(-250,-320,500,680,10)+head+R(60,-280,150,8,4,'#c3c3cd')+R(60,-256,110,8,4,'#c3c3cd')+''.join(C(-196,60+k*54,11,'none',stroke='#8e8e99',stroke_width=4)+C(-160,60+k*54,11,'#17171a' if k%2 else 'none',stroke='#8e8e99',stroke_width=4)+R(-124,54+k*54,[300,250,320,270,300][k],12,6,'#c3c3cd') for k in range(5))+extra
RING='M-104,-172C40,-226 190,-180 172,-86S-40,42 -140,-8S-160,-186 40,-206'; ring88=lambda c:L(RING,c,13)
d('marked-test','r',rot(420,372,-7,test(T(8,-90,'88',184,'#17171a',w=900)+G(ring88('#E3131B'),filter='url(#gr)'))),pen(584,218,40))
d('marked-test-accepted','g',R(150,-40,780,820,50,'url(#w)'),R(150,-40,780,820,50,'url(#fd)'),'<linearGradient id="fd" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#77777f" stop-opacity=".75"/><stop offset=".12" stop-color="#d6d6de" stop-opacity=".2"/><stop offset=".8" stop-color="#b9b9c3" stop-opacity=".3"/><stop offset="1" stop-color="#5a5a63" stop-opacity=".9"/></linearGradient>',R(150,62,780,7,0,'#5a5a63'),R(150,69,780,4,0,'#fff',opacity='.8'),R(846,110,30,400,15,'url(#st)',filter='url(#s2)'),R(846,-40,30,76,15,'url(#st)',filter='url(#s2)'),
 rot(500,410,4,G(test(T(8,-90,'88',184,'#17171a',w=900)+G(ring88('#17A34A'))),transform='scale(.9)')),G(ok(584,116,46),filter='url(#s2)'),rot(258,560,-10,P('M0,30C-52,-4 -44,-44 -20,-44C-8,-44 0,-34 0,-26C0,-34 8,-44 20,-44C44,-44 52,-4 0,30Z','url(#ballr)'),s=1.3,filter='url(#s2)'))
# the one -> one lit window
def tower():
    q=_r.Random(3); o=[R(150,20,780,760,8,'url(#k)',stroke='#4b4b54',stroke_width=3)]
    for r in range(5):
        for c in range(6):
            x,y=186+c*122,56+r*136
            if (r,c) in((1,2),(1,3),(2,2),(2,3)): x0=1; continue
            lit=q.random()<.5; o.append(R(x,y,98,108,6,'#17171b',stroke='#5a5a63',stroke_width=3)+(bust(x+49,y+40,62,'#5a5a63') if lit else L(f'M{x+49},{y}V{y+108}','#2a2a2f',3)))
    return ''.join(o)+R(433,248,214,258,12,'#17171b',stroke='#5a5a63',stroke_width=4)+L('M540,250V504','#2a2a2f',4)      # the big window while it is still dark; the lit one lies exactly on it
d('the-one','r',tower(),'<radialGradient id="dw" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#ffe3e4"/><stop offset=".6" stop-color="#ff5a60"/><stop offset="1" stop-color="#E3131B"/></radialGradient><clipPath id="wn"><rect x="447" y="262" width="186" height="230" rx="6"/></clipPath>',P('M447,500H633L760,760H320Z','url(#fr)',opacity='.55',filter='url(#b8)'),G(R(433,248,214,258,12,'#17171a',stroke='#FF3038',stroke_width=6),R(447,262,186,230,6,'url(#dw)'),filter='url(#gr)'),G(bust(540,372,150,'#17171a'),P('M447,262H486Q478,380 447,440Z','#B00D14'),P('M633,262H594Q602,380 633,440Z','#B00D14'),clip_path='url(#wn)'))
# two heroes, from behind, on a roof
CP='M-60,-16Q0,-38 60,-16C70,60 104,140 140,232C100,214 78,250 40,232C8,252 -30,222 -60,242C-78,218 -100,230 -118,214C-90,130 -70,60 -60,-16Z'
def body(w,arms,boots='#B00D14'): return L('M-24,160L-40,330M24,160L40,330','#101012',42)+L('M-37,268L-42,334M37,268L42,334',boots,46)+L('M-42,338H-62M42,338H62',boots,26)+G(P('M-64,-10Q0,-40 64,-10L42,120L54,196H-54L-42,120Z','#101012'),transform=f'scale({w} 1)')+L(arms,'#101012',32)
def cape(w,cy): return G(P(CP,'#6a070c',transform='translate(-7 9)'),P(CP,'url(#r)'),L('M-34,10C-44,90 -62,150 -78,214M2,2C0,90 -4,160 -14,226M36,10C50,90 66,150 84,222','rgba(60,0,4,.55)',7),transform=f'scale({w} {cy})')+P('M-62,2Q-52,-30 0,-32Q52,-30 62,2L34,20H-34Z','#B00D14')
def hero(x,s_,w,arms,hair,cy): return G(body(w,arms),cape(w,cy),hair,transform=f'translate({x} {600-350*s_:.0f}) scale({s_})')
HER=(374,1.2,.9,'M-54,0L-116,78L-46,134M54,0L108,-38L92,-122',P('M-42,-70C-46,-124 46,-124 42,-70C48,-20 60,30 44,62C20,42 -20,42 -44,62C-60,30 -48,-20 -42,-70Z','#17171a')+L('M-40,-84H40','#E3131B',9),.8)
HIM=(716,1.2,1.12,'M-66,2L-134,84L-60,140M66,2L134,84L60,140',R(-17,-44,34,38,6,'#17171a')+P('M-37,-70C-42,-118 42,-118 37,-70C36,-44 20,-28 0,-28S-36,-44 -37,-70Z','#17171a')+E(-39,-66,7,12,'#17171a')+E(39,-66,7,12,'#17171a'),1)
d('two-heroes','r',C(540,320,300,'url(#w)',filter='url(#gw)'),*[C(x,y,r,'#c3c3cd',opacity='.6') for x,y,r in((540,130,34),(640,100,18),(530,420,40),(430,90,14))],
 G(hero(*HER),hero(*HIM)),
 R(-80,606,1240,120,0,'#0c0c0e'),R(-80,604,1240,8,0,'#5a5a63'),T(330,664,'Brave',58),T(740,664,'Strong',58))
# bulbs
GL='M0,-250A190,190 0 0 1 122,86C96,110 90,138 88,164H-88C-90,138 -96,110 -122,86A190,190 0 0 1 0,-250Z'
cap_=lambda: R(-84,176,168,34,12,'url(#st)')+R(-80,214,160,34,12,'url(#st)')+R(-70,252,140,34,12,'url(#st)')+P('M-40,290H40L22,316H-22Z','#2a2a2f')
d('bright-bulb','w',C(330,320,520,'url(#Lw)'),C(330,320,360,'url(#Lw)'),*[L(f'M{330+a*math.cos(t):.0f},{320+a*math.sin(t):.0f}L{330+b*math.cos(t):.0f},{320+b*math.sin(t):.0f}','#fff',13) for t,a,b in[(math.radians(k),226,282) for k in range(165,316,30)]],rot(330,370,0,G(P(GL,'#fff',filter='url(#gw)'),P(GL,'url(#bg)'),P(GL,'none',stroke='#fff',stroke_width=8)),'<radialGradient id="bg" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#f4f4f7"/><stop offset="1" stop-color="#b9b9c3"/></radialGradient>',L('M-34,160L-52,-10L-26,30L0,-14L26,30L52,-10L34,160','#8e8e99',8),E(-86,-120,30,62,'#fff',transform='rotate(28 -86 -120)'),cap_()),T(808,330,'100',224,w=900),T(808,498,'W',124,'#c9c9d2'))
d('dimmed-bulb','r',*['<g filter="url(#gr)">'],*[(lambda t,on:L(f'M{540+300*math.cos(t):.1f},{380+300*math.sin(t):.1f}L{540+340*math.cos(t):.1f},{380+340*math.sin(t):.1f}','#FF3038' if on else '#3a3a41',15))(math.radians(140+k*13),k<=6) for k in range(7)],'</g>',*[(lambda t:L(f'M{540+300*math.cos(t):.1f},{380+300*math.sin(t):.1f}L{540+340*math.cos(t):.1f},{380+340*math.sin(t):.1f}','#3a3a41',15))(math.radians(140+k*13)) for k in range(7,21)],
 C(540,400,262,'#000',opacity='.8',filter='url(#b20)'),C(540,394,250,'#0a0a0c'),C(540,380,250,'url(#v8)',stroke='#77777f',stroke_width=3),*[L(f'M{540+232*math.cos(a):.1f},{380+232*math.sin(a):.1f}L{540+246*math.cos(a):.1f},{380+246*math.sin(a):.1f}','#0a0a0c',5) for a in[k*math.pi/36 for k in range(72)]],C(540,380,196,'url(#k)',stroke='rgba(255,255,255,.25)',stroke_width=3),'<linearGradient id="v8" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d6d6de"/><stop offset=".4" stop-color="#5a5a63"/><stop offset="1" stop-color="#1b1b1f"/></linearGradient>',
 G(L(f'M{540+176*math.cos(math.radians(218)):.0f},{380+176*math.sin(math.radians(218)):.0f}L{540+228*math.cos(math.radians(218)):.0f},{380+228*math.sin(math.radians(218)):.0f}','#FF3038',20),filter='url(#gr)'),T(540,356,'30',170,w=900),T(540,476,'W',70,'#c9c9d2'),*[(lambda t:L(f'M{540+300*math.cos(t):.1f},{380+300*math.sin(t):.1f}L{540+340*math.cos(t):.1f},{380+340*math.sin(t):.1f}','#FF3038',15))(math.radians(140+k*13)) for k in range(20,6,-1)])
# too heavy: one bar, two people
def lifter(x): return G(L('M-46,-34L-82,-194M46,-34L82,-194','#f1f1f5',36),C(0,-118,41,'#f1f1f5'),P('M-52,-46Q0,-60 52,-46L30,62H-30Z','#f1f1f5',stroke='#f1f1f5',stroke_width=30,stroke_linejoin='round'),L('M-24,60L-82,112L-62,206M24,60L82,112L62,206','#f1f1f5',42),L('M-62,212H-92M62,212H92','#f1f1f5',26),transform=f'translate({x} 446)')
def disc3(x,y,ry,d): rx=ry*.3; t=30*d; return G(E(x+t,y,rx,ry,'#5c060a'),R(min(x,x+t),y-ry,30,2*ry,0,'#7d0d12'),E(x,y,rx,ry,'url(#r)'),E(x,y,rx*.74,ry*.74,'none',stroke='rgba(255,255,255,.35)',stroke_width=5),E(x,y,rx*.3,ry*.3,'#3d0609'),E(x,y,rx*.16,ry*.16,'#d6d6de'))
d('too-heavy','r',L('M60,674H1020','#8e8e99',8),L('M296,674l-26,22l22,16M366,674l14,24M714,674l-12,24M784,674l26,20l-16,18','#8e8e99',5),G(L('M96,300Q540,186 984,300','#0a0a0c',34),L('M96,300Q540,186 984,300','#b9b9c3',24),L('M106,292Q540,178 974,292','#fff',5)),lifter(366),lifter(714),G(disc3(190,280,150,1),disc3(890,280,150,-1),disc3(112,300,196,1),disc3(968,300,196,-1),filter='url(#gr)'),G(R(372,56,336,138,26,'url(#r)'),R(376,60,328,58,22,'url(#gl)'),T(540,127,'100 W',94,w=900),filter='url(#gr)'))
# which one lasts: two candles
def flame(x,y,s,c1,c2,g): return G(P('M0,-150C60,-80 74,-40 60,4C48,40 20,50 0,50S-48,40 -60,4C-74,-40 -30,-80 0,-150Z',c1),P('M0,-70C28,-30 34,-10 28,12C22,32 10,38 0,38S-22,32 -28,12C-34,-10 -10,-30 0,-70Z',c2),transform=f'translate({x} {y}) scale({s})',filter=g)
d('which-one-lasts','g',R(60,640,960,14,7,'#3a3a41'),E(300,640,190,30,'#000',opacity='.6',filter='url(#b8)'),G(P('M130,640C120,600 170,590 186,560C196,520 220,508 300,508S404,520 414,560C430,590 480,600 470,640Z','url(#w)'),P('M196,560C206,520 230,512 300,512S394,520 404,560C390,600 372,560 350,570S316,620 296,590S250,560 232,580S200,590 196,560Z','#fff'),E(300,524,70,13,'#b9b9c3')),L('M300,522C300,500 308,494 304,480','#17171a',8),L('M304,470C270,420 340,390 306,330S330,250 300,190','#77777f',10,opacity='.7',filter='url(#b3)'),
 E(760,300,300,300,'url(#Lg)'),G(R(666,250,188,390,20,'url(#v9)'),P('M666,270C660,240 700,236 760,236S860,240 854,270V330C850,356 832,350 830,326C826,296 800,300 798,330C796,380 770,386 768,340C764,300 720,300 716,330C712,352 670,350 666,322Z','#fff'),E(760,254,72,13,'#c9c9d2')),'<linearGradient id="v9" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8b8b96"/><stop offset=".3" stop-color="#fff"/><stop offset=".65" stop-color="#d6d6de"/><stop offset="1" stop-color="#77777f"/></linearGradient>',L('M760,252V206','#17171a',9),flame(760,176,.9,'url(#w)','#34d673','url(#gg)'),
 T(300,110,'100 W',92,'#8e8e99',w=900),L('M150,128L450,92','#FF3038',11),no(300,220,0)[0:0],R(684,470,152,76,18,'#17171a'),T(760,508,'30 W',52,w=900),ok(900,250,46))

# --- how each picture moves -------------------------------------------------
# MOVE[name] = [(parts, moment, delay, how, options), ...]. parts = an index, (a, b) = a to b together, [a, b, ...] = each on its own with the same motion.
# moment 0 = the page opens, 1, 2, ... = the spoken words given as times=. how = a name from RedStage.HOW, or
# "go" (from, to), "burst" (each part flies out from a point), "wave" (one after the other), "type" (uncovered like typed text), "shake", "hit".
# Parts that are not named stand there from the start. SAY[name] = what happens at moments 1, 2, ...
def _o(x,y,**k): return dict(o=(x,y),**k)
MOVE={
'login-window':[(11,0,.1,'pop',dict(sound='panel')),(9,1,0,'go',dict(frm={'scaleX':-1.38},to={'scaleX':1},o=(676,350),d=.6,ease='power3.inOut',sound='whoosh-soft')),(6,1,.3,'fade',dict(d=.3)),((7,8),1,.45,'fade',dict(d=.25,sound='impact'))],
'cracked-block':[(0,0,0,'pop',dict(sound='panel')),(1,1,0,'growy',_o(500,110,d=.22,ease='power3.in',sound='glitch')),(9,1,.1,'fade',{}),([2,3,4,5,6,7,8],1,.12,'burst',_o(500,360))],
'seven-sites-of-ten':[(3,1,0,'inside',dict(y=430,d=.8,ease='power2.out',sound='whoosh-soft')),(7,1,.35,'pop',dict(sound='impact'))],
'sites-switched-off':[((0,1),0,0,'drop',dict(sound='panel')),((3,4),1,0,'go',dict(frm={'x':-54,'y':-46},to={'x':0,'y':0},d=.2,ease='back.out(2.4)',o=(966,440))),(5,1,.06,'pop',{}),(2,1,.16,'slam',dict(sound='glitch'))],
'shield-under-attack':[((0,1),0,0,'pop',dict(sound='panel')),(2,1,0,'fade',dict(x=-420,y=-170,d=.16,ease='power3.in',sound='impact')),(3,1,.14,'fade',dict(x=420,y=-200,d=.16,ease='power3.in',sound='tick')),(4,1,.28,'fade',dict(x=420,y=140,d=.16,ease='power3.in',sound='tick')),(5,1,.42,'fade',dict(x=-300,y=150,d=.16,ease='power3.in',sound='tick')),((0,1),1,.14,'shake',{})],
'ten-year-ring':[((0,25),0,0,'pop',dict(sound='panel')),([15,16,17,18,19,20,21,22,23,24,25],0,.3,'wave',dict(d=.1,step=.05)),((26,28),1,0,'pop',_o(345,218,sound='impact')),((29,30),1,.14,'pop',{})],
'magnifier-on-code':[((11,18),1,-.3,'fade',dict(x=460,y=330,d=.55,ease='power3.out',sound='zoom')),((11,18),1,.3,'hit',dict(to=1.05,o=(500,318)))],
'wall':[((0,2),1,0,'fade',{}),((9,11),1,0,'pop',_o(540,356,scale=.2,sound='impact')),([5,6,7,8],1,.02,'burst',_o(540,356,d=.4))],
'terminal':[((0,1),0,0,'pop',dict(sound='panel')),(3,1,0,'type',dict(d=.32,sound='typing')),(4,1,0,'go',dict(frm={'x':-250},to={'x':0},d=.32,ease='none')),(5,2,0,'slam',dict(sound='error'))],
'hacker-inside-the-server':[((3,5),0,.06,'rise',dict(sound='whoosh-soft')),(6,1,0,'fade',dict(sound='glitch')),(7,1,.2,'pop',{}),(7,1,.6,'hit',dict(n=2))],
'open-lock':[(0,0,0,'drop',dict(sound='panel')),(1,1,0,'pop',dict(sound='error')),(2,2,0,'pop',dict(sound='error'))],
'switches':[((3,4),0,0,'drop',dict(sound='panel')),([0,5],1,0,'fade',dict(y=-260,d=.3,ease='back.out(1.3)',sound='pop')),([1,6],2,0,'fade',dict(y=-260,d=.3,ease='back.out(1.3)',sound='pop')),([2,7],3,0,'fade',dict(y=-260,d=.3,ease='back.out(1.3)',sound='pop'))],
'site-with-a-question':[(0,0,0,'pop',dict(sound='panel')),(1,1,-.3,'fade',dict(x=170,y=130,d=.3,ease='power2.out')),(1,1,.04,'hit',dict(to=.84,o=(850,520),sound='mouse'))],
'offline-stamp':[((2,12),0,.1,'go',dict(frm={'y':-560},to={'y':0},d=.55,ease='bounce.out',clip=(132,136,816,560),sound='whoosh-soft')),(16,0,.1,'go',dict(frm={'y':-560},to={'y':0},d=.55,ease='bounce.out',clip=(132,136,816,560))),(18,0,.62,'drop',dict(sound='click')),(17,1,0,'slam',dict(sound='stamp'))],
'cut-line':[(13,0,.05,'rise',dict(sound='whoosh-soft')),((2,6),1,.04,'fade',dict(d=.05)),((7,11),1,.04,'fade',dict(d=.05)),(0,1,.02,'go',dict(frm={'x':74},to={'x':0},d=.26,ease='back.out(2.6)',o=(170,300),sound='glitch')),(1,1,.02,'go',dict(frm={'x':-74},to={'x':0},d=.26,ease='back.out(2.6)',o=(910,300))),(13,1,0,'hit',dict(to=.93,o=(540,640)))],
'hidden-bug':[(18,1,-.1,'growy',_o(1004,262,d=.5,sound='whoosh-soft')),(10,1,-.1,'growy',_o(400,250,d=.5)),((14,16),1,.4,'pop',dict(sound='impact')),(17,1,.55,'pop',{})],
'three-versions':[([5,3,1],0,.05,'drop',dict(step=.09,sound='panel')),(0,1,0,'growx',_o(1130,452,d=.13,ease='none',sound='swipe')),(2,1,.13,'growx',_o(868,452,d=.13,ease='none')),(4,1,.26,'growx',_o(598,452,d=.13,ease='none')),(6,1,.39,'growx',_o(328,452,d=.1,ease='none')),(7,1,0,'fade',dict(x=1000,d=.5,ease='power1.inOut',sound='impact'))],
'torch':[(5,0,0,'rise',dict(sound='panel')),((0,2),1,-.05,'go',dict(frm={'rotation':24},to={'rotation':0},o=(353,500),d=.6,ease='power2.inOut',sound='whoosh-soft')),((3,4),1,.4,'fade',dict(d=.16,sound='impact'))],
'patched-block':[((0,1),0,0,'pop',dict(sound='panel')),(2,1,0,'slam',dict(sound='stamp')),(3,2,0,'pop',dict(sound='success'))],
'app-being-built':[((0,3),0,0,'fade',dict(d=.2)),([1,2,4],1,-.2,'go',dict(frm={'y':-112},to={'y':0},d=.7,ease='power2.inOut',sound='whoosh-soft')),(4,1,.5,'hit',dict(to=1.05,sound='impact'))],
'app-with-a-stamp':[(0,0,0,'pop',dict(sound='panel')),([5,6,7],1,0,'fade',dict(step=.12,y=-60,d=.2,ease='back.out(2)',sound='tick')),(8,1,.4,'fade',dict(sound='impact')),((3,4),2,0,'go',dict(frm={'y':-330},to={'y':0},d=.7,ease='bounce.out',o=(942,0),sound='whoosh-soft'))],
'code-editor-on-hold':[(0,0,0,'drop',dict(sound='panel')),((0,2),1,0,'go',dict(frm={'y':0},to={'y':22},d=.09,ease='power2.in',yoyo=True,repeat=1,sound='click')),(1,1,.05,'fade',{}),(2,1,.05,'fade',{})],
'three-seats':[(3,0,0,'rise',dict(sound='panel')),(0,1,0,'fade',dict(sound='click')),(4,1,.06,'pop',{}),(1,2,0,'fade',dict(sound='click')),(5,2,.06,'pop',{}),(2,3,0,'fade',dict(sound='click')),(6,3,.06,'pop',{})],
'change-the-idea':[(1,0,0,'pop',dict(sound='panel')),(4,0,.1,'fade',{}),(2,1,0,'fade',dict(x=-470,y=40,rotation=-220,scale=1.2,d=.5,ease='power2.in',sound='swipe')),(0,1,.2,'fade',dict(d=.3)),(3,1,.5,'pop',dict(sound='error')),(5,2,0,'growx',_o(310,350,d=.3,ease='back.out(1.4)',sound='success'))],
'under-the-line':[((3,4),0,.1,'left',dict(sound='panel')),(2,1,0,'fade',dict(y=470,d=.6,ease='power3.out',sound='whoosh-soft')),((6,7),1,.4,'pop',dict(sound='impact')),(5,1,.65,'pop',{})],
'stairs':[(1,0,0,'rise',dict(sound='panel')),(2,1,-.2,'climb',dict(steps=[(-422,244+0),(-316,183),(-211,122),(-106,61),(0,0)],d=.8,sound='tick')),(0,1,.6,'fade',dict(sound='success'))],
'roots':[((72,126),0,0,'pop',_o(540,306,sound='panel')),(127,1,0,'growy',_o(540,306,d=.7,ease='power3.out',sound='whoosh-soft'))],
'alarm-clock':[((1,6),0,0,'swing',_o(540,354,rotation=-160,d=.7,ease='back.out(1.3)',sound='whoosh-soft')),((1,6),1,0,'shake',dict(o=(540,354),sound='notify'))],
'marked-test':[(0,0,0,'drop',dict(sound='paper')),(1,1,-.1,'fade',dict(x=230,y=-190,d=.26,ease='power2.out',sound='marker'))],
'marked-test-accepted':[(7,0,.05,'drop',dict(sound='paper')),(8,1,0,'slam',dict(sound='click')),(9,1,.25,'pop',dict(sound='success'))],
'the-one':[((2,4),1,0,'fade',dict(d=.05,sound='click')),((3,4),1,.12,'go',dict(frm={'opacity':1},to={'opacity':.35},d=.05,ease='none',yoyo=True,repeat=3))],
'two-heroes':[(5,0,.05,'rise',dict(sound='whoosh-soft')),(8,1,0,'pop',dict(sound='pop')),(9,2,0,'pop',dict(sound='pop'))],
'bright-bulb':[(8,0,0,'drop',dict(sound='panel')),((0,1),1,0,'fade',dict(d=.05,sound='impact')),([2,3,4,5,6,7],1,.02,'burst',_o(330,320,d=.24)),((9,10),1,.12,'pop',{}),((0,1),1,.3,'go',dict(frm={'opacity':1},to={'opacity':.5},d=.05,ease='none',yoyo=True,repeat=3))],
'dimmed-bulb':[([*range(103,117)],1,.07,'go',dict(frm={'opacity':1},to={'opacity':0},d=.06,step=.024,ease='none')),((100,100),1,-.1,'go',dict(frm={'rotation':190},to={'rotation':0},o=(540,380),d=.75,ease='power3.inOut',sound='whoosh-soft')),((101,102),1,.5,'pop',dict(sound='impact'))],
'too-heavy':[([3,4],0,0,'rise',dict(sound='panel')),((2,2),1,-.1,'fade',dict(y=-330,d=.24,ease='power3.in')),((5,6),1,-.1,'fade',dict(y=-330,d=.24,ease='power3.in',sound='impact')),(1,1,.14,'fade',{}),(3,1,.12,'go',dict(frm={'scaleY':.94},to={'scaleY':1},o=(366,674),d=.3,ease='elastic.out(1,.5)')),(4,1,.12,'go',dict(frm={'scaleY':.94},to={'scaleY':1},o=(714,674),d=.3,ease='elastic.out(1,.5)'))],
'which-one-lasts':[((1,3),0,.05,'growy',_o(300,640,scaleY=1.7,d=.7,ease='power2.inOut',sound='panel')),(10,0,.1,'fade',{}),(4,1,0,'fade',{}),(11,1,0,'growx',_o(150,128,d=.25,sound='marker')),((6,14),0,.05,'pop',{}),(5,2,0,'fade',{}),(15,2,.05,'pop',dict(sound='success'))],
}
SAY={'login-window':('the door swings open',),'cracked-block':('it cracks',),'seven-sites-of-ten':('the globe fills and the number lands',),'sites-switched-off':('the plug jumps out, the sign lands',),'shield-under-attack':('arrows hit it from every side',),
'ten-year-ring':('the bug is in the middle',),'magnifier-on-code':('the glass stops on the red line',),'wall':('it breaks through',),'terminal':('the command is typed','the answer lands'),'hacker-inside-the-server':('the eyes light up',),'open-lock':('first label','second label'),
'switches':('first card','second card','third card'),'site-with-a-question':('yes is pressed',),'offline-stamp':('the stamp hits',),'cut-line':('the cable is cut',),'hidden-bug':('down through the years to the bug',),'three-versions':('the bug shoots through all of them',),'torch':('the light finds the bug',),
'patched-block':('the plasters go on','the tick'),'app-being-built':('the crane lowers the part',),'app-with-a-stamp':('the digits land','the spider drops'),'code-editor-on-hold':('the key is pressed',),'three-seats':('first','second','third'),'change-the-idea':('the paper flies into the bin','the new idea turns over'),
'under-the-line':('the mountain rises and stops under the line',),'stairs':('somebody climbs to the top',),'roots':('the roots spread',),'alarm-clock':('it shakes',),'marked-test':('the pen marks it',),'marked-test-accepted':('it is pinned on the door',),'the-one':('one window comes on',),
'two-heroes':('first name','second name'),'bright-bulb':('it lights up',),'dimmed-bulb':('the knob turns down',),'too-heavy':('the weight lands on them',),'which-one-lasts':('one is finished','the other wins')}
# the Arabic words in the pictures, for a video in English (pic uses them by itself)
EN={'سنين':'years','الباب محلول':'The door is open','الحسابات':'Accounts','البيانات':'Data','الملفات':'Files','السيت ديالك بـ PHP؟':'Is your site on PHP?','اه':'Yes','لا':'No','10 سنين':'10 years','كتصايبها بـ AI':'Built with AI','هاد الفكرة':'This idea','فكرة أخرى':'Another idea'}
ROOM={'اه':250,'لا':250}      # words that stand in a wide place: a longer one may take this width (at size 100)
assert set(MOVE)==set(D)==set(SAY)
