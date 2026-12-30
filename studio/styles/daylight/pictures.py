"""Daylight: the 54 ready pictures. Each one tells one idea on a board of 1080 x 768, for 5 seconds of its own: `K.pic("id", t0, t1, "desk-bell", times=[...])` in daylight.py
puts it in the frame and moves its moments onto the spoken words. INFO says what each is for and where its moments are; what they look like: pictures.jpg.
In the drawings, times are in % of those 5 seconds. The words on them are examples: change them with words={"contrats": "clients"} so that they are said or true."""
import math, random, re
from light import *            # noqa: F401,F403
from light import _bz, _gr

INFO = {
# name: (for a line about, [(% of its 5 s, what happens there, sound), ...]); the last one is always the blue key tag
"desk-bell": ("a sale, a signature, good news", [(12, "first contract, the bell rings", "notify"), (27, "second", "notify"), (42, "third", "notify"), (49.4, "contrats", "stamp")]),
"many-hats": ("founder life, doing everything alone", [(10.2, "Commercial", "pop"), (20.2, "Support", "pop"), (30.2, "Comptable", "pop"), (40.2, "Concierge", "pop"), (48.4, "Le CEO", "stamp")]),
"runway": ("months of cash left, launching", [(9, "the first month falls away", "swipe"), (42, "it takes off", "whoosh-soft"), (54.4, "On décolle", "stamp")]),
"3-12-am": ("a guest message in the night, urgent calls", [(12, "3 h 12, first message", "notify"), (34, "second message", "notify"), (50, "he opens his eyes", "pop"), (58.4, "Debout !", "stamp")]),
"the-tenth": ("the number of homes from which one can live of it", [(7, "the first window", "tick"), (43, "the ninth", "tick"), (51, "the tenth", "success"), (58.4, "On en vit", "stamp")]),
"tea-first": ("calm, a break, morning habits", [(12, "the phone buzzes, he pours", "notify"), (40, "third buzz, the glass is full", "notify"), (58.4, "Le thé d’abord", "stamp")]),
"one-app": ("what an app does, all tools in one", [(19, "calendar", "pop"), (28, "messages", "pop"), (37, "cleaning", "pop"), (46, "money", "pop"), (54.4, "Une seule appli", "stamp")]),
"sketch-to-app": ("building, launching, a new feature", [(1, "the pencil starts", "marker"), (39, "the real phone lands", "whoosh-soft"), (56.4, "La V1", "stamp")]),
"wrong-keys": ("testing every tool, why you built your own", [(6, "Excel jams", "click"), (16, "WhatsApp jams", "click"), (26, "Logiciels jams", "click"), (39.5, "the blue key turns, the door opens", "success"), (57.4, "La nôtre", "stamp")]),
"iceberg": ("behind the scenes, what nobody sees", [(15, "Les appels", "pop"), (22, "Les tests", "pop"), (29, "Les refus", "pop"), (36, "Le terrain", "pop"), (54.4, "Le vrai travail", "stamp")]),
"while-you-sleep": ("automation, peace of mind", [(9, "Contrat signé", "pop"), (21, "Code envoyé", "pop"), (33, "Ménage planifié", "pop"), (54.4, "Sans vous", "stamp")]),
"all-over-morocco": ("where we work, new cities", [(8, "Tanger", "swipe"), (18, "Casablanca", "swipe"), (28, "Marrakech", "swipe"), (38, "Agadir", "swipe"), (54.4, "Partout au Maroc", "stamp")]),
"ring-the-doorbell": ("book a demo, the end of a video", [(9, "first ring", "notify"), (20, "second ring", "notify"), (35, "the door opens, he waves", "whoosh-soft"), (54.4, "Lien en bio", "stamp")]),
"the-road": ("a founder's story, the introduction", [(9, "Concierge", "pop"), (25, "10 apparts sur WhatsApp", "pop"), (38, "On construit", "pop"), (53.4, "L’appli", "stamp")]),
"on-stage": ("pitching, events", [(3, "the curtain opens", "whoosh-soft"), (43.5, "the ten seconds are over", "tick"), (52.4, "Convaincus !", "stamp")]),
"two-doors": ("a hard choice, going all in", [(8, "he looks at one", "swipe"), (24, "he looks at the other", "swipe"), (36, "it opens, he walks in", "whoosh-soft"), (58.4, "On y va", "stamp")]),
"one-thank-you": ("motivation, feedback, hard weeks", [(8, "une nuit blanche", "pop"), (17, "un refus", "pop"), (26, "un bug", "pop"), (47, "Merci !", "stamp")]),
"rollercoaster": ("the ups and downs of a week", [(16, "1er client", "pop"), (29, "Un bug", "error"), (45, "2e client", "pop"), (52.4, "On continue", "stamp")]),
"a-client-leaves": ("losing a client, honesty, follow-up", [(13, "a key falls", "swipe"), (20, "Un client nous quitte", "pop"), (36, "the phone rings", "notify"), (50.4, "On l’appelle", "stamp")]),
"the-corridor": ("opening an episode of a series", [(12, "doors go by", "whoosh-soft"), (42, "door 4 opens", "click"), (54.4, "Épisode 4", "stamp")]),
"the-discount": ("guests who bargain, prices", [(5, "a small gesture?", "pop"), (15, "Combien ?", "pop"), (27, "−60 % ?", "pop"), (47, "the lamp goes out", "click"), (54.4, "Bonne nuit", "stamp")]),
"rewind": ("a founder's story, how it was before", [(3, "it rewinds", "rewind"), (41, "10 logements", "click"), (50.4, "Avant l’appli", "stamp")]),
"all-in-your-head": ("overload, delegating, hiring", [(8, "the first job flies in", "pop"), (31, "the sixth, the head shakes", "pop"), (45, "Ménage leaves", "swipe"), (51, "Clés leave", "swipe"), (62.4, "Déléguez", "stamp")]),
"welcome-kit": ("guest welcome, small touches", [(8, "towels", "pop"), (17, "water", "pop"), (26, "soap", "pop"), (35, "keys", "pop"), (51.4, "Bienvenue", "stamp")]),
"price-by-night": ("pricing, weekends, earning more", [(14, "week nights go down", "swipe"), (28.4, "friday goes up", "swipe"), (32, "saturday, the highest", "swipe"), (52.4, "+30 % le samedi", "stamp")]),
"office-on-wheels": ("a founder's day, working from anywhere", [(8, "Résa confirmée", "pop"), (19, "Ménage lancé", "pop"), (30, "Check-in fait", "pop"), (50.4, "Mon bureau", "stamp")]),
"day-off": ("rest, balance, delegating", [(8, "the messages go down", "notify"), (43, "zero", "success"), (53.4, "Jour off", "stamp")]),
"two-batteries": ("late nights, screen time", [(5, "20 h, it starts to drain", "data"), (44, "minuit, 4 %", "error"), (52.4, "Au lit !", "stamp")]),
"one-message": ("guest questions, automatic messages", [(2, "the first question", "notify"), (23.6, "47 messages", "notify"), (40, "1 message", "success"), (44.4, "1234", "stamp")]),
"guest-review": ("reviews, unfair notes", [(4, "the stars land", "tick"), (24, "the comment", "marker"), (46, "one star falls", "swipe"), (56.4, "4 sur 5", "stamp")]),
"air-con": ("costs, electricity, waste", [(10, "the meter starts to run", "data"), (44, "20 h", "tick"), (53.4, "9 h pour rien", "stamp")]),
"welcome-book": ("the welcome book, fewer questions", [(14, "it opens", "paper"), (25, "Wifi", "pop"), (31, "Règles", "pop"), (37, "Parking", "pop"), (54.4, "1 seul lien", "stamp")]),
"three-homes": ("why three homes are not enough", [(5, "the first home", "pop"), (9, "500 × 18 = 9 000", "marker"), (19, "20 % = 1 800", "marker"), (34, "three homes", "pop"), (50.4, "5 400 MAD", "stamp")]),
"70-30": ("how to spend one's time", [(8, "it starts to turn", "whoosh-soft"), (30, "30 % opérationnel", "pop"), (49.4, "70 %", "stamp")]),
"four-doors": ("finding owners, ways to clients", [(9, "Entourage", "click"), (18, "Réseaux", "click"), (27, "Gardien", "click"), (36, "Flyers", "click"), (50.4, "4 portes", "stamp")]),
"nine-posts": ("Instagram, posting regularly", [(3, "the first post", "tick"), (31.8, "the ninth", "tick"), (41, "the owner calls", "notify"), (50.4, "Il t’appelle", "stamp")]),
"double-booking": ("double bookings, synchronised calendars", [(5, "Airbnb", "pop"), (16, "Booking lands on it", "error"), (43, "it slides away", "swipe"), (53.4, "0 double réservation", "stamp")]),
"one-calendar": ("the channel manager, all bookings together", [(10, "Airbnb", "pop"), (22, "Booking", "pop"), (34, "Abritel", "pop"), (48.4, "1 seul calendrier", "stamp")]),
"who-is-free": ("availability, answering fast", [(3, "4 people, 12 to 15?", "notify"), (18.4, "windows go off", "tick"), (40, "three stay", "pop"), (49.4, "libres", "stamp")]),
"cold-call": ("calling owners, the first contact", [(3, "it rings", "notify"), (42, "45 seconds", "tick"), (52.4, "« OK, montre-moi »", "stamp")]),
"twenty-no": ("refusals, not giving up", [(3.5, "the first no", "pop"), (40.5, "the twentieth", "pop"), (52.4, "1 oui", "stamp")]),
"three-contracts": ("signing, a good day", [(16, "first signature", "marker"), (29, "second", "marker"), (42, "third", "marker"), (55.4, "3 signés, 1 jour", "stamp")]),
"the-city-grows": ("growth, the numbers of a company", [(11, "the city lights up", "shimmer"), (39.2, "400", "tick"), (50.4, "+400 biens", "stamp")]),
"the-excel-file": ("why the app exists, old tools", [(9, "it grows", "whoosh-soft"), (29, "it cracks", "tear"), (52.4, "On l’a construit", "stamp")]),
"two-guests-one-door": ("double bookings, the night it goes wrong", [(25, "the suitcases bump", "error"), (46.4, "La même nuit", "stamp")]),
"month-end": ("the owner’s statement, what is left", [(28, "Revenus", "pop"), (33, "Frais", "pop"), (38, "Net pour lui", "pop"), (51.4, "9 300 MAD", "stamp")]),
"keys-handed-over": ("an owner who trusts us", [(9, "the key leaves the house", "whoosh-soft"), (33, "it hangs on the hook", "click"), (52.4, "Confié", "stamp")]),
"looks-in": ("owners abroad, transparency", [(6, "the months grow", "tick"), (31, "the best month", "success"), (50.4, "Il voit tout", "stamp")]),
"the-date-page": ("a new rule, a date", [(12, "the page tears off", "tear"), (31, "Demander la CIN, crossed out", "marker"), (37, "Imposer un contrat, crossed out", "marker"), (52.4, "20 novembre", "stamp")]),
"three-papers": ("check-in papers, who is the guest", [(5.5, "the selfie", "camera"), (17, "Contrat", "paper"), (27, "CIN", "paper"), (50.4, "C’est bien lui", "stamp")]),
"the-exception": ("a law, a rule that opens again", [(15, "it stops the contract", "error"), (33, "again", "click"), (41.4, "C’est la loi", "stamp")]),
"before-and-after": ("cleaning, photo proof, quality", [(12, "the light passes", "whoosh-soft"), (44, "the photo", "camera"), (52.4, "Photo à 14 h 32", "stamp")]),
"the-round": ("cleaning day, planning", [(8, "Check-out", "pop"), (20, "Ménage envoyé", "pop"), (32, "Photo reçue", "pop"), (49.4, "Prêt pour 15 h", "stamp")]),
"nine-groups": ("WhatsApp groups, disorder", [(5, "nine groups shake", "notify"), (38, "they become one list", "swipe"), (54.4, "1 seule liste", "stamp")]),
}

# pieces that more than one picture uses
def cloud(s,x,y,k,o=1): return f'<g transform="translate({x},{y}) scale({k})" opacity="{o}">'+pa('M-90,30C-128,30 -128,-20 -88,-22C-84,-66 -22,-78 0,-40C22,-62 74,-50 72,-12C112,-14 116,30 80,30Z',s.f('w'))+pa('M-84,30C-60,6 40,2 84,24C82,28 82,30 80,30Z','#CBD8E4',e=' opacity=".7"')+'</g>'
def car3(s,body='ah',man=True,spin=True,road=False): # wheels on y=0, about 560 wide, nose to the right
    F=s.f; g=pa('M-150,-128L-92,-222C-84,-236 -70,-242 -54,-242H72C92,-242 106,-236 118,-222L186,-128Z',F('k'))+pa('M-128,-130L-78,-212C-74,-220 -66,-224 -58,-224H4V-130ZM20,-130V-224H66C82,-224 92,-218 100,-208L156,-130Z','#DCE6EF')+pa('M-104,-130L-54,-216H-24L-74,-130ZM44,-130L94,-216L110,-196L72,-130Z',WH,e=' opacity=".55"')
    if man: g+=clip(s.u+'_cw',T(66,-168,head3(s,'open','smile'),0,.37)+pa('M10,-90C20,-116 110,-116 124,-90V-60H10Z',F('k')),pa('M20,-130V-224H66C82,-224 92,-218 100,-208L156,-130Z','#000'))
    g+=pa('M-262,-60C-266,-104 -250,-128 -206,-132H190C250,-126 282,-108 284,-64C284,-44 276,-34 260,-34H-240C-256,-34 -262,-44 -262,-60Z',F(body))+pa('M-250,-96C-240,-118 -226,-124 -200,-124H188C230,-120 256,-110 270,-92Z',WH,e=' opacity=".38"')+li('M12,-126V-48M-134,-126V-48','#1C77A7',4,' opacity=".6"')+rr(30,-100,34,8,4,F('s'))+rr(-116,-100,34,8,4,F('s'))
    g+=pa('M250,-104c18,4 28,12 32,30h-26c-10,0 -14,-14 -6,-30Z',WH)+rr(-264,-100,16,30,6,'#CF2F1B')+rr(-262,-52,550,18,9,F('kd'))
    hub=ci(0,0,47,F('bk'))+ci(0,0,28,F('s'))+''.join(pa(f'M0,0L{24*math.cos(q):.1f},{24*math.sin(q):.1f}','none',K,6) for q in [math.pi*2/5*i for i in range(5)])+ci(0,0,8,WH)
    for x in(-158,170): # road: the wheels slow down with the road (Z.run)
        g+=ci(x,-44,58,'#0B0D28')+T(x,-44,s.run(hub,'none','rotate(1080deg)',(0,0)) if road else s.g(hub,s.an([(0,'transform:none'),(100,'transform:rotate(360deg)')],'',.6),(0,0)) if spin else hub)
    return g
def cap3(s,x,y,w,h,t,m,size=46): m='a' if m=='ah' else m; return s.fx('s2',rr(x,y,w,h,h*.3,s.f(m)))+gloss(s,x,y,w,h,h*.24,.5)+tx(x+34,y+h/2+size*.35,t,size,ON if m=='a' else WH if m not in('w','wd') else K,UI,800)
def calb(s,x,y,w,h,x0,cw,n0=None,hd=''): # wall calendar with rings
    F=s.f; g=s.fx('sh',rr(x,y,w,h,34,F('w')))+pa(f'M{x},{y+34}a34,34 0 0 1 34,-34H{x+w-34}a34,34 0 0 1 34,34V{y+74}H{x}Z',F('a'))+pa(f'M{x+8},{y+34}a28,28 0 0 1 28,-28H{x+w-36}a28,28 0 0 1 28,28V{y+40}H{x+8}Z',F('gl'),e=' opacity=".5"')
    g+=''.join(rr(x+w*q-9,y-34,18,62,9,F('s')) for q in(.12,.31,.5,.69,.88))+(tx(x+40,y+54,hd,40,ON,UI,800) if hd else '')
    for i,d in enumerate(('lun','mar','mer','jeu','ven','sam','dim')):
        g+=tx(x0+cw*i+cw/2,y+122,d,36,SO,UI,800,'middle')+(tx(x0+cw*i+cw/2,y+174,str(n0+i),50,K,TITLE,800,'middle') if n0 else '')
        if i: g+=li(f'M{x0+cw*i},{y+(194 if n0 else 142)}V{y+h-30}','#D8E2EC',3)
    return g

# ---------------------------------------------------------------- the first seven
def p_desk_bell():
    s=Z('Lbell'); s.day(612,250,50,480,560); F=s.f; HIT=(12,27,42)
    bell=pa('M150,566C150,360 246,270 370,270C494,270 590,360 590,566Z',F('ah'))+pa('M150,566C150,360 246,270 370,270C494,270 590,360 590,566Z',F('dn'))
    bell+=s.fx('b4',li('M196,520C200,420 236,350 300,312',WH,22,' opacity=".55"'))+winref(258,412,1.35,-16,.8)+li('M560,520C552,440 530,384 500,346','#AAE7FE',7,' opacity=".7"')
    bell+=rr(112,556,516,40,20,F('s'))+rr(130,561,480,7,3.5,WH,' opacity=".8"')+pa('M152,596H588L574,622H166Z',F('kh'))
    knob=rr(350,222,40,56,6,F('s'))+rr(312,196,116,40,20,F('s'))+rr(328,202,84,8,4,WH,' opacity=".9"')
    kk=[(0,X(),None)]; sh=[(0,'transform:none')]
    for h in HIT:
        kk+=[(h-2,X(),'I'),(h,X(0,20),'B'),(h+4,X(),None)]
        sh+=[(h,'transform:none')]+[(h+1+i*1.5,f'transform:rotate({r}deg)') for i,r in enumerate((-3.2,2.6,-1.9,1.2,-.6))]+[(h+9,'transform:none')]
    kk+=[(100,X())]; sh+=[(100,'transform:none')]
    s+=s.cast(400,626,290,20,.55)
    s+=s.g(s.tf(knob,kk)+bell,s.an(sh),(370,622))
    for h in HIT: # sound
        for i,(dd,w) in enumerate((('M104,300C64,364 50,430 54,500',12),('M50,262C0,340 -14,430 -8,520',9))):
            for m in (0,1):
                a=li(dd,AC,w); a=f'<g transform="translate(740,0) scale(-1,1)">{a}</g>' if m else a
                s+=s.g(a,s.an([(0,'opacity:0;transform:scale(.9)'),(h+i*1.4,'opacity:0;transform:scale(.9)'),(h+i*1.4+.6,f'opacity:.95;transform:scale(.94);animation-timing-function:{OUT_}'),(h+i*1.4+9,'opacity:0;transform:scale(1.07)'),(100,'opacity:0;transform:scale(1.07)')],'opacity: 0'),(370,440))
    for i,(x,y,r) in enumerate(((776,560,-13),(842,548,0),(908,560,13))): # signed pages, each lands as the bell rings
        pg=s.fx('sh',rr(-88,-126,176,238,12,F('w')))+rr(-62,-96,84,14,7,K)+''.join(rr(-62,-66+j*26,q,10,5,'#BBC8D4') for j,q in enumerate((124,108,120)))+li('M-62,68c18,-46 30,-40 24,-8c18,-30 30,-24 28,-2c18,-20 36,-12 66,-18',AC,9)+li('M-62,86H62','#CAD6E1',4)
        s+=s.tf(f'<g transform="translate({x},{y}) rotate({r})">{pg}</g>',[(0,X(120,-760,40)),(HIT[i]-6,X(120,-760,40),'I'),(HIT[i],X(0,8,-2),'O'),(HIT[i]+3,X())],(x,y))
    s+=s.ltag(0,342,100,'contrats',68,45,way='right',right=1036)
    random.seed(4) # zellige confetti
    for i in range(16):
        a=-2.95+i*.172+random.uniform(-.05,.05); d=random.uniform(250,470); x=370+math.cos(a)*d*1.15; y=300+math.sin(a)*d*.62; z=random.uniform(9,17)
        if 720<x<980 and y>40: continue
        c=(AC,WH,K,'#A0E4FF')[i%4]; sp=random.choice((-1,1))*random.randint(40,100)
        s+=s.g(pa(star8(x,y,z),c),s.an([(0,f'opacity:0;transform:translate({370-x:.0f}px,{250-y:.0f}px) scale(.2)'),(42,f'opacity:0;transform:translate({370-x:.0f}px,{250-y:.0f}px) scale(.2)'),(42.4,f'opacity:1;transform:translate({370-x:.0f}px,{250-y:.0f}px) scale(.4);animation-timing-function:{OUT_}'),(56,f'opacity:1;transform:rotate({sp//2}deg);animation-timing-function:ease-in'),(80,f'opacity:0;transform:translate({sp//10}px,70px) rotate({sp}deg)'),(100,f'opacity:0;transform:translate({sp//10}px,70px) rotate({sp}deg)')],'opacity: 0'),(round(x),round(y)))
    s+=s.num([(0,'0'),(HIT[0],'1'),(HIT[1],'2'),(HIT[2],'3')],842,238,230)
    return s.done('Three signed pages land, the bell rings each time, and the number climbs to 3.')

def p_many_hats():
    s=Z('Lhats'); s.front=True; s.day(0,210,30,500,700); F=s.f; H0=(6,16,26,36)
    def brim(rx,ry,f,y=0): return f'<ellipse cx="0" cy="{y+5}" rx="{rx}" ry="{ry}" fill="{SH}" opacity=".55"></ellipse><ellipse cx="0" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}"></ellipse>'
    hat=[]
    hat.append((brim(142,19,F('c'))+pa('M-80,2C-90,-58 -70,-96 -42,-96C-20,-96 -14,-84 0,-84C14,-84 20,-96 42,-96C70,-96 90,-58 80,2C40,14 -40,14 -80,2Z',F('c'))+pa('M-84,-26C-40,-14 40,-14 84,-26L81,2C40,14 -40,14 -81,2Z',F('kh'))+spec('M-62,-40C-64,-64 -56,-78 -46,-82',9,.5),82))
    hat.append((pa('M0,4C70,-14 176,-10 206,14C170,26 70,28 0,16Z',F('wd'))+pa('M-90,8C-94,-62 -52,-92 0,-92C52,-92 94,-62 90,8C44,20 -44,20 -90,8Z',F('wh'))+li('M0,-90C-22,-60 -26,-20 -24,14M0,-90C22,-60 26,-20 24,14','#BDCCD9',4)+pa('M8,8C70,-6 176,-6 206,14C160,12 70,18 8,20Z',F('w'))+rr(-13,-101,26,14,7,F('wd')),76))
    hat.append((brim(118,17,F('kh'))+pa('M-74,0V-94C-40,-84 40,-84 74,-94V0C40,12 -40,12 -74,0Z',F('kh'))+f'<ellipse cx="0" cy="-94" rx="74" ry="12" fill="#3C496D"></ellipse>'+pa('M-75,-32C-40,-20 40,-20 75,-32V-6C40,6 -40,6 -75,-6Z',F('wh'))+spec('M-52,-78V-44',8,.45),88))
    hat.append((pa('M-82,-4L-76,-78C-40,-68 40,-68 76,-78L82,-4C40,12 -40,12 -82,-4Z',F('ah'))+f'<ellipse cx="0" cy="-78" rx="76" ry="14" fill="#92E1FF"></ellipse><ellipse cx="0" cy="-79" rx="60" ry="9" fill="#74D9FE"></ellipse>'+pa('M-83,-22C-40,-8 40,-8 83,-22L82,-4C40,12 -40,12 -82,-4Z',F('s'))+pa(star8(0,-38,17),WH)+spec('M-56,-60L-58,-30',8,.6),70))
    man=lambda ey: (pa('M-200,300V236C-200,150 -120,126 -46,108H46C120,126 200,150 200,236V300Z',F('k'))+pa('M-58,110L0,196L58,110Z',F('w'))+pa('M-58,110L-92,128L-44,232L0,196Z',F('kd'))+pa('M58,110L92,128L44,232L0,196Z',F('kd'))+rr(-36,60,72,82,26,F('wd'))
      +f'<ellipse cx="-88" cy="12" rx="17" ry="21" fill="#D3DDE6"></ellipse><ellipse cx="88" cy="12" rx="17" ry="21" fill="#C3D0DC"></ellipse><ellipse cx="0" cy="0" rx="87" ry="97" fill="{F("sk")}"></ellipse>'
      +pa('M-92,4C-108,-88 -60,-128 8,-128C76,-128 108,-84 92,4C88,-28 76,-48 56,-60C16,-44 -36,-44 -64,-60C-80,-44 -88,-24 -92,4Z',F('k'))+spec('M-66,-84C-46,-108 -14,-112 20,-110',8,.3)
      +f'<ellipse cx="-50" cy="34" rx="17" ry="10" fill="#8FE0FF" opacity=".28"></ellipse><ellipse cx="50" cy="34" rx="17" ry="10" fill="#8FE0FF" opacity=".28"></ellipse>'+ey+li('M-28,46q28,25 56,0',K,8))
    eyes=s.tf(ci(-32,6,10.5,K)+ci(32,6,10.5,K)+ci(-29,2,3.4,WH)+ci(35,2,3.4,WH),sum([[(h,X(),'O'),(h+3,X(0,-9),None),(h+6.5,X(0,-9),'m'),(h+9,X(),None)] for h in H0],[(0,X())]))
    sq=[(0,'transform:none')]
    for h in H0: sq+=[(h+4.2,'transform:none;animation-timing-function:'+OUT_),(h+5.4,'transform:scale(1.02,.955);animation-timing-function:'+BCK),(h+9.2,'transform:none')]
    sq+=[(100,'transform:none')]
    st=''; y=-98; tops=[]
    for i,(g,hh) in enumerate(hat):
        one=f'<g filter="url(#{s.u}_s2)">{g}</g>'; tops.append(y)
        a=H0[i]; el=s.tf(f'<g transform="translate(0,{y})">{one}</g>',[(0,X(0,-700,-12)),(a-.6,X(0,-700,-12),'I'),(a+4.2,X(0,8,1),'O'),(a+6.5,X())],(0,y))
        st+=s.bob(el,.5+i*.55,(3,2.8,2.6,2.4)[i],(0,y+10)); y-=hh
    s+=s.g(f'<g transform="translate(330,478)">{s.g(man(eyes)+st,s.an(sq),(0,300))}</g>','')
    for i,(t,ty) in enumerate(zip(('Commercial','Support','Comptable','Concierge'),tops)):
        yy=478+ty-32; w=tw(t,42)+76; hot=i==3
        q=s.tf(li(f'M{(560,560,500,470)[i]},{yy}H640',WH,6)+s.fx('s2',rr(640,yy-33,w,66,33,F('a') if hot else F('w')))+rr(652,yy-29,w-24,24,12,F('gl'),' opacity=".6"')+tx(678,yy+15,t,42,ON if hot else K,UI,800),[(0,X(60),None,0),(H0[i]+4.2,X(60),'O',0),(H0[i]+8,X(),None,1)]); s+=q
    s+=s.ltag(0,664,118,'Le CEO',84,44,way='right',right=1036)
    return s.done('Four hats drop on one head: sales, support, accounts, concierge.')

def p_runway():
    s=Z('Lrun'); s.sky(); F=s.f
    for x,y,k,d,o in ((900,150,.9,-46,.95),(700,250,.55,-26,.8),(520,120,.42,-18,.65)): s+=s.tf(cloud(s,x,y,k,o),[(0,X(-d),'l'),(100,X(d))])
    FALLS=(9,16,22,27,33); W_=158; x0=30; yy=536
    def slab(i):
        x=x0+i*W_; return f'<g transform="translate({x},{yy})">'+pa('M0,66L46,0H198L152,66Z',F('c'))+pa('M0,66L46,0H198L152,66Z',F('k'),e=' opacity=".55"')+pa('M0,66H152V112H0Z',F('kd'))+pa('M152,66L198,0V46L152,112Z','#0B0D28')+li('M46,1H197',"#BACAD9",3,' opacity=".8"')+li('M1,67H151',"#8FA1B2",3,' opacity=".7"')+pa('M56,38L64,27H146L138,38Z',WH)+'</g>'
    s+=s.g(s.bob(slab(5),4,2.6,(0,0),'y'),'')
    for i in range(4,-1,-1):
        a=FALLS[i]; cx=x0+i*W_+90
        s+=s.tf(slab(i),[(0,X(),None,1),(a-3,X(),'i',1),(a-1.5,X(3,2,1.2),'i',1),(a,X(-3,3,-1.4),'I',1),(a+9,X(-34,330,-24 if i%2 else 21),None,1)],(cx,yy+60))
    bodyp='M-226,6C-226,-34 -170,-52 -100,-54H96C168,-54 222,-22 232,10C222,38 160,48 96,48H-110C-180,48 -226,36 -226,6Z'
    plane=pa('M-190,-30L-252,-142H-190L-112,-46Z',F('a'))+spec('M-232,-130H-194L-130,-52',5,.55)+pa('M-206,2L-268,-26H-214L-150,6Z',F('ad'))
    plane+=pa(bodyp,F('w'))+f'<clipPath id="{s.u}_pb"><path d="{bodyp}"></path></clipPath><g clip-path="url(#{s.u}_pb)">'+pa('M-240,16C-100,34 100,34 240,10V70H-240Z','#9EAFBF',e=' opacity=".75"')+pa('M-240,8C-100,24 100,24 240,2V12C100,34 -100,34 -240,18Z',AC)+'</g>'
    plane+=spec('M-150,-40H90',8,1)+pa('M158,-40C196,-30 214,-14 220,-2H168C158,-2 152,-10 152,-20Z',F('kd'))+spec('M170,-30C190,-24 200,-16 206,-10',4,.5)+''.join(rr(-122+i*40,-24,22,24,9,F('kd')) for i in range(7))
    plane+=f'<g filter="url(#{s.u}_s2)">'+pa('M30,18L-104,118H-52L118,22Z',F('wd'))+pa('M30,18L-104,118L-92,118L52,18Z',WH,e=' opacity=".6"')+'</g>'+rr(-46,60,92,40,20,F('s'))+f'<ellipse cx="42" cy="80" rx="10" ry="19" fill="{K}"></ellipse>'
    gear=li('M150,44V84M-60,44V88',"#6C7F9A",9)+ci(150,92,17,F('bk'))+ci(150,92,6,SL)+ci(-60,94,19,F('bk'))+ci(-60,94,7,SL)
    pk=[(0,X(120,470),'I'),(38,X(690,470),'O'),(42,X(744,440,-8),'O'),(60,X(812,318,-15),'l'),(100,X(836,304,-15.5))]
    s+=s.tf(f'<g filter="url(#{s.u}_b10)" opacity=".5"><ellipse cx="0" cy="102" rx="200" ry="13" fill="{SH}"></ellipse></g>',[(0,X(120,470),'I',1),(38,X(690,470),'O',1),(44,X(760,480,0,.8),None,0)])
    s+=s.tf(s.tf(gear,[(0,'none',None),(44,'none','m'),(52,'translateY(-30px) scaleY(.3)')],(0,40))+plane,pk)
    for i,(y,l) in enumerate(((400,150),(446,230),(492,120))): s+=s.tf(li(f'M0,{y}h{l}',WH,7),[(0,X(-260),None,0),(20+i*2,X(-260+i*30),'l',.9),(38,X(330+i*30),'l',.9),(42,X(420+i*30),None,0)])
    s+=s.num([(0,'6'),(FALLS[0],'5'),(FALLS[1],'4'),(FALLS[2],'3'),(FALLS[3],'2'),(FALLS[4],'1')],132,232,240)
    s+=tx(222,150,'mois',72,K,TITLE,800)+tx(222,212,'de trésorerie',46,SO,UI,700)
    s+=s.ltag(70,640,140,'On décolle',92,50)
    return s.done('A plane races along a runway whose slabs fall away as the months of cash go from 6 to 1, and takes off from the last one.')

def p_3_12_am():
    s=Z('Lnight'); s.night(0); F=s.f; ON=(12,34); WAKE=50
    win=pa(archp(70,54,250,330),'#0D0E2C')+f'<clipPath id="{s.u}_wn"><path d="{archp(70,54,250,330)}"></path></clipPath><g clip-path="url(#{s.u}_wn)">'+_gr(s.u+'_sky',[(0,'#5E7190'),(1,'#93A9C2')])+rr(70,54,250,330,0,f'url(#{s.u}_sky)')
    for i,(x,y,r) in enumerate(((110,170,4),(270,150,5),(140,250,3.5),(292,226,4),(236,96,4))): win+=s.g(ci(x,y,r,WH),s.an([(0,'opacity:.25;animation-timing-function:ease-in-out'),(50,'opacity:1;animation-timing-function:ease-in-out'),(100,'opacity:.25')],'',(1.1,1.7,2.1,1.4,2.4)[i]))
    win+=s.fx('gy',pa(crescent(178,170,40,196,158,36),F('y')))+''.join(rr(x,y,w,200,4,'#0E0F2E') for x,y,w in((70,312,50),(116,290,46),(166,324,60),(222,280,38),(264,306,60)))+''.join(rr(x,y,8,11,2,LIT) for x,y in((130,306),(146,306),(130,326),(232,298),(240,320),(286,330),(90,334)))+'</g>'
    s+=win+pa(archp(70,54,250,330),'none','#596B89',14)+li('M195,54V384M70,224H320','#596B89',8)+li('M60,392H330','#71849E',14)
    # phone light in the room
    fl=[(0,'opacity:.04')]
    for a in ON: fl+=[(a,'opacity:%s'%('.04' if a==ON[0] else '.8')),(a+.6,f'opacity:1;animation-timing-function:ease-out'),(a+6,'opacity:.8')]
    fl+=[(100,'opacity:.88')]
    s+=s.g(f'<ellipse cx="884" cy="430" rx="640" ry="520" fill="{F("Lg")}"></ellipse><ellipse cx="884" cy="430" rx="330" ry="300" fill="{F("Lw")}" opacity=".5"></ellipse>',s.an(fl))
    # bed
    bed=rr(16,430,40,330,14,F('k'))+rr(30,640,640,150,18,F('kd'))+s.fx('s2',f'<g transform="rotate(-7 170 590)">{rr(66,540,240,104,46,F("wd"))}</g>')
    s+=bed
    hd=lambda e,m: f'<g transform="translate(228,540) rotate(-14)">'+f'<ellipse cx="0" cy="0" rx="62" ry="68" fill="{F("sk")}"></ellipse>'+pa('M-66,6C-78,-64 -44,-92 8,-92C56,-92 78,-60 66,4C62,-20 54,-34 40,-42C12,-32 -26,-32 -46,-42C-58,-32 -62,-16 -66,6Z',F('k'))+e+m+'</g>'
    W0=X(); shut=li('M-34,8q11,9 22,0M12,8q11,9 22,0',K,6)+li('M-14,36q14,8 28,0',K,6); wide=ci(-22,4,14,WH)+ci(24,4,14,WH)+ci(-20,5,8,K)+ci(26,5,8,K)+f'<ellipse cx="2" cy="38" rx="10" ry="12" fill="{K}"></ellipse>'
    base=hd('',''); face=f'<g transform="translate(228,540) rotate(-14)">'
    hk=[(0,X(),'i'),(24,X(0,3),'i'),(WAKE-2,X(),'O'),(WAKE+3,X(6,-44,8),'B'),(WAKE+8,X(4,-34,6),'l'),(100,X(4,-36,6))]
    s+=s.tf(base+face+s.g(shut,s.an([(0,'opacity:1'),(WAKE,'opacity:1'),(WAKE+.1,'opacity:0'),(100,'opacity:0')],'opacity: 0'))+s.g(wide,s.an([(0,'opacity:0'),(WAKE,'opacity:0'),(WAKE+.1,'opacity:1'),(100,'opacity:1')]))+'</g>',hk,(228,600))
    duv='M150,646C168,590 250,584 320,574C420,548 560,566 640,612C676,634 684,700 678,768H120C124,720 134,680 150,646Z'
    s+=s.tf(s.fx('sh',pa(duv,F('c')))+pa('M150,646C168,590 250,584 320,574C420,548 560,566 640,612C560,594 440,588 340,610C270,624 200,630 150,646Z',F('w'))+li('M330,640C360,690 370,730 368,768M470,616C500,670 512,720 510,768M590,622C612,670 622,720 620,768','#354063',6,' opacity=".6"'),[(0,'scaleY(1)','i'),(26,'scaleY(1.03)','i'),(WAKE,'scaleY(1)','O'),(WAKE+4,'scaleY(.95)','B'),(WAKE+10,'scaleY(1)','i'),(80,'scaleY(1.02)','i'),(100,'scaleY(1)')],(400,768))
    s+=s.g(li('M330,576C424,550 560,568 640,614C672,636 680,690 678,740','#CDF0FE',7,f' filter="url(#{s.u}_b4)"'),s.an([(0,'opacity:0'),(ON[0],'opacity:0'),(ON[0]+1,'opacity:1'),(100,'opacity:.9')]))
    # night table and phone
    s+=pa('M740,668H1034V768H740Z',F('kd'))+rr(716,640,342,34,12,F('k'))+rr(720,641,334,5,2.5,'#A3E5FF',' opacity=".8"')+rr(850,706,70,12,6,'#596B89')
    ph=s.fx('sh',rr(770,222,232,420,40,F('kh')))+rr(774,226,224,412,37,'#0B0D28')
    scr=s.fx('ga',rr(784,236,204,392,30,WH))+_gr(s.u+'_scr',[(0,'#FFFFFF'),(1,'#DFE9F2')])+rr(784,236,204,392,30,f'url(#{s.u}_scr)')
    msg=lambda y: rr(800,y,172,82,18,AC)+rr(818,y+22,108,12,6,WH)+rr(818,y+46,70,11,5.5,'#C5EFFF')
    lit=scr+tx(886,346,'3 h 12',62,K,TITLE,800,'middle')+s.tf(msg(392),[(0,X(0,-30,0,.8),None,0),(ON[0]+.9,X(0,-30,0,.8),None,0),(ON[0]+1,X(0,-30,0,.8),'B',1),(ON[0]+5,X(),None,1)],(886,430))+s.tf(msg(488),[(0,X(0,-30,0,.8),None,0),(ON[1]-.1,X(0,-30,0,.8),None,0),(ON[1],X(0,-30,0,.8),'B',1),(ON[1]+4,X(),None,1)],(886,530))
    off=tx(886,346,'3 h 11',62,'#475779',TITLE,800,'middle')
    bz=[(0,'transform:none')]
    for a in ON: bz+=[(a,'transform:none')]+[(a+.7*(j+1),f'transform:translateX({x}px) rotate({r}deg)') for j,(x,r) in enumerate(((-7,-1.6),(7,1.6),(-6,-1.3),(6,1.3),(-4,-.8),(3,.6)))]+[(a+5.6,'transform:none')]
    bz+=[(100,'transform:none')]
    s+=s.g(ph+s.g(off,s.an([(0,'opacity:1'),(ON[0],'opacity:1'),(ON[0]+.2,'opacity:0'),(100,'opacity:0')],'opacity: 0'))+s.g(lit,s.an([(0,'opacity:0'),(ON[0],'opacity:0'),(ON[0]+.4,'opacity:1'),(100,'opacity:1')]))+rr(856,250,60,14,7,'#0B0D28'),s.an(bz),(886,640))
    for (x,y,w,t,a) in ((392,86,338,'On est en bas.',ON[0]+3),(424,190,306,"C’est fermé.",ON[1]+3)):
        s+=s.tf(s.fx('sh',f'<g transform="translate({2*x+w},0) scale(-1,1)">{bubble(x,y,w,84,F("w"))}</g>')+tx(x+w/2,y+55,t,42,K,UI,700,'middle'),[(0,X(30,20,0,.3),None,0),(a-.1,X(30,20,0,.3),None,0),(a,X(30,20,0,.3),'B',1),(a+6,X(),None,1)],(x+w,y+84))
    s+=s.ltag(0,366,98,'Debout !',66,54,way='pop',right=738)
    return s.done('A dark bedroom: the phone lights up at 3:12, two messages arrive, and the sleeper opens his eyes.')

def p_the_tenth():
    s=Z('Ltower'); s.day(0,40,20,460,680); F=s.f; W_=236; HH=476; tx0,ty0=310,96; ax_,ay_=.9,.3
    LX=tx0-W_*ax_; RX=tx0+W_*ax_; FR=ty0+W_*ay_
    ON=(7,13.5,19.5,25,29.5,33.5,37,40,43,51)
    def fc(side,g): return f'<g transform="matrix({ax_} {ay_ if side=="l" else -ay_} 0 1 {LX if side=="l" else tx0:.1f} {ty0 if side=="l" else FR:.1f})">{g}</g>'
    def dia(cx,cy,w,f,e=''): return pa(f'M{cx},{cy-w*ay_}L{cx+w*ax_},{cy}L{cx},{cy+w*ay_}L{cx-w*ax_},{cy}Z',f,e=e)
    s+=f'<g filter="url(#{s.u}_b10)" opacity=".34">'+pa(f'M{tx0},{FR+HH+34}L{RX+10},{ty0+HH+16}L1010,650L820,740Z',SH)+'</g>'
    b_=ty0+HH+18; s+=pa(f'M{tx0-282*ax_},{b_}L{tx0},{b_+282*ay_}L{tx0+282*ax_},{b_}V{b_+24}L{tx0},{b_+282*ay_+24}L{tx0-282*ax_},{b_+24}Z',F('wd'))+dia(tx0,b_,282,F('w'))
    def sil(k):
        c='#2C3557'
        return {'lamp':li('M0,50V26',c,5)+pa('M-20,28L-11,4H11L20,28Z',c),'man':ci(0,18,12,c)+pa('M-24,50C-24,32 -12,30 0,30S24,32 24,50Z',c),'plant':pa('M-12,50L-9,34H9L12,50Z',c)+pa('M0,36C-22,30 -22,10 -14,4C-6,14 0,22 0,36C0,22 6,14 14,4C22,10 22,30 0,36Z',c),'bed':rr(-34,32,68,18,4,c)+rr(-28,24,24,12,5,c)+rr(-38,16,6,34,2,c),'cat':pa('M-20,50C-22,34 -10,28 -8,20V8L-2,14H6L12,8V22C22,28 22,40 22,50Z',c)}[k]
    def wn(i,y,k,hot):
        base=rr(30,y,168,54,9,F('kd'))+li(f'M34,{y+50}L84,{y+4}M54,{y+50}L104,{y+4}','#4E5F7F',5,' opacity=".45"')
        on=s.fx('gy' if not hot else 'ga',rr(30,y,168,54,9,LIT if not hot else WH))+rr(30,y,168,54,9,F('a') if hot else F('y'))+f'<g transform="translate({114+(-24,20,0)[i%3]},{y+3})">{sil(k) if not hot else pa(star8(0,24,20),WH)}</g>'+pa(f'M39,{y}H62C60,{y+24} 52,{y+44} 36,{y+54}H39A9,9 0 0 1 30,{y+45}V{y+9}A9,9 0 0 1 39,{y}Z',WH if not hot else '#B2E9FF',e=' opacity=".75"')
        a=ON[i]; return base+s.g(on,s.an([(0,'opacity:0;transform:scale(.7)'),(a,'opacity:0;transform:scale(.7)'),(a+.1,f'opacity:1;transform:scale(.7);animation-timing-function:{BCK}'),(a+4.5,'opacity:1;transform:none'),(100,'opacity:1;transform:none')]),(114,y+27))+rr(22,y+56,184,9,4,'#687B97')
    KS=('lamp','man','plant','bed','cat','man','lamp','plant','bed','lamp'); L_=R_2=''
    for n in range(10): # bottom up, left then right
        fl=4-n//2; g=wn(n,16+fl*76,KS[n],n==9)
        if n%2==0: L_+=g
        else: R_2+=g
    door=pa(archp(84,404,60,72),WH)+pa(archp(90,410,48,66),F('a'))+ci(128,448,4,WH)+rr(60,392,108,10,5,F('a'))
    tw_=fc('l',rr(0,0,W_,HH,0,F('k'))+rr(0,0,W_,HH,0,F('dn'),' opacity=".4"')+rr(0,0,W_,7,0,'#90A7BB')+L_+door)+fc('r',rr(0,0,W_,HH,0,F('kd'))+rr(0,0,W_,5,0,'#5E708E')+R_2+rr(44,412,56,40,6,'#2F395B')+rr(132,412,56,40,6,'#2F395B'))+li(f'M{tx0},{FR}V{FR+HH}','#8199B0',4,' opacity=".8"')
    tw_+=dia(tx0,ty0,W_,'#687A96')+dia(tx0,ty0+6,W_-26,'#2F395C')+li(f'M{tx0+70},{ty0+4}V{ty0-78}',"#9BADBE",7)+s.g(pa(f'M{tx0+72},{ty0-78}C{tx0+100},{ty0-92} {tx0+120},{ty0-62} {tx0+150},{ty0-74}V{ty0-32}C{tx0+120},{ty0-20} {tx0+100},{ty0-50} {tx0+72},{ty0-36}Z',F('a')),s.an([(0,'transform:skewY(-5deg);animation-timing-function:ease-in-out'),(50,'transform:skewY(6deg) scaleX(.94);animation-timing-function:ease-in-out'),(100,'transform:skewY(-5deg)')],'',1.3),(tx0+72,ty0-56))
    hop=[(0,'transform:none'),(49.5,f'transform:none;animation-timing-function:{INN}'),(51,f'transform:scale(1.03,.965);animation-timing-function:{BCK}'),(56,'transform:none'),(100,'transform:none')]
    s+=s.g(tw_,s.an(hop),(tx0,FR+HH))
    s+=s.num([(0,'0')]+[(a,str(i+1)) for i,a in enumerate(ON)],804,344,330)
    s+=s.steps([(0,'logement'),(ON[1],'logements')],804,432,66,SO,'middle',font=UI)
    s+=s.ltag(0,566,116,'On en vit',80,54,way='right',right=1036)
    return s.done('A tower at dusk: its ten windows light up one by one while the number climbs from 0 to 10.')

def p_tea_first():
    s=Z('Ltea'); s.day(612,300,30,470,580); F=s.f
    eng='#B2BFCB'
    pot=li('M-120,-168C-236,-206 -250,-30 -112,-44',"#4A5B7C",30)+li('M-120,-168C-236,-206 -250,-30 -112,-44',F('s'),23)+li('M-196,-160C-222,-130 -222,-84 -196,-58',AC,25)+li('M-206,-140C-216,-120 -216,-100 -210,-86','#B4EAFF',6)
    pot+=pa('M104,-60C168,-66 176,-122 192,-170C200,-194 216,-210 250,-218L236,-186C222,-178 216,-160 209,-134C196,-78 166,-30 112,-28Z',F('s'))+spec('M176,-96C190,-130 194,-176 216,-196',6,.8)
    pot+=pa('M-74,-4H74L94,24H-94Z',F('s'))+rr(-94,20,188,9,4,'#5E708E')
    bd='M-62,0C-124,-18 -156,-70 -146,-122C-136,-172 -84,-198 -46,-206H46C84,-198 136,-172 146,-122C156,-70 124,-18 62,0Z'
    pot+=pa(bd,F('sb'))+f'<clipPath id="{s.u}_bd"><path d="{bd}"></path></clipPath><g clip-path="url(#{s.u}_bd)">'+pa('M-160,-60C-60,-20 60,-20 160,-60V20H-160Z','#4C5C7D',e=' opacity=".45"')+pa('M-160,-166C-60,-140 60,-140 160,-166',"none",eng,5)+pa('M-160,-150C-60,-124 60,-124 160,-150',"none",eng,3)+pa(star8(12,-86,40),'none',eng,5)+pa(star8(12,-86,20),AC)+''.join(pa(star8(12+x,-86-abs(x)*.05,17),'none',eng,4) for x in(-86,86))+'</g>'
    pot+=winref(-104,-112,.95,-10,.9)+spec('M-128,-120C-128,-92 -118,-66 -102,-46',9,.8)
    pot+=pa('M-54,-206C-50,-254 -18,-280 0,-306C18,-280 50,-254 54,-206Z',F('s'))+rr(-60,-216,120,18,9,F('s'))+rr(-52,-213,104,5,2.5,WH)+ci(0,-314,16,F('ba'))+spec('M-28,-224C-24,-248 -12,-262 -4,-274',6,.9)
    P0,P1,P2=(268,488),(362,330),(362,226) # rest, start to pour, high pour
    pk=[(0,X(P0[0],P0[1]),'m'),(4,X(P0[0],P0[1]),'m'),(15,X(P1[0],P1[1],30),'i'),(33,X(P2[0],P2[1],31),'i'),(38,X(P2[0],P2[1]+8,30),'m'),(50,X(P0[0],P0[1]-6),'I'),(52,X(P0[0],P0[1])),(100,X(P0[0],P0[1]))]
    gx=624; G0,G1=436,612; LV=468
    gls=f'M{gx-86},{G0}L{gx-62},{G1-10}Q{gx-60},{G1} {gx-50},{G1}H{gx+50}Q{gx+60},{G1} {gx+62},{G1-10}L{gx+86},{G0}Z'
    s+=pa(f'M60,{612}H1030L1000,646H90Z',F('s'))+rr(60,606,970,12,6,WH)+s.cast(268,612,120,9,.45)+s.cast(gx+8,612,80,8,.5)
    # back of the glass, stream, tea, front of the glass
    s+=pa(gls,WH,e=' opacity=".5"')+f'<ellipse cx="{gx}" cy="{G0}" rx="86" ry="15" fill="#D8E2EC" stroke="#FFFFFF" stroke-width="5"></ellipse>'
    st_=s.tf(rr(gx-7,-8,14,430,7,F('ah'))+rr(gx-4,-8,4,430,2,'#CDF0FE'),[(0,'scaleY(0)',None),(14.5,'scaleY(0)','I'),(18,'scaleY(1)'),(37,'scaleY(1)'),(37.5,'scaleY(1)','I'),(41,'translateY(420px) scaleY(.05)'),(41.1,'scaleY(0)'),(100,'scaleY(0)')],(gx,0))
    s+=clip(s.u+'_st',s.tf(st_,[(0,X(0,366)),(15,X(0,366),'i'),(33,X(0,258),'i'),(38,X(0,268)),(100,X(0,268))]),rr(gx-40,0,80,G1-14,0,'#000'))
    tea=pa(f'M{gx-110},{LV}H{gx+110}V{G1+4}H{gx-110}Z',F('a'),e=' opacity=".94"')+f'<ellipse cx="{gx}" cy="{LV}" rx="82" ry="12" fill="#9FE4FE"></ellipse>'+''.join(ci(gx+x,LV+y,r,WH,' opacity=".9"') for x,y,r in((-50,1,8),(-34,5,6),(-18,2,9),(2,5,7),(20,1,9),(38,4,6),(54,0,7)))
    s+=clip(s.u+'_gc',s.tf(tea,[(0,X(0,170)),(18,X(0,150),'o'),(40,X())]),pa(gls,'#000'))
    s+=pa(gls,'none','#FFFFFF',5,' opacity=".95"')+''.join(pa(star8(gx+x,548,17),'none','#FFFFFF',4) for x in(-40,0,40))+li(f'M{gx-71},522H{gx+71}M{gx-66},574H{gx+66}',WH,4)+spec(f'M{gx-64},{G0+26}L{gx-50},{G1-24}',9,.7)+f'<path d="M{gx-86},{G0}A86,15 0 0 0 {gx+86},{G0}" fill="none" stroke="#FFFFFF" stroke-width="6"></path>'
    leaf=lambda r,k: f'<g transform="rotate({r}) scale({k})">'+pa('M0,0C-34,-20 -34,-64 0,-92C34,-64 34,-20 0,0Z',F('k'))+li('M0,-6V-76M0,-24L-14,-38M0,-24L14,-38M0,-46L-12,-58M0,-46L12,-58','#8199B0',3.5)+'</g>'
    s+=s.tf(f'<g transform="translate({gx},{LV+4})">{leaf(-46,.95)}{leaf(44,.95)}{leaf(0,1.15)}</g>',[(0,X(0,-620,-30)),(43,X(0,-620,-30),'I'),(49,X(0,14,4),'B'),(54,X())],(gx,LV))
    for i,(x,d) in enumerate(((-34,2.1),(4,2.6),(40,1.9))): s+=s.g(s.g(li(f'M{gx+x},400C{gx+x-30},360 {gx+x+26},330 {gx+x-4},284',WH,13,f' filter="url(#{s.u}_b4)"'),s.an([(0,'opacity:0;transform:translateY(40px)'),(35,'opacity:.85;transform:translateY(0px)'),(100,'opacity:0;transform:translateY(-70px)')],'',d)),s.an([(0,'opacity:0'),(24,'opacity:0'),(34,'opacity:1'),(100,'opacity:1')]))
    s+=s.tf(s.fx('s2',f'<g transform="translate(0,96)">{pot}</g>'),pk)
    # the phone wants him
    RG=(12,26,40); bz=[(0,'transform:none')]
    for a in RG: bz+=[(a,'transform:none')]+[(a+.7*(j+1),f'transform:translateX({x}px) rotate({r}deg)') for j,(x,r) in enumerate(((-6,-1.6),(6,1.6),(-5,-1.3),(5,1.2),(-3,-.6)))]+[(a+5,'transform:none')]
    bz+=[(100,'transform:none')]
    ph=s.fx('sh',rr(790,286,196,326,34,F('kh')))+rr(794,290,188,318,31,'#0B0D28')+rr(802,298,172,302,25,F('w'))+rr(860,308,56,12,6,'#0B0D28')+tx(888,380,'7 h 00',46,K,TITLE,800,'middle')+pa('M842,418h92a24,24 0 0 1 24,24v52a24,24 0 0 1 -24,24h-46l-32,28v-28h-14a24,24 0 0 1 -24,-24v-52a24,24 0 0 1 24,-24Z',F('c'))
    s+=s.cast(890,612,100,9,.5)+s.g(ph+s.tf(s.fx('s2',ci(950,424,40,F('ba'))),[(0,'scale(0)'),(RG[0],'scale(0)','B'),(RG[0]+4,'scale(1)')],(950,424))+s.num([(0,''),(RG[0],'1'),(RG[1],'2'),(RG[2],'3')],950,441,50,ON),s.an(bz),(888,612))
    s+=s.ltag(0,112,106,'Le thé d’abord',64,54,right=1036)
    return s.done('A silver teapot pours from high up into a blue glass while the phone keeps buzzing. The tea comes first.')

def p_one_app():
    s=Z('Lhouse'); s.day(0,520,30,440,640); F=s.f; IN=(12,21,30,39)
    RM=((194,340),(382,340),(194,528),(382,528)); FLT=((690,206,-10),(912,166,9),(706,452,8),(930,424,-7))
    def ic3(k):
        if k==0: return s.fx('s2',rr(-46,-40,92,80,14,F('w')))+pa('M-46,-14V-26A14,14 0 0 1 -32,-40H32A14,14 0 0 1 46,-26V-14Z',F('a'))+li('M-22,-50v18M22,-50v18',F('c'),9)+''.join(rr(-34+(i%4)*18,-4+(i//4)*18,13,13,3,AC if i in(1,2,5) else '#C6D3DF') for i in range(8))
        if k==1: return s.fx('s2',rr(-56,-34,13,76,5,F('kh'))+rr(-50,0,106,34,9,F('a')))+rr(-42,-18,42,26,10,F('w'))+pa('M-6,0C10,-14 40,-14 56,2V18H-6Z',F('w'))+rr(46,20,11,22,4,F('kh'))+pa(star8(34,-38,17),AC)+pa(star8(4,-52,9),'#A0E4FF')
        if k==2: return s.fx('s2',bubble(-54,-46,78,46,F('w'),'l',15))+rr(-42,-28,50,9,4.5,'#BBC8D4')+s.fx('s2',bubble(-22,-2,78,46,F('a'),'r',15))+rr(-8,16,50,9,4.5,WH)
        return s.fx('s2',rr(-42,-48,84,94,11,F('w')))+rr(-28,-34,40,9,4.5,K)+''.join(rr(-28+i*16,34-h,11,h,3,AC if i==3 else '#98A8B8') for i,h in enumerate((18,28,38,54)))
    NM=('Calendrier','Ménage','Messages','Relevés')
    hs=''
    # gable and roof
    hs+=pa('M78,262L288,90L498,262Z',F('w'))+pa(star8(288,172,34),F('a'))+pa(star8(288,172,16),WH)
    hs+=s.fx('sh',rr(84,214,408,510,44,F('kh')))+rr(90,220,396,498,39,'#0B0D28')
    hs+=s.fx('sh',li('M62,226L288,58L514,226',AC,46))+li('M62,226L288,58L514,226','#27A8DD',46)+li('M62,220L288,52L514,220',AC,34)+li('M66,206L288,42L510,206','#B4EAFF',7,' opacity=".9"')
    hs+=rr(396,64,46,86,6,F('c'))+rr(388,54,62,20,7,F('k'))
    for x,y in RM: hs+=rr(x-88,y-88,176,176,26,'#1D2142')+pa(f'M{x-88},{y-62}a26,26 0 0 1 26,-26h124a26,26 0 0 1 26,26v10a26,26 0 0 0 -26,-26h-124a26,26 0 0 0 -26,26Z','#06071A')
    hs+=pa(archp(258,636,60,82),F('a'))+pa(archp(258,636,60,82),'none','#B4EAFF',5)+ci(304,684,5,WH)
    hop=[(0,'transform:none')]
    for a in IN: hop+=[(a+6.9,f'transform:none;animation-timing-function:{OUT_}'),(a+8,f'transform:scale(1.012,.982);animation-timing-function:{BCK}'),(a+12,'transform:none')]
    hop=sorted({t:(t,q) for t,q in hop}.values()); hop=[h for i,h in enumerate(hop) if not(h[1]=='transform:none' and i+1<len(hop) and hop[i+1][0]-h[0]<.05)]+[(100,'transform:none')]
    s+=s.g(hs,s.an(hop),(288,724))
    for i in range(4):
        x,y=RM[i]; fx_,fy,fr_=FLT[i]; a=IN[i]
        tl=s.fx('s2',rr(-86,-86,172,172,25,F('w')))+f'<rect x="-84" y="-84" width="168" height="168" rx="23" fill="none" stroke="#FFFFFF" stroke-width="3"></rect><g transform="translate(0,-18)">{ic3(i)}</g>'+tx(0,66,NM[i],30,K,UI,800,'middle')
        s+=s.g(f'<ellipse cx="{x}" cy="{y}" rx="150" ry="150" fill="{F("Lw")}"></ellipse>',s.an([(0,'opacity:0'),(a+6.9,'opacity:0'),(a+7,'opacity:1;animation-timing-function:ease-out'),(a+16,'opacity:0'),(100,'opacity:0')],'opacity: 0'))
        s+=s.tf(tl,[(0,X(fx_,fy,fr_,1.12),'i'),(a*.5,X(fx_+6,fy-14,fr_+4,1.12),'i'),(a,X(fx_,fy,fr_,1.12),'m'),(a+7,X(x,y,0,1),None),(a+7.1,X(x,y,0,.95),'B'),(a+11,X(x,y))])
    s+=s.ltag(0,372,156,'Une seule|appli',70,50,way='right',right=1036)
    return s.done('Four loose tools fly into one phone shaped like a house, and each room lights up.')

# ---------------------------------------------------------------- the startup, the app, the founder
def p_sketch_to_app():
    s=Z('Kske'); s.day(626,560,10,430,560); F=s.f
    ST=[('M150,124C230,114 350,120 428,126C436,260 432,500 430,648C340,656 240,652 154,648C146,480 146,270 150,124',1,7),('M190,178c40,-8 90,6 140,-2',8.4,1.4),
     ('M188,224C260,218 330,226 392,222C396,280 390,330 392,384C330,388 250,382 190,386C184,330 192,280 188,224',10.2,4),('M188,276c70,4 140,-4 204,2',14.6,1.2),('M190,332c70,-4 140,4 202,0',16.2,1.2),('M256,222c-4,60 4,110 0,164',17.8,1),('M324,222c4,60 -4,110 0,164',19.2,1),
     ('M194,428C250,422 300,428 344,426C352,450 348,474 346,490C300,494 262,490 236,492L210,516L212,490C194,486 192,450 194,428',20.8,3),('M196,560C260,552 330,556 390,560C396,580 392,602 388,614C320,620 260,614 198,614C190,598 190,576 196,560',24.4,3)]
    pp=s.fx('sh',pa('M94,52H430L500,122V690a14,14 0 0 1 -14,14H94a14,14 0 0 1 -14,-14V66a14,14 0 0 1 14,-14Z',F('w')))+pa('M430,52L500,122H444a14,14 0 0 1 -14,-14Z',F('wd'))+''.join(li(f'M104,{y}H476','#D5DFE9',2) for y in range(110,690,44))
    pk=[]
    for d,a,du in ST: pp+=s.draw(d,a,du,K,9); pk+=along(d,a,du,10 if du>2.5 else 4)
    s+=s.tf(s.cast(300,694,210,18,.5)+f'<g transform="translate(8,14) rotate(-4 290 384)">{pp}'+s.tf(T(0,0,s.fx('s2',pencil3(s)),34),[(t,X(round(a),round(b)),'l') for t,a,b in pk]+[(27.8,X(196,560),'m'),(33,X(-560,300,-40))])+'</g>',[(0,X(210,0)),(26,X(210,0),'m'),(35,X())])
    scr=s.ap(rr(686,86,120,22,11,K)+ci(900,97,16,F('ba')),41,(740,97))
    cg=s.fx('s2',rr(680,132,238,170,20,F('w')))+''.join(rr(696+c*42,146+r*50,34,40,9,'#D5E0EA') for r in range(3) for c in range(5))+rr(696,152,76,26,9,F('a'))+rr(780,202,118,26,9,F('k'))+rr(738,252,118,26,9,F('a'))
    scr+=s.ap(cg,43,(800,217))+s.ap(s.fx('s2',bubble(680,328,176,76,F('w'),'l',22))+rr(702,350,116,12,6,K)+rr(702,372,76,12,6,'#98A8B8'),45.5,(700,400))+s.ap(plate(s,684,480,230,64,'',10,'a')+rr(752,506,94,12,6,WH),48,(799,512))
    s+=s.land(s.cast(800,622,170,14,.5)+phone3(s,650,36,300,586,scr),39,560,0,10,(800,600),d=7)
    s+=s.ltag(0,690,112,'La V1',80,52,way='right',right=1000)
    return s.done('A blue pencil draws a phone on paper, then the real phone slides in and its screen fills.')

def p_wrong_keys():
    s=Z('Kcle'); s.day(664,90,40,430,560); F=s.f
    s+=tx(60,132,'J’ai tout',88,K,TITLE,800)+tx(60,222,'testé.',88,K,TITLE,800)
    lk=s.fx('s2',rr(652,322,86,176,38,F('s')))+rr(658,328,74,164,32,'#FFFFFF',' opacity=".35"')+ci(695,392,19,K)+pa('M685,396h20l9,56h-38Z',K)
    op=[(0,'scaleX(1) skewY(0deg)','l'),(43,'scaleX(1) skewY(0deg)','m'),(52,'scaleX(.24) skewY(6deg)','i'),(56,'scaleX(.3) skewY(6deg)')]
    hz=lambda m,t: T(0,0,key3(s,m,t),-90)
    def lab(t): w=round(tw(t,48)+56); return li('M0,54V96',CS,6)+plate(s,-w//2,92,w,82,t,48,r=18)
    BK=''
    for i,(t,te) in enumerate((('Excel',(146,186)),('WhatsApp',(130,)),('Logiciels',(118,152,186)))):
        a=.6+i*10.4; g=lab(t)+s.fx('s2',hz('s',te)); o=X(-420,400); q=X(486,400)
        BK+=s.tf(g,[(0,o),(a,o,'I'),(a+3.4,X(494,400),'l')]+[(a+5.4,X(488,400,2.5),'i')]+[(a+7.2,q,'I'),(a+10.6,X(300,1180,-70))])
    insd=T(835,190,s.bob(li('M0,-160V0','#98A8B8',6)+pa(star8(0,46,56),F('ba'))+pa(star8(0,46,26),WH),4,2.2,(0,-160)))
    dr=door3(s,630,60,400,604,'k',None,extra=lk,hinge='r',inside=insd)
    dr=dr.replace(pa(archp(630,60,400,604),F('k')),'<!--L-->'+pa(archp(630,60,400,604),F('k')),1)
    i0=dr.index('<!--L-->'); i1=dr.rindex('</g>'); lf=dr[i0+8:i1]; dr=dr[:i0]+s.tf(lf,op,(1030,664))+dr[i1:]
    s+=s.g(f'<ellipse cx="830" cy="430" rx="460" ry="470" fill="{F("Lw")}"></ellipse>',s.an([(0,'opacity:0'),(43,'opacity:0'),(54,'opacity:1'),(100,'opacity:.9')]))+dr+BK
    bl=s.tf(s.fx('ga',hz('ah',(118,186))),[(0,'scaleY(1)'),(37.5,'scaleY(1)','i'),(39.5,'scaleY(.2)'),(39.6,'scaleY(-.2)','O'),(42,'scaleY(-1)')],(0,0))
    s+=s.tf(s.tf(bl,[(0,X(-420,400)),(31,X(-420,400),'O'),(36,X(500,400),'B'),(37.5,X(496,400))]),op,(1030,664))
    s+=s.ltag(60,610,132,'La nôtre',84,53)
    return s.done('Three metal keys, Excel, WhatsApp and software, jam in the lock and fall; a blue one turns and the door opens onto the light: ours.')

def p_iceberg():
    s=Z('Kice'); s.open=True; s.words='w'; s.sky(); F=s.f
    wv=lambda y,f,e='': pa(f'M-600,{y}'+'q30,-16 60,0t60,0'*20+'V1800H-600Z',f,e=e)
    G_=_gr('Kice_sea',[(0,'#77DAFE'),(.18,'#2DB9EB'),(.585,'#161839'),(1,'#161839')])
    tip=pa('M430,360L486,214L540,150L604,196L640,270L690,360Z',F('w'))+pa('M540,150L604,196L640,270L690,360H590L560,262Z','#C8D5E2')+pa('M540,150L560,262L590,360H520L510,260Z','#EBF1F6')
    und=pa('M430,360H690L840,430L900,560L840,740L700,880L560,960L400,890L250,760L190,590L250,430Z',F('sk'))+pa('M690,360L840,430L900,560L840,740L700,880L560,960L640,800L600,640L650,480L590,360Z','#B0C2D2')+pa('M430,360L250,430L190,590L330,520L520,360Z','#FFFFFF',e=' opacity=".8"')+pa('M190,590L250,760L400,890L560,960L430,760Z','#C8D5E2')
    sc=G_+wavy(s,wv(352,'#A0E4FF',' opacity=".8"'),3.1)+s.bob(tip+und,1,3.4,(545,400))+wavy(s,wv(364,'url(#Kice_sea)',' opacity=".34"'),2.3)
    sc=G_+wavy(s,wv(352,'url(#Kice_sea)')+rr(-600,1200,2400,1000,0,'#161839'),3.1)+''.join(pa(f'M{x},352L{x+w},352L{x+w-190},1500H{x-330}Z',WH,e=' opacity=".07"') for x,w in((60,120),(420,60),(760,150),(1080,70)))+s.bob(und+tip,.8,3.4,(545,400))+wavy(s,pa('M-600,362'+'q30,-16 60,0t60,0'*20,'none',WH,11),2.3)
    for i,(t,y) in enumerate((('Les appels',492),('Les tests',602),('Les refus',712),('Le terrain',822))): sc+=s.ap(tx(545,y+24,t,78,K,TITLE,800,'middle'),15+i*7,(545,y),X(0,60,0,.6))
    rn=random.Random(3)
    for i in range(9): x=rn.choice((rn.randint(-60,180),rn.randint(900,1180))); r=rn.randint(7,17); sc+=s.g(ci(x,1000,r,'none',f' stroke="#E6EEF5" stroke-width="4"')+ci(x-r*.3,1000-r*.3,r*.25,WH),s.an([(0,'opacity:0;transform:translateY(0px)'),(15,'opacity:.8;transform:translateY(-90px)'),(85,'opacity:.8;transform:translateY(-520px)'),(100,'opacity:0;transform:translateY(-610px)')],f'animation-delay: -{i*.37:.2f}s',2.4+i%3*.5))
    sc+=T(540,118,s.fx('s2',rr(-46,-46,92,92,24,F('a')))+pa('M-26,2L0,-24L26,2V26H-26Z',ON)+pa(archp(-8,4,16,22),AC)+gloss(s,-46,-46,92,92,18,.4))+plate(s,610,84,250,88,'L’appli',56,font=TITLE)
    s+=s.tf(sc,[(0,'translate(0px,170px) scale(1.12)','i'),(8,'translate(0px,160px) scale(1.12)','m'),(38,'translate(0px,-104px) scale(.62)')],(540,360))
    s+=s.ltag(0,692,108,'Le vrai travail',72,50,way='pop',right=850)
    return s.done('The tip of an iceberg carries the app; the view pulls back to calls, tests, refusals and field work under water: the real work.')

def p_while_you_sleep():
    s=Z('Kslp'); s.night(0); F=s.f; rn=random.Random(8)
    for i in range(22): s+=s.g(pa(star8(rn.randint(30,1050),rn.randint(30,740),rn.uniform(4,9)),'#E6EDF5'),s.an([(0,'opacity:.2;animation-timing-function:ease-in-out'),(50,'opacity:.95;animation-timing-function:ease-in-out'),(100,'opacity:.2')],'',1.3+i%5*.4))
    s+=f'<ellipse cx="320" cy="430" rx="460" ry="440" fill="{F("Lg")}" opacity=".8"></ellipse>'
    cr=crescent(320,390,300,420,262,250); G_=_gr('Kslp_mo',[(0,SUN),(.5,LIT),(1,LIT2)])
    mo=G_+s.fx('gy',pa(cr,'url(#Kslp_mo)'),' opacity=".5"')+pa(cr,'url(#Kslp_mo)')+clip('Kslp_mc',''.join(ci(x,y,r,LIT2,' opacity=".55"') for x,y,r in((110,420,34),(190,590,46),(330,650,24),(80,320,18),(420,628,18),(140,500,14))),pa(cr,'#000'))
    bod=pa('M208,452C250,372 330,436 420,452C520,470 590,430 628,380C660,420 640,500 560,532C470,566 330,560 240,520Z',F('c'))+pa('M208,452C250,372 330,436 420,452C520,470 590,430 628,380C632,392 634,402 632,414C590,470 510,498 420,482C330,468 262,440 208,488Z',F('w'))+li('M330,470C350,500 352,530 344,552M440,488C456,510 456,532 450,556','#354063',6,' opacity=".5"')
    slp=T(190,398,s.fx('s2',rr(-84,-6,200,84,42,F('wd'))),24)+T(232,376,head3(s,'shut','smile'),12,.74)+s.tf(bod,[(0,'scaleY(1)','i'),(50,'scaleY(1.05)','i'),(100,'scaleY(1)')],(420,560),2.5)
    s+=s.bob(mo+slp,1.6,5,(320,120))
    for i in range(3): s+=s.g(tx(330,270,'Z',62-i*4,'#E6EDF5',TITLE,800),s.an([(0,'opacity:0;transform:translate(0px,30px) scale(.4)'),(25,'opacity:1;transform:translate(16px,-20px) scale(.6)'),(75,'opacity:.9;transform:translate(60px,-110px) scale(.95)'),(100,'opacity:0;transform:translate(80px,-170px) scale(1.1)')],f'animation-delay: -{i*.83:.2f}s',2.5),(330,270))
    for i,(t,y) in reversed(list(enumerate((('Contrat signé',86),('Code envoyé',216),('Ménage planifié',346))))):
        a=9+i*12; x=(588,600,556)[i]; w=(440,446,500)[i]; g=li(f'M{x+50},-300V{y+10}M{x+w-50},-300V{y+10}','#98A8B8',4)+plate(s,x,y,w,96,'',10,r=26,sh='sh')+tx(x+98,y+63,t,46,K,UI,800)
        g+=s.ap(chk(s,x+54,y+48,.95),a+3.5,(x+54,y+48))
        s+=s.bob(s.land(g,a,0,-460,0,d=6),.7,2.6+i*.3,(x+w/2,-300))
    s+=s.ltag(0,600,130,'Sans vous',84,50,way='right',right=1040)
    return s.done('He sleeps on the moon while three signs come down: contract signed, code sent, cleaning planned. Without you.')

def p_all_over_morocco():
    s=Z('Kmar'); s.sky(); F=s.f
    def gate(x,y,k): return T(x,y,pa('M-90,0V-150H-64V-172H-40V-150H-14V-172H14V-150H40V-172H64V-150H90V0Z',F('c'))+pa(archp(-34,-96,68,96),F('kd'))+pa('M90,-150l20,-12V-8L90,0Z',F('kd')),0,k)
    def tower(x,y,w,h,m,c,r): 
        g,o=bld(s,x,y,w,h,c,r,m); return g+''.join(rr(round(a,1),round(b,1),round(q,1),round(v,1),3,'#E6EDF5' if m!='w' else '#9EAFBF') for a,b,q,v in o)
    s+=pa('M-60,640C120,540 330,600 540,622C760,560 960,540 1140,610V800H-60Z',F('fl'))
    s+=s.ap(tower(60,640,110,230,'c',3,5),7,(115,640),'scaleY(0)')+s.ap(tower(178,646,120,150,'w',3,3),7.8,(238,646),'scaleY(0)')
    s+=s.ap(gate(890,622,1.05),17,(890,622),'scaleY(0)')+s.ap(tower(330,650,90,190,'k',2,4),27,(375,650),'scaleY(0)')+s.ap(tower(690,640,96,260,'k',2,6),28,(738,640),'scaleY(0)')+s.ap(palm3(s,1020,650,1.15),36,(1030,650),'scale(0)')+s.ap(palm3(s,650,660,.7,'c'),37,(655,660),'scale(0)')+s.ap(palm3(s,30,668,.85),38,(35,668),'scale(0)')
    s+=s.cast(560,690,120,16,.45)+rr(516,70,46,622,12,F('kh'))+s.fx('s2',ci(539,62,34,F('ba')))
    for i,(t,y,dr,m) in enumerate((('Tanger',116,1,'w'),('Casablanca',230,-1,'a'),('Marrakech',344,1,'w'),('Agadir',458,-1,'w'))):
        w=round(tw(t,60)*.98+160); x0=488; d=f'M{x0},{y}H{x0+w-46}L{x0+w},{y+48}L{x0+w-46},{y+96}H{x0}a12,12 0 0 1 -12,-12V{y+12}a12,12 0 0 1 12,-12Z'
        if dr<0: d=f'M590,{y}H{590-w+46}L{590-w},{y+48}L{590-w+46},{y+96}H590a12,12 0 0 0 12,-12V{y+12}a12,12 0 0 0 -12,-12Z'
        g=s.fx('sh',pa(d,F(m)))+(gloss(s,x0,y,w-50,96,12,.5) if dr>0 else gloss(s,636-w,y,w-50,96,12,.5))+tx(x0+84 if dr>0 else 590-84,y+69,t,60,ON if m=='a' else K,TITLE,800,'start' if dr>0 else 'end')+ci(539,y+16,5,'#98A8B8')+ci(539,y+80,5,'#98A8B8')
        a=5+i*10; s+=s.bob(s.tf(g,[(0,'scaleX(0) rotate(0deg)',None,0),(a-.1,'scaleX(0) rotate(0deg)',None,0),(a,'scaleX(0) rotate(0deg)','O',1),(a+3,f'scaleX(1.06) rotate({4*dr}deg)','i',1),(a+6,f'scaleX(.99) rotate({-2.4*dr}deg)','i',1),(a+9,'scaleX(1) rotate(0deg)',None,1)],(539,y+48)),.5,2.4+i*.3,(539,y+48))
    s+=s.ltag(0,682,118,'Partout au Maroc',74,50,way='pop',right=915)
    return s.done('City signs swing out from a post one by one, Tanger, Casablanca, Marrakech, Agadir, while buildings and palms grow behind.')

def p_ring_the_doorbell():
    s=Z('Kdoo'); s.day(668,60,30,430,560); F=s.f; PR=(9,20)
    s+=tx(56,136,'Réservez',92,K,TITLE,800)+tx(56,232,'votre démo.',92,K,TITLE,800)
    wave=s.g(T(-6,0,li('M150,150L196,40',F('k'),62)+T(202,18,f'<ellipse cx="0" cy="-14" rx="42" ry="46" fill="{F("sk")}"></ellipse>'+''.join(rr(-40+i*21,-96+abs(i-1.4)*7,19,64,9.5,F('sk')) for i in range(4))+T(40,-6,rr(-8,-46,18,56,9,F('sk')),42),12)),s.an([(0,'transform:rotate(-9deg);animation-timing-function:ease-in-out'),(50,'transform:rotate(9deg);animation-timing-function:ease-in-out'),(100,'transform:rotate(-9deg)')],'',.7),(150,190))
    man_=s.tf(T(806,398,bust3(s)+head3(s,'open','grin')+wave,0,.92),[(0,X(260,40)),(31,X(260,40),'O'),(40,X(-14,0),'i'),(44,X())])
    s+=door3(s,664,72,350,596,'a',26,9,.2,man_)
    pl=s.fx('sh',rr(446,330,150,250,34,F('kh')))+rr(454,338,134,234,28,F('kd'))+li('M486,540h70M486,556h70','#596B89',5)+ci(521,436,56,F('s'))
    bt=[(0,'scale(1)')]
    for a in PR: bt+=[(a-1,'scale(1)','I'),(a,'scale(.86)'),(a+3,'scale(.86)','B'),(a+6,'scale(1)')]
    pl+=s.tf(s.fx('ga',ci(521,436,44,F('ba')))+spec('M494,420A32,32 0 0 1 514,406',6,.8),bt+[(100,'scale(1)')],(521,436))
    for a in PR:
        for j in range(2): pl+=s.g(f'<circle cx="521" cy="436" r="70" fill="none" stroke="{AC}" stroke-width="9"></circle>',s.an([(0,'opacity:0;transform:scale(.8)'),(a+j*1.6,'opacity:0;transform:scale(.8)'),(a+j*1.6+.2,f'opacity:.9;transform:scale(.8);animation-timing-function:{OUT_}'),(a+j*1.6+8,'opacity:0;transform:scale(2.1)'),(100,'opacity:0;transform:scale(2.1)')],'opacity: 0'),(521,436))
    s+=pl
    s+=s.tf(T(0,0,s.fx('sh',finger3(s)),24),[(0,X(330,760)),(3,X(330,760),'O'),(PR[0]-1,X(494,486),'I'),(PR[0],X(508,456)),(PR[0]+3,X(508,456),'i'),(PR[0]+7,X(488,496),'I'),(PR[1],X(508,456)),(PR[1]+3,X(508,456),'I'),(PR[1]+11,X(260,900))])
    s+=s.ltag(44,656,112,'Lien en bio',74,50)
    return s.done('A finger rings the doorbell twice, the blue door opens and he waves: book your demo, link in bio.')

def p_the_road():
    s=Z('Kroa'); s.open=True; s.sky(); F=s.f
    s+=pa('M-260,372C-180,372 -100,350 -40,330C200,250 420,320 640,280C840,250 980,300 1120,260C1200,234 1280,234 1340,234V1900H-260Z',F('fl'))+T(150,300,cloud(s,0,0,.5,.8))
    RD='M-80,650H640C930,650 940,440 690,440H400C160,440 170,226 410,226H660'
    s+=s.fx('b10',li(RD.replace('M-80,650','M-80,690'),SH,96),' opacity=".25"')+li(RD,'#0B0D28',112,' transform="translate(0,16)"')+li(RD,K,108)+li(RD,'#2F395B',92)+pa(RD,'none',WH,7,' stroke-dasharray="34 30"')
    def pin(x,y,t,a,ic,w): 
        g=li(f'M{x},{y}V{y+74}',CS,8)+plate(s,x-60,y-46,w,92,'',10,r=46,sh='sh')+s.fx('s2',ci(x-14,y,37,F('ba')))+ico(ic,x-14,y,.62,ON,AC)+tx(x+38,y+17,t,46,K,UI,800)
        return s.land(g,a,0,-720,0,d=5)
    CARK=.44
    ks=[]; flip=1
    for t,x,y,r in follow(RD.replace('H660','H510'),1,43,34):
        d=1 if -90<=r<=90 else -1
        if d!=flip: ks.append((round(t-.6,2),f'translate({x}px,{y+18}px) scale({.1*flip},1)','l')); ks.append((round(t-.5,2),f'translate({x}px,{y+18}px) scale({.1*d},1)','l')); flip=d
        ks.append((t,f'translate({x}px,{y+18}px) scale({d},1)','l'))
    s+=pin(190,520,'Concierge',9,'key',344)+pin(400,312,'10 apparts sur WhatsApp',25,'msg',700)+pin(330,92,'On construit',38,'cal',416)
    s+=s.tf(T(0,0,s.fx('s2',car3(s)),0,CARK),ks)
    s+=s.ltag(0,198,110,'L’appli',76,49,way='right',right=1050)
    return s.done('A blue car drives up a winding road past three signs: concierge, 10 flats on WhatsApp, building; it ends at the app.')

def p_on_stage():
    s=Z('Ksta'); s.night(0); F=s.f
    s+=pa('M560,-40H720L960,700H320Z',WH,e=f' opacity=".16" filter="url(#{s.u}_b10)"')+rr(0,640,1080,140,0,F('kd'))+f'<ellipse cx="640" cy="664" rx="330" ry="40" fill="{F("Lw")}"></ellipse>'
    mth=s.g(f'<ellipse cx="0" cy="56" rx="17" ry="15" fill="{K}"></ellipse>',s.an([(0,'transform:scaleY(.3);animation-timing-function:ease-in-out'),(50,'transform:scaleY(1.1);animation-timing-function:ease-in-out'),(100,'transform:scaleY(.3)')],'',.42),(0,56))
    mic=T(74,96,rr(-13,0,26,120,12,F('kh'))+s.fx('s2',ci(0,-12,32,F('bw')))+li('M-24,-22H24M-30,-10H30M-24,4H24','#8FA0B0',3)+rr(-22,14,44,12,6,F('s')),24)
    arm=li('M-176,250L-262,150L-232,40',F('k'),64)+T(-228,34,hand3(s))
    s+=s.bob(T(694,330,s.bob(arm,5,1.3,(-176,250))+bust3(s,'c')+s.bob(head3(s,'open','')+mth,2.4,1.7,(0,90))+s.fx('s2',li('M176,300L92,214',F('c'),66))+mic+f'<ellipse cx="66" cy="196" rx="38" ry="34" fill="{F("sk")}"></ellipse>',0,1.08),.8,2.1,(694,680))
    R_=2*math.pi*108
    s+=ci(214,270,132,F('kd'))+f'<circle cx="214" cy="270" r="108" fill="none" stroke="#2F395B" stroke-width="26"></circle>'+s.fx('ga',f'<circle class="mv" cx="214" cy="270" r="108" fill="none" stroke="{AC}" stroke-width="26" stroke-linecap="round" stroke-dasharray="100 200" pathLength="100" transform="rotate(-90 214 270)" style="stroke-dashoffset: 100; {s.an([(0,"stroke-dashoffset:0;animation-timing-function:linear"),(9,"stroke-dashoffset:0;animation-timing-function:linear"),(43,"stroke-dashoffset:100"),(100,"stroke-dashoffset:100")])}"></circle>')
    s+=s.num([(0,'10'),(12,'9'),(16,'8'),(19,'7'),(23,'6'),(26,'5'),(30,'4'),(33,'3'),(37,'2'),(40,'1'),(43.5,'0')],200,308,108,WH,d=1.6)+tx(272,308,'s',54,'#BDCCD9',UI,800)
    for m in(0,1): # curtains
        c=''.join(rr(i*66-70,-40,68,860,0,F('ah'))+rr(i*66-70,-40,68,860,0,F('dn')) for i in range(9)); c=s.fx('sh',c)
        g=s.tf(c,[(0,'translateX(0px)','m'),(9,'translateX(-470px)','i'),(13,'translateX(-450px)')]); s+=g if not m else f'<g transform="translate(1080,0) scale(-1,1)">{g}</g>'
    s+=s.fx('sh',rr(-20,-30,1120,84,0,F('a'))+''.join(f'<ellipse cx="{x}" cy="54" rx="62" ry="30" fill="{F("ad")}"></ellipse>' for x in range(30,1100,118)))
    rn=random.Random(5)
    for i in range(10): # audience
        x=30+i*114+rn.randint(-12,12); up=46+i%4*1.4
        hd=ci(x,724,46,F('bk'))+pa(f'M{x-76},800C{x-70},756 {x+70},756 {x+76},800Z',F('kd'))+li(f'M{x-28},692A46,46 0 0 1 {x+20},684','#A0E4FF',5,' opacity=".8"')
        h=''.join(s.ap(rr(x+o-14,640,28,130,12,F('kh'))+T(x+o,652,hand3(s),0,.5),up,(x+o,760),X(0,190)) for o in(-52,52)) if i%2==0 else ''
        s+=s.g(h+hd,s.an([(0,'transform:none'),(47,'transform:none'),(50,'transform:translateY(-14px)'),(53,'transform:none'),(57,'transform:translateY(-12px)'),(60,'transform:none'),(100,'transform:none')]))
    s+=s.conf(560,240,46,18,6,(260,520),(60,120,340,420))
    s+=s.ltag(60,528,120,'Convaincus !',74,48)
    return s.done('Blue curtains open on a man with a microphone, a ten-second ring runs out, hands go up in the audience: they are convinced.')

def p_two_doors():
    s=Z('Kdeu'); s.day(640,320,20,440,580); F=s.f
    def manb(s): 
        F=s.f; lg=lambda x,d: s.g(rr(x,150,46,176,16,F('kd'))+rr(x-6,308,58,26,13,F('kh')),s.an([(0,'transform:none'),(37,'transform:none')]+[(37+j*3.6,f'transform:translateY({-12 if (j+d)%2 else 0}px)') for j in range(1,6)]+[(56,'transform:none'),(100,'transform:none')]))
        return lg(-52,0)+lg(6,1)+pa('M-96,190C-104,90 -92,34 -40,22H40C92,34 104,90 96,190Z',F('a'))+li('M0,40V186','#1C77A7',4,' opacity=".5"')+li('M-88,60C-106,110 -106,150 -100,186M88,60C106,110 106,150 100,186',F('ad'),34)+rr(-22,-6,44,40,14,F('wd'))+f'<ellipse cx="0" cy="-54" rx="58" ry="64" fill="{F("k")}"></ellipse>'+ci(-58,-46,12,'#D3DDE6')+ci(58,-46,12,'#C3D0DC')+spec('M-36,-88C-22,-108 4,-112 24,-106',7,.35)
    def sign(x,w,t,m,a=None): 
        g=li(f'M{x+50},-60V44M{x+w-50},-60V44',CS,5)+plate(s,x,36,w,82,t,50,m,r=20,font=TITLE,sh='sh'); return s.bob(g,1.1,2.8,(x+w/2,-60))
    s+=s.g(f'<ellipse cx="850" cy="420" rx="430" ry="470" fill="{F("Lw")}"></ellipse>',s.an([(0,'opacity:0'),(30,'opacity:0'),(40,'opacity:1'),(100,'opacity:.95')]))
    s+=door3(s,86,168,280,472,'c')+door3(s,708,168,290,472,'k',30,9,.2,hinge='r',inside=T(853,300,s.bob(li('M0,-140V0','#98A8B8',5)+pa(star8(0,40,46),F('ba'))+pa(star8(0,40,20),WH),5,2.1,(0,-140))))
    s+=sign(76,300,'Concierge','w')+sign(702,302,'Fondateur','w')
    s+=s.g(s.cast(540,646,96,13,.5),s.an([(0,'transform:none'),(38,'transform:none;animation-timing-function:ease-in-out'),(56,'transform:translateX(312px)'),(100,'transform:translateX(312px)')]))
    s+=s.tf(T(540,352,s.fx('s2',manb(s)),0,.86),[(0,X(),'i'),(8,X(-70,0,-3),'i'),(16,X(-70,0,-3),'i'),(24,X(40,0,3),'i'),(36,X(40,0,2),'l')]+[(36+j*3.6,X(40+j*49,-7 if j%2 else 0,1.2 if j%2 else -1.2),'l') for j in range(1,6)]+[(56,X(312,0),None)],(540,640))
    s+=s.ltag(0,700,112,'On y va',80,54,way='pop',right=690)
    return s.done('A man looks at two doors, concierge or founder, then the second one opens onto the light and he walks in.')

# ---------------------------------------------------------------- wins and losses, stories, conciergerie, life
def p_one_thank_you():
    s=Z('Kmer'); s.day(664,330,20,440,600); F=s.f; TH=[(0,0),(8,0),(11,-6),(13,-5),(17,-5),(20,-9.5),(22,-8.5),(26,-8.5),(29,-13),(31,-12),(47,-12),(51,13),(55,8.5),(59,11),(63,10)]; AR=330; PX,PY=540,176
    def pan(sd,inner): 
        ks=[(t,X(round(sd*AR*math.cos(math.radians(a))),round(sd*AR*math.sin(math.radians(a)))),'i') for t,a in TH]
        ds=li('M0,0L-140,240M0,0L140,240','#98A8B8',5)
        return s.tf(T(PX,PY,ds+inner+s.fx('s2',pa('M-172,236H172C158,286 90,300 0,300C-90,300 -158,286 -172,236Z',F('s')))+rr(-180,228,360,16,8,F('wh'))+ci(0,0,15,F('ba'))),ks)
    s+=s.cast(540,676,230,16,.5)+pa('M500,640C520,480 524,330 528,190H552C556,330 560,480 580,640Z',F('s'))+s.fx('s2',pa('M400,672C410,630 470,626 540,626C610,626 670,630 680,672Z',F('kh')))
    bk=''
    for i,(t,a) in enumerate((('une nuit blanche',8),('un refus',17),('un bug',26))):
        w=(340,250,190)[i]; bk+=s.land(plate(s,-w//2,228-68*(i+1),w,66,t,38,'k',r=12),a,0,-720,(-9,7,-6)[i],(0,228-68*i),d=5)
    s+=pan(-1,s.tf(bk,[(0,X()),(47.5,X(),'O'),(51,X(0,-46,3),'I'),(55,X(),'O'),(57,X(0,-10),'I'),(59,X())],(0,228)))
    s.lift=420; s+=pan(1,s.ltag(-168,170,112,'Merci !',72,42.6)); s.lift=0
    s+=s.tf(T(PX,PY,s.fx('sh',rr(-AR-14,-15,2*AR+28,30,15,F('wh')))+''.join(ci(q,0,21,F('s')) for q in(-AR,AR))),[(t,f'rotate({a}deg)','i') for t,a in TH],(PX,PY))+s.fx('s2',ci(PX,PY,36,F('ba')))+pa(star8(PX,PY,17),WH)
    s+=s.conf(850,330,48,14,9,(150,300),None,.9)
    return s.done('A sleepless night, a refusal and a bug weigh the scale down; one thank-you tips it the other way.')

def p_rollercoaster():
    s=Z('Kcoa'); s.sky(); F=s.f; s+=pa('M-40,690C200,640 400,700 640,668C840,650 980,690 1120,660V800H-40Z',F('fl'))+T(210,120,cloud(s,0,0,.7,.9))
    RD='M-80,600C70,600 120,330 250,330C390,330 390,640 540,640C700,640 700,350 870,350H1180'
    P_,L_1=ppts(RD,40); xs=[x for x in range(-20,1100,62)]
    def yat(x): return min(P_,key=lambda q:abs(q[0]-x))[1]
    for x in xs: y=yat(x); s+=rr(x-5,round(y),10,round(780-y),0,F('wh'))
    s+=s.fx('sh',li(RD,F('kh'),30))+li(RD,'#9BADBE',5,' transform="translate(0,-9)"')
    def lbl(x,y,t,a,m='w'): return s.ap(plate(s,x-round(tw(t,46)/2+38),y,round(tw(t,46)+76),78,t,46,m,sh='sh'),a,(x,y+100),d=4)
    s+=lbl(250,112,'1er client',14)+lbl(540,436,'Un bug',27,'k')+lbl(586,176,'2e client',43)
    arms=s.g(li('M-50,-104L-104,-176M50,-104L104,-176',F('k'),34)+T(-110,-178,hand3(s),-24,.62)+T(110,-178,hand3(s),24,.62),s.an([(0,'transform:rotate(-5deg);animation-timing-function:ease-in-out'),(50,'transform:rotate(5deg);animation-timing-function:ease-in-out'),(100,'transform:rotate(-5deg)')],'',.5),(0,-90))
    def hd5(e,m,a,b=None): return s.seen(T(0,-172,head3(s,e,m),0,.62),a,b,.2) if a or b else ''
    man5=arms+pa('M-72,-40V-82C-70,-112 -40,-120 0,-120C40,-120 70,-112 72,-82V-40Z',F('k'))+hd5('happy','grin',0,19)+hd5('wide','o',19,34)+hd5('happy','grin',34)
    cart=man5+s.fx('s2',pa('M-128,-74C-90,-62 90,-62 134,-92C150,-60 146,-18 120,-12H-112C-134,-16 -138,-50 -128,-74Z',F('a')))+pa('M-120,-66C-84,-54 90,-54 130,-80C134,-70 136,-62 136,-54C90,-38 -80,-38 -124,-48Z',WH,e=' opacity=".4"')+pa(star8(0,-34,16),WH)+''.join(ci(x,-6,20,F('bk'))+ci(x,-6,8,SL) for x in(-78,82))
    ks=[]
    def fl5(x0,x1,t0,t1,ea,n=12):
        for i in range(n+1):
            f=i/n; f=ea(f); x=x0+(x1-x0)*f; j=min(range(1,len(P_)-1),key=lambda q:abs(P_[q][0]-x)); A,B=P_[j-1],P_[j+1]; ks.append((round(t0+(t1-t0)*i/n,2),X(round(x),round(P_[j][1]-12),round(math.degrees(math.atan2(B[1]-A[1],B[0]-A[0])),1)),'l'))
    fl5(-60,250,0,14,lambda f:1-(1-f)**1.6); fl5(256,540,17,26,lambda f:f**1.7); fl5(552,850,26.6,42,lambda f:1-(1-f)**1.9,14)
    s+=s.tf(cart,ks+[(46,ks[-1][1])])
    s+=s.ltag(0,664,120,'On continue',78,48,way='right',right=1040)
    return s.done('A man rides a rollercoaster in a blue cart, arms up: up for the first client, down for a bug, up for the second.')

def p_a_client_leaves():
    s=Z('Kqui'); s.day(0,60,30,430,560); F=s.f
    s+=s.fx('sh',rr(50,44,980,136,30,F('w')))+gloss(s,50,44,980,136,24,.5)+rr(50,168,980,12,6,'#BDCCD9')
    for i in range(5):
        x=150+i*195; bad=i==2
        s+=s.fx('s2',ci(x,100,40,F('ba')))+T(x,100,ci(0,-10,13,ON)+pa('M-23,24a23,22 0 0 1 46,0Z',ON))
        if bad: s+=s.seen(ci(x,100,41,F('r'))+T(x,100,ci(0,-10,13,WH)+pa('M-23,24a23,22 0 0 1 46,0Z',WH)),13)
        k=s.fx('s2',T(x,268,key3(s,'kh',((146,186),(130,),(120,160,190),(150,184),(128,176))[i]),0,.92))
        if bad: k=s.tf(k,[(0,X(),'i'),(4,X(0,0,7),'i'),(8,X(0,0,-9),'i'),(12,X(4,0,13),'I'),(20,X(30,620,64)),(100,X(30,620,64))],(x,226))
        else: k=s.shake(s.bob(k,1.8,2.1+i*.23,(x,226)),(20,),(x,226),3,2)
        s+=k+s.fx('s2',li(f'M{x},176V214a17,17 0 0 0 34,0','#98A8B8',12))
    pq=pa('M-60,-126h120v252h-120Z','none')+T(0,-24,ci(0,-24,30,F('ba'))+pa('M-46,54a46,44 0 0 1 92,0Z',F('a')))+T(0,82,ci(0,0,30,F('ba'))+phoneicon(0,0,.74,ON))
    s+=s.ap(s.shake(T(540,356,phone3(s,-86,-146,172,292,pq,30)),(36,44,53,64,76,88),(540,356),7,2.4),29,(540,356),X(0,0,-14,.2),6)
    for a in (37,46,55): 
        for m in (-1,1): s+=s.g(li(f'M{540+m*112},{300}q{m*22},56 0,112',AC,10),s.an([(0,'opacity:0;transform:translateX(0px)'),(a,f'opacity:0;transform:translateX({-m*14}px)'),(a+.3,f'opacity:.95;transform:translateX({-m*14}px);animation-timing-function:ease-out'),(a+7,f'opacity:0;transform:translateX({m*26}px)'),(100,'opacity:0;transform:none')],'opacity: 0'))
    s+=s.ap(tx(540,598,'Un client nous quitte.',82,K,TITLE,800,'middle'),18,(540,590),X(0,60,0,.7))
    s+=s.ltag(0,694,112,'On l’appelle',76,46,way='pop',right=790)
    return s.done('Five client keys on a rack; one falls and that client turns red; a phone rings in its place: we call them.')

def p_the_corridor():
    s=Z('Kcor'); s.night(0); F=s.f; ST_=480; W0=''
    G_=_gr('Kcor_wl',[(0,'#D6E3EE'),(.7,'#C9D9E7'),(1,'#BFD1E1')]); wl=G_+rr(-300,-60,3200,660,0,'url(#Kcor_wl)')+rr(-300,34,3200,8,4,'#98A8B8',' opacity=".6"')
    for i in range(-1,6):
        x=540+(i-.5)*ST_; wl+=f'<ellipse cx="{x}" cy="330" rx="170" ry="330" fill="{F("Ly")}" opacity=".5"></ellipse>'+pa(f'M{x-26},176H{x+26}L{x+44},262H{x-44}Z',LIT)+rr(x-20,164,40,16,8,F('s'))+f'<ellipse cx="{x}" cy="262" rx="44" ry="9" fill="{LIT2}"></ellipse>'
    play=T(540+3*ST_,384,s.bob(s.fx('ga',ci(0,0,86,F('ba')))+pa('M-24,-40L44,0L-24,40Z',ON,ON,14)+spec('M-58,-30A66,66 0 0 1 -14,-64',8,.7),5,2.2,(0,0),'y'))
    dd=''
    for i in range(5):
        x=540+i*ST_-132; m='a' if i==3 else 'k'
        nm=s.fx('s2',rr(x+88,356,88,84,16,F('w')))+tx(x+132,420,str(i+1),64,K,TITLE,800,'middle')
        d=door3(s,x,136,264,464,m,40 if i==3 else None,8,.16,play if i==3 else '',stud=False,extra=nm); dd+=d
    fl_=rr(-300,600,3200,200,0,F('kd'))+rr(-300,620,3200,120,0,F('c'))+rr(-300,628,3200,5,0,'#B4EAFF',' opacity=".8"')+rr(-300,726,3200,5,0,'#B4EAFF',' opacity=".8"')+''.join(pa(star8(x,680,30),'none','#B4EAFF',4,' opacity=".7"') for x in range(-260,2860,96))
    glow=s.g(f'<ellipse cx="{540+3*ST_}" cy="400" rx="460" ry="430" fill="{F("Lw")}"></ellipse>',s.an([(0,'opacity:0'),(40,'opacity:0'),(49,'opacity:.9'),(100,'opacity:.8')]))
    s+=s.tf(wl+fl_+glow+dd,[(0,X(60),'m'),(39,X(-ST_*3))],pan=True)
    s+=s.ltag(0,684,122,'Épisode 4',84,50,way='pop',right=800)
    return s.done('The view runs along a hotel corridor past doors 1, 2 and 3, and stops at door 4, which opens onto a play button: episode 4.')

def p_the_discount():
    s=Z('Kdis'); s.open=True; s.day(0,40,20,440,640); F=s.f; OFF=47
    lamp=li('M964,-40V86','#3F4D71',6)+pa('M964,80L1060,176H868Z',F('ah'))+rr(948,68,32,24,8,F('s'))
    lt=s.seen(pa('M872,176H1056L1260,800H620Z',LIT,e=' opacity=".34"')+f'<ellipse cx="964" cy="178" rx="88" ry="18" fill="{LIT2}"></ellipse>',0,OFF,.4)
    s+=s.bob(lt+lamp,1.2,3.3,(964,-40))
    def bb(x,y,w,h,m,sd): 
        g=bubble(x,y,w,h,s.f(m),'l',34)
        if sd=='r': g=f'<g transform="translate({2*x+w},0) scale(-1,1)">{g}</g>'
        return s.fx('sh',g)+gloss(s,x,y,w,h,30,.5)
    gh=T(92,150,s.bob(head3(s,'','smile',True,'c'),4,1.9,(0,90)),0,.56)
    s+=gh+s.ap(bb(168,60,690,124,'w','l')+tx(208,140,'Un petit geste sur le prix ?',50,K,UI,800),3,(168,184))
    me=lambda e,m: head3(s,e,m)
    s+=T(980,372,s.bob(s.seen(me('open','smile'),0,30,.2)+s.seen(me('wide','flat'),30,OFF+.4,.2)+s.seen(me('shut','smile'),OFF+.4),3,2.2,(0,90)),0,.62)
    s+=s.ap(bb(506,262,388,124,'k','r')+tx(700,342,'Combien ?',56,WH,UI,800,'middle'),13,(894,386))
    s+=s.ap(gh.replace('translate(92,150)','translate(92,510)')+bb(168,430,470,150,'w','l')+tx(403,536,'−60 % ?',98,K,TITLE,800,'middle'),25,(168,580))
    s+=s.g(rr(-260,-900,1600,3200,0,'#A3BBD2'),s.an([(0,'opacity:0'),(OFF,'opacity:0'),(OFF+.4,'opacity:.72'),(OFF+1.2,'opacity:.55'),(OFF+1.8,'opacity:.7'),(100,'opacity:.66')],'opacity: .66'))
    s+=s.ltag(0,662,136,'Bonne nuit',90,50,way='right',right=1040)
    return s.done('A guest asks for a small gesture on the price; how much? Minus 60 percent? The lamp goes out: good night.')

def p_rewind():
    s=Z('Krew'); s.day(664,560,10,450,600); F=s.f; T0,T1=3,41
    ri=pa('M-20,-34L-78,0L-20,34ZM44,-34L-14,0L44,34Z',AC); s+=s.g(T(150,140,s.bob(ri,9,.5,(0,0),'y').replace('translateY','translateX'),0,1.15),s.an([(0,'opacity:1'),(T1,'opacity:1'),(T1+2,'opacity:0'),(100,'opacity:0')],'opacity: 0'))
    V=(400,340,280,220,170,130,90,60,30,10); s+=s.num([(0,'400')]+[(round(T0+1.5+(T1-T0-1.5)*(i/9)**.92,1),str(v)) for i,v in enumerate(V[1:],1)],640,200,206,K,'end',d=1.8)+tx(664,200,'logements',66,SO,UI,800)
    def reel5(x,y,r0,r1): 
        sp=s.tf(ci(x,y,100,'#2C3558')+''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#475779" stroke-width="2"></circle>' for r in(92,82,72,62)),[(0,f'scale({r0})','i'),(T0,f'scale({r0})','i'),(T1,f'scale({r1})')],(x,y))
        hb=ci(x,y,46,F('w'))+''.join(T(x,y,rr(-7,-44,14,20,3,K),i*60) for i in range(6))+ci(x,y,17,F('kd'))
        return sp+s.tf(hb,[(0,'rotate(0deg)','I'),(T0+4,'rotate(-200deg)','l'),(T1-4,'rotate(-2400deg)','O'),(T1,'rotate(-2560deg)','i'),(T1+3,'rotate(-2545deg)')],(x,y))
    c=s.fx('sh',rr(180,256,720,424,34,F('a')))+rr(188,263,704,5,2.5,'#D1F1FE')+rr(180,256,720,424,34,F('dn'),' opacity=".5"')+''.join(ci(x,y,11,F('bw'))+li(f'M{x-6},{y}h12','#4F5F80',3) for x,y in((212,288),(868,288),(212,648),(868,648)))
    c+=rr(232,296,616,250,20,F('w'))+tx(270,360,'Mon histoire',66,K,HAND,700)+li('M262,380H820','#CAD6E1',3)+rr(790,312,38,38,8,F('a'))+tx(809,342,'A',30,ON,TITLE,800,'middle')
    c+=clip('Krew_xw',rr(312,398,456,126,63,'#121434')+reel5(400,461,.98,.5)+reel5(680,461,.5,.98),rr(312,398,456,126,63,'#000'))+rr(312,398,456,126,63,'none',' stroke="#98A8B8" stroke-width="5"')+pa('M340,408H560L500,512H330C318,480 320,430 340,408Z',WH,e=' opacity=".12"')
    c+=pa('M330,680L366,580H714L750,680Z',F('ad'))+ci(430,634,15,'#0B0D28')+ci(650,634,15,'#0B0D28')+rr(520,622,40,24,6,'#0B0D28')
    s+=s.cast(540,640,340,18,.55)+s.g(s.bob('<g transform="translate(54,4) scale(.9)">'+c+'</g>',.35,.16,(540,680)),s.an([(0,'transform:none'),(T1,'transform:none;animation-timing-function:'+OUT_),(T1+1.5,'transform:translateX(-12px) rotate(-.8deg);animation-timing-function:'+BCK),(T1+6,'transform:none'),(100,'transform:none')]),(540,680))
    s+=s.ltag(0,700,108,'Avant l’appli',74,46,way='pop',right=850)
    return s.done('A blue cassette labelled My story rewinds and the number of homes runs back from 400 to 10: before the app.')

def p_all_in_your_head():
    s=Z('Ktet'); s.front=True; s.day(0,520,10,470,640); F=s.f
    HP='M286,800V640C168,596 96,486 96,342C96,176 222,54 390,54C556,54 656,160 662,296C664,330 700,384 716,420C722,436 708,446 690,450C686,466 694,478 688,490C682,500 674,504 674,512C678,548 662,584 604,584C574,584 550,580 536,588C520,606 516,660 516,800Z'
    IC=[('phone',250,214,None),('msg',212,372,None),('cal',352,446,None),('broom',390,150,('Ménage',164)),('linge',378,300,('Linge',306)),('key',524,250,('Clés',448))]
    hs=s.fx('sh',pa(HP,'#E6EDF5',e=' opacity=".55"'))+_gr('Ktet_g',[(0,'#FFFFFF',.75),(.5,'#A0E4FF',.35),(1,'#38C9F6',.5)])+pa(HP,'url(#Ktet_g)')+pa(HP,'none',WH,7,' opacity=".95"')
    inn=''
    for i,(n,x,y,o) in enumerate(IC):
        b=s.fx('s2',ci(0,0,70,F('ba' if o else 'bk')))+(ico2(n,0,0,.98,ON if o else WH,AC if o else K) if n!='phone' else phoneicon(0,0,1.45,WH))+spec('M-48,-24A54,54 0 0 1 -14,-52',6,.6)
        b=s.bob(b,5,.7+i*.13,(0,0),'y'); a=3+i*4.6; fr=X(1180,260+i*70,120); ks=[(0,fr),(a,fr,'O'),(a+4.5,X(x-14,y,-10),'B'),(a+8,X(x,y))]
        if o: k=40+(i-3)*3; ks+=[(k,X(x,y),'I'),(k+5,X(764,o[1]-10,0,.86),'O'),(k+8,X(764,o[1],0,.86))]; s_=s.ap(tx(842,o[1]+17,o[0],50,K,UI,800),k+5,(842,o[1]),X(-50),d=3)
        else: s_=''
        inn+=s.tf(b,ks); hs+='' ; s+=s_
    hl=spec('M150,250C176,160 250,102 340,90',20,.85)+spec('M132,330C130,350 132,372 136,392',16,.7)
    vib=[(0,'transform:none'),(20,'transform:none')]+[(20+j*1.2,f'transform:translateX({(-1)**j*min(9,1+j*.6):.1f}px) rotate({(-1)**j*min(1.4,.2+j*.08):.2f}deg)') for j in range(1,17)]+[(41,'transform:none'),(100,'transform:none')]
    for j in range(3): s+=s.g(s.g(li(f'M{330+j*60},50C{310+j*60},20 {350+j*60},0 {330+j*60},-40',"#98A8B8",13,f' filter="url(#{s.u}_b4)"'),s.an([(0,'opacity:0;transform:translateY(30px)'),(40,'opacity:.9;transform:none'),(100,'opacity:0;transform:translateY(-40px)')],'',(.8,1,.9)[j])),s.an([(0,'opacity:0'),(24,'opacity:0'),(28,'opacity:1'),(42,'opacity:1'),(46,'opacity:0'),(100,'opacity:0')],'opacity: 0'))
    s+=s.g(hs,s.an(vib),(400,760))+inn+s.g(hl,s.an(vib),(400,760))
    s+=s.ltag(0,646,124,'Déléguez',80,58,way='right',right=1040)
    return s.done('Phone, messages, calendar, cleaning, laundry and keys fly into a glass head until it shakes; three of them leave: delegate.')

def p_welcome_kit():
    s=Z('Kkit'); s.day(700,560,20,440,620); F=s.f; IT=(8,17,26,35)
    def roll(x,y,r): return s.fx('s2',ci(x,y,r,F('bw')))+pa(f'M{x-r*.62},{y}a{r*.62},{r*.62} 0 1 1 {r*.62},{r*.62}a{r*.42},{r*.42} 0 1 1 {r*.4},{-r*.42}a{r*.2},{r*.2} 0 1 0 {-r*.4},0','none','#B0C2D2',7)
    tow=roll(170,382,62)+roll(286,384,62)+roll(228,292,62)
    bot=pa('M372,430V236C372,204 392,196 396,176V140H448V176C452,196 472,204 472,236V430Z',F('ah'))+pa('M378,330V240C378,210 396,202 402,180H410C406,206 392,216 392,246V330Z',WH,e=' opacity=".6"')+rr(390,112,64,38,9,F('w'))+rr(372,262,100,96,0,F('w'))+pa('M422,278c-22,30 -24,38 -24,46a24,24 0 0 0 48,0c0,-8 -2,-16 -24,-46Z',AC)
    soa=T(540,366,s.fx('s2',rr(-66,-34,132,70,26,F('w')))+tx(0,14,'savon',36,SO,UI,800,'middle'),-8)+''.join(s.bob(ci(x,y,r,F('bw'),' opacity=".9"'),5,1.4+r*.02,(x,y),'y') for x,y,r in((508,296,14),(560,286,20),(592,310,11)))
    ky=T(620,246,s.fx('s2',key3(s,'s')),12,.86)
    for (g,a,o) in ((tow,IT[0],(228,430)),(bot,IT[1],(422,430)),(ky,IT[3],(620,430)),(soa,IT[2],(540,430))): s+=s.land(g,a,0,-560,(4,-5,6,14)[IT.index(a)],o,d=5)
    bk_='M66,424H674L620,706C616,722 606,730 590,730H150C134,730 124,722 120,706Z'
    wk=''.join(f'<g transform="translate({60+c*48+(r%2)*24},{440+r*36})">'+rr(0,0,44,30,9,F('c' if (r+c)%2 else 'k'))+rr(5,4,34,7,3.5,WH,' opacity=".28"')+'</g>' for r in range(8) for c in range(-1,14))
    bas=s.fx('sh',pa(bk_,F('k')))+clip('Kkit_b',wk+pa(bk_,F('dn'),e=' opacity=".7"'),pa(bk_,'#000'))+s.fx('s2',rr(46,404,648,46,23,F('c')))+gloss(s,46,404,648,46,14,.5)
    bow=T(370,470,pa('M0,0C-60,-60 -130,-40 -116,0C-130,40 -60,60 0,0C60,-60 130,-40 116,0C130,40 60,60 0,0Z',F('a'))+pa('M-10,10L-54,96L-20,84L0,20L20,84L54,96L10,10Z',F('ad'))+ci(0,0,24,F('ba')),0,1.05)
    s+=s.cast(370,734,300,16,.5)+s.squash(bas+s.fx('s2',bow),IT,(370,730),.035)
    for i,(t,a) in enumerate(zip(('Serviettes','Eau','Savon','Clés'),IT)): y=110+i*104; s+=ci(740,y,33,F('wd'))+ci(740,y,26,WH)+tx(790,y+17,t,48,K,UI,800)+s.ap(chk(s,740,y,1.15),a+1,(740,y),d=4)
    s+=s.ltag(0,626,122,'Bienvenue',78,47,way='right',right=1046)
    return s.done('Rolled towels, a water bottle, soap and keys drop into a basket and tick off a list: welcome.')

def p_price_by_night():
    s=Z('Kpri'); s.day(650,520,10,470,600); F=s.f; NP_=[('lun',400),('mar',400),('mer',420),('jeu',500),('ven',620),('sam',650),('dim',580)]; KH=.6; G0_=650
    s+=tx(56,96,'Même appart',70,K,TITLE,800)+tx(58,150,'prix par nuit, en MAD',40,SO,UI,700)
    cl=''
    for i,(d,v) in enumerate(NP_):
        x=60+i*138; w=104; hot=i==5; m='ah' if hot else ('kh' if v>500 else None); a=12+i*3.6; h0,h1=500*KH,v*KH
        col=lambda q: pa(f'M{x+w},0l22,-14V500H{x+w}Z','#1C77A7' if q=='ah' else '#090A25' if q=='kh' else '#4F5F80')+pa(f'M{x},0l22,-14H{x+w+22}L{x+w},0Z','#B4EAFF' if q=='ah' else '#98A8B8' if q=='kh' else '#E6EDF5')+rr(x,0,w,500,0,F(q))
        base=pa(f'M{x+w},0l22,-14V500H{x+w}Z','#4F5F80')+pa(f'M{x},0l22,-14H{x+w+22}L{x+w},0Z','#E6EDF5')+rr(x,0,w,500,0,F('c'))+rr(x+8,8,8,480,4,WH,' opacity=".3"')
        g=base+(s.seen(col(m)+rr(x+8,8,8,480,4,WH,' opacity=".35"'),a) if m else '')+(s.num([(0,'500'),(a+1.4,'')],x+w/2,60,46,WH)+s.num([(0,''),(a+1.5,str(v))],x+w/2,60,46,ON) if hot else s.num([(0,'500'),(a+2,str(v))],x+w/2,60,46,WH) if v!=500 else tx(x+w/2,60,'500',46,WH,TITLE,800,'middle'))
        cl+=s.tf(g,[(0,X(0,G0_-h0)),(a,X(0,G0_-h0),'m'),(a+5,X(0,G0_-h1+(8 if v<500 else -10)),'i'),(a+8,X(0,G0_-h1))]) if v!=500 else T(0,G0_-h0,g)
        s+=s.cast(x+w/2+30,656,66,12,.45)
    s+=li(f'M40,{G0_-300}H1040',AC,5,' stroke-dasharray="4 18"')
    s+=clip('Kpri_xc',cl,rr(-20,-60,1140,G0_+60,0,'#000'))
    for i,(d,v) in enumerate(NP_): s+=tx(60+i*138+52,712,d,44,K if i==5 else SO,UI,800,'middle')
    s+=s.ltag(0,104,104,'+30 % le samedi',57,48,right=1050)
    return s.done('Seven columns at the same price of 500; week nights go down, the weekend goes up, 30 percent more on Saturday.')

def p_office_on_wheels():
    s=Z('Kvoi'); s.open=True; s.words='w'; s.sky(); F=s.f
    s+=rr(-260,392,1600,200,0,F('a'),' opacity=".85"')+''.join(s.bob(rr(x,y,w,5,2.5,WH,' opacity=".7"'),6,1.6+x%7*.1,(x,y),'y').replace('translateY','translateX') for x,y,w in((90,420,120),(330,450,80),(560,424,150),(820,460,110),(960,430,90),(200,480,90)))+pa('M-260,512C-180,540 -100,536 -20,520C160,480 380,540 620,504C820,480 960,520 1120,496C1200,484 1280,500 1340,506V620H-260Z',F('fl'))
    for k,y,m,way,xs in((.95,560,'c',420,(330,1430)),(1.3,580,'k',900,(300,1020))): # the far palms go by slowly, the near ones faster; he slows down and stops
        for x in xs: s+=s.run(palm3(s,0,y,k,m),f'translateX({x}px)',f'translateX({x-way}px)')
    s+=rr(-260,574,1600,220,0,F('kd'))+rr(-260,780,1600,1100,0,'#0B0D28')+rr(-260,574,1600,8,0,'#98A8B8')+s.run(''.join(rr(x,690,110,13,6,WH) for x in range(-260,2600,220)),'none','translateX(-1320px)')
    s+=f'<g filter="url(#{s.u}_b10)" opacity=".7"><ellipse cx="640" cy="628" rx="400" ry="16" fill="#06071A"></ellipse></g>'
    s+=s.tf(s.bob(T(640,626,s.fx('s2',car3(s,road=True)),0,1.36),3,.8,(640,626),'y'),[(0,X(-50),'i'),(66,X())])
    for i,(y,l,sc_) in enumerate(((560,140,.8),(604,90,.65),(500,110,.95))): s+=s.g(rr(0,y,l,7,3.5,WH,' opacity=".85"'),s.an([(0,'transform:translateX(300px);opacity:0'),(20,'opacity:.9'),(100,'transform:translateX(-220px);opacity:0')],'opacity: 0',sc_))
    for i,t in enumerate(('Résa confirmée','Ménage lancé','Check-in fait')):
        a=8+i*11; y=44+i*92; w=round(tw(t,44)*1.02+132); s+=s.tf(plate(s,44,y,w,78,'',10,sh='sh')+tx(132,y+55,t,44,K,UI,800)+s.ap(chk(s,86,y+39,.9),a+3,(86,y+39),d=4),[(0,X(-620)),(a-4,X(-620),'O'),(a,X(14),'i'),(a+3,X())])
    s+=s.ltag(0,706,100,'Mon bureau',70,46,way='pop',right=760)
    return s.done('He drives a blue car along the sea past palm trees while three jobs get ticked off: my office.')

def p_day_off():
    s=Z('Kpla'); s.sky(); F=s.f
    for i,(y,m,o) in enumerate(((404,'a',.75),(456,'a',.9),(512,'ad',.55))): s+=wavy(s,pa(f'M-300,{y}'+'q30,-14 60,0t60,0'*16+f'V800H-300Z',F(m),e=f' opacity="{o}"'),(3.6,2.9,2.2)[i])+wavy(s,li(f'M-300,{y}'+'q30,-14 60,0t60,0'*16,WH,5,' opacity=".8"'),(3.6,2.9,2.2)[i])
    s+=pa('M-40,600C160,548 420,586 640,570C820,556 980,580 1120,560V800H-40Z',F('w'))+pa('M-40,600C160,548 420,586 640,570C820,556 980,580 1120,560','none',WH,10)
    s+=s.cast(390,712,340,20,.45)
    um=T(210,250,s.bob(pa('M-6,0H8L30,470H10Z',F('wh'))+s.fx('sh',pa('M-250,60C-220,-90 -90,-150 0,-150C90,-150 220,-90 250,60C210,30 170,30 125,56C90,26 40,26 0,52C-40,26 -90,26 -125,56C-170,30 -210,30 -250,60Z',F('ah')))+pa('M0,-150C-60,-110 -118,-30 -125,56C-90,26 -40,26 0,52Z',F('w'))+pa('M0,-150C100,-130 220,-60 250,60C210,30 170,30 125,56C118,-30 60,-110 0,-150Z',F('w'))+ci(0,-154,13,F('ba')),1.6,2.7,(20,470)),-6)
    s+=um
    ch=li('M250,640L420,650L640,520M330,646L300,726M560,570L620,726',F('kh'),18)
    bd=li('M300,614C360,560 390,622 430,616',F('sk'),44)+li('M250,622L322,574',F('sk'),42)+pa('M400,640C410,580 520,500 590,470C640,470 660,520 640,560C590,620 480,660 420,662Z',F('a'))+li('M600,520C560,560 520,560 486,540',F('sk'),30)
    hdm=T(668,440,s.bob(head3(s,'','smile',True),3,2.3,(0,90)),24,.68)
    s+=s.fx('s2',ch)+bd+li('M640,510L742,470L724,404',F('sk'),30)+hdm
    cnt=s.num([(0,'27'),(8,'19'),(14,'12'),(20,'7'),(26,'4'),(32,'2'),(38,'1'),(43,'0')],0,96,130,K,d=2)
    pq=T(0,-54,bubble(-50,-40,100,72,AC,'l',20)+rr(-30,-18,60,9,4.5,WH)+rr(-30,2,38,9,4.5,WH))+cnt
    s+=s.cast(900,704,110,14,.5)+s.shake(T(900,540,phone3(s,-104,-170,208,340,pq,34),8),(3,9,16,22,28,34),(900,700),5,1.4)+pa('M770,716C820,676 990,674 1040,716Z',F('w'))
    s+=s.ltag(0,104,124,'Jour off',84,49,right=1040)
    return s.done('At the beach under a blue parasol, he wears sunglasses while the unread messages on the phone go from 27 to 0: day off.')

def p_two_batteries():
    s=Z('Kbat'); s.night(0); F=s.f; T0,T1=5,44
    s+=f'<ellipse cx="640" cy="280" rx="560" ry="330" fill="{F("Lg")}" opacity=".7"></ellipse>'
    s+=s.steps([(0,'20 h'),(15,'21 h'),(25,'22 h'),(35,'23 h'),(T1,'minuit')],540,104,84,'#121437','middle')
    def cell(y,f0,f1,m,u):
        x,w,h=360,560,166; g=rr(x+w,y+48,30,70,12,F('s'))+s.fx('sh',rr(x,y,w,h,40,'#0B0D28',' opacity=".75"'))
        lq=s.tf(rr(x-w,y,w,h,0,F(m))+f'<ellipse class="mv" cx="{x}" cy="{y+h/2}" rx="13" ry="{h/2}" fill="#B4EAFF" style="{s.an([(0,"transform:scaleX(.5);animation-timing-function:ease-in-out"),(50,"transform:scaleX(1.4);animation-timing-function:ease-in-out"),(100,"transform:scaleX(.5)")],"",1.3)}; transform-origin: {x}px {y+h/2}px"></ellipse>',[(0,X(round(w*f0))),(T0,X(round(w*f0)),'l'),(T1,X(round(w*f1)))])
        for j in range(4): lq+=s.g(ci(x+40+j*120,y+h,8,'none',' stroke="#E6EDF5" stroke-width="3"'),s.an([(0,'transform:none;opacity:0'),(20,'opacity:.7'),(100,f'transform:translateY({-h}px);opacity:0')],f'animation-delay: -{j*.4:.1f}s',1.7)) if m=='a' and u=='p' else ''
        return g+clip(f'Kbat_{u}',lq,rr(x+8,y+8,w-16,h-16,32,'#000'))+rr(x,y,w,h,40,'none',' stroke="#D1F1FE" stroke-width="6"')+rr(x+30,y+18,w-60,34,17,F('gl'))+rr(x+30,y+18,w-60,8,4,WH,' opacity=".6"')
    CB='M950,524C1040,524 1050,440 1020,366C996,310 1010,238 950,238'
    s+=li(CB,F('wh'),18)+''.join(s.tf(s.fx('gw',ci(0,0,9,WH)),[(round(t,1),X(x,y),'l') for t,x,y,_ in follow(CB,0,100,14)],None,.9).replace('class="mv" style="',f'class="mv" style="animation-delay: -{j*.3:.1f}s; ',1) for j in range(3))
    s+=cell(155,.22,1.02,'a','p')+cell(441,.9,.05,'c','m')
    s+=s.g(clip('Kbat_xr',rr(300,441,90,166,0,F('r')),rr(368,449,544,150,32,'#000')),s.an([(0,'opacity:0'),(T1-3,'opacity:0'),(T1-1,'opacity:1'),(100,'opacity:1')]))
    P2=(90,68,45,23,4)
    ts=[0]+[round(T0+(T1-T0)*q/4,1) for q in range(1,5)] # white as long as the dark part is behind the number, ink once the blue is
    s+=s.num([(ts[0],'22 %'),(ts[1],'40 %'),(round(ts[2]-.3,1),'')],640,272,96,WH,d=1.8)+s.num([(0,''),(ts[2],'60 %'),(ts[3],'82 %'),(ts[4],'100 %')],640,272,96,ON,d=1.8)
    s+=s.num([(t,f'{v} %') for t,v in zip(ts,P2)],640,558,96,WH,d=1.8)
    s+=s.bob(T(190,238,phone3(s,-62,-104,124,208,pa('M12,-52L-30,12H-4L-14,56L32,-12H4Z',AC),24)),2,1.2,(190,340))
    s+=T(190,520,s.seen(head3(s,'open','smile'),0,18,.2)+s.seen(head3(s,'tired','flat'),18,36,.2)+s.seen(s.bob(head3(s,'shut','sad'),4,2.2,(0,90)),36),0,.86)
    s+=s.ltag(0,690,116,'Au lit !',82,48,way='pop',right=700)
    return s.done('From 8 pm to midnight a cable carries his energy to the phone: it goes to 100 percent while he drains to 4 percent. Go to bed.')

# ---------------------------------------------------------------- guests, business, calendar
def p_one_message():
    s=Z('Kmsg'); s.day(664,120,30,420,570); F=s.f; OUT=35
    B=[('Le code wifi ?',410),('C’est quel étage ?',500),('On arrive à 23 h',470),('Et le parking ?',430),('Vous êtes là ?',420)]
    for i,(t,w) in enumerate(B):
        x=56+(i%2)*56; y=166+i*98; a=2+i*5.4
        g=s.fx('sh',bubble(x,y,w,84,F('w' if i%2==0 else 'c'),'l',28))+gloss(s,x,y,w,84,24,.5)+tx(x+34,y+57,t,44,K if i%2==0 else WH,UI,800)
        s+=s.tf(s.ap(g,a,(x,y+84)),[(0,X()),(OUT+i*.5,X(),'I'),(OUT+4.5+i*.5,X(-760,-120-i*20,-24))],(x+w/2,y+42))
    nm=''.join(s.g(tx(56,122,t,88,K,TITLE,800),s.an(([(0,'opacity:1')] if a==0 else [(0,'opacity:0'),(a,'opacity:0;transform:scale(1.12)'),(a+.1,f'opacity:1;transform:scale(1.12);animation-timing-function:{OUT_}'),(a+2.4,'opacity:1;transform:none')])+[(b,'opacity:1;transform:none'),(b+.1,'opacity:0;transform:none'),(100,'opacity:0;transform:none')],'opacity: 0'),(56,90)) for a,b,t in((0,7.4,'1 message'),(7.4,12.8,'9 messages'),(12.8,18.2,'18 messages'),(18.2,23.6,'33 messages'),(23.6,OUT+3,'47 messages')))
    s+=nm+s.ap(tx(56,300,'1 message',88,K,TITLE,800),OUT+5,(56,300),X(0,40,0,.8))
    s+=s.g(f'<ellipse cx="830" cy="430" rx="400" ry="430" fill="{F("Lw")}"></ellipse>',s.an([(0,'opacity:0'),(48,'opacity:0'),(57,'opacity:1'),(100,'opacity:.9')]))
    s+=door3(s,672,84,320,580,'a',48,10,.2,T(832,240,s.bob(li('M0,-180V0','#98A8B8',5)+pa(star8(0,48,54),F('ba'))+pa(star8(0,48,24),WH),4.5,2.2,(0,-180))),hinge='r')
    s+=s.ltag(56,424,150,'1234',108,40,way='right')+s.ap(tx(60,560,'envoyé tout seul',50,SO,UI,800),46,(60,560),X(0,30,0,.9))
    return s.done('Guest messages pile up to 47, fly away, then one message with the door code opens the blue door.')

def p_guest_review():
    s=Z('Krev'); s.day(0,300,10,470,560); F=s.f
    def star3(R,m):
        P=[(math.cos(math.pi/5*i-math.pi/2)*(R if i%2==0 else R*.5),math.sin(math.pi/5*i-math.pi/2)*(R if i%2==0 else R*.5)) for i in range(10)]
        return pa(star5(0,0,R),F(m),AC if m=='ah' else '#BDCCD9',14)+''.join(f'<path d="M0,0L{P[i][0]:.1f},{P[i][1]:.1f}L{P[(i+1)%10][0]:.1f},{P[(i+1)%10][1]:.1f}Z" fill="{WH if i%2 else "#111333"}" opacity="{.26 if i%2 else .2}"></path>' for i in range(10))
    for i in range(5):
        x=138+i*201; a=4+i*4; s+=T(x,168,pa(star5(0,0,80),'#C2E7FF','#C2E7FF',12)+pa(star5(0,0,80),'none','#BDCCD9',3))
        g=s.fx('sh',T(x,168,star3(86,'ah')))
        if i<4: s+=s.land(g,a,0,-420,(-40,30,-30,40)[i],(x,168),d=4)
        else: s+=s.tf(g,[(0,X(0,-420,-40)),(16,X(0,-420,-40),'I'),(20,X(0,8,3),'O'),(23,X()),(38,X()),(39,X(-7,0,-7),'l'),(40,X(7,0,7),'l'),(41,X(-7,0,-7),'l'),(42,X(5,-14,6),'I'),(50,X(60,760,150)),(100,X(60,760,150))],(x,168))
    s+=s.ap(s.fx('sh',rr(56,304,968,244,40,F('w')))+gloss(s,56,304,968,244,34,.4)+s.fx('s2',ci(126,372,38,F('ba')))+T(126,374,ci(0,-10,12,ON)+pa('M-21,22a21,20 0 0 1 42,0Z',ON)),21,(540,548),X(0,60,0,.7))
    s+=s.write(tx(186,390,'Parfait, propre, bien placé.',54,K,UI,800),24,7)+s.write(tx(96,494,'Mais pas de capsules de café.',58,AL,UI,800),32,7)
    cup=pa('M60,-84c56,-10 56,60 -6,56','none','#D8E2EC',16)+pa('M-74,-104H74C74,-40 50,0 0,0C-50,0 -74,-40 -74,-104Z',F('wh'))+f'<ellipse cx="0" cy="-104" rx="74" ry="15" fill="#E6EDF5"></ellipse><ellipse cx="0" cy="-102" rx="60" ry="10" fill="{F("kd")}"></ellipse>'
    s+=s.cast(860,728,140,12,.45)+f'<ellipse cx="860" cy="724" rx="130" ry="17" fill="{F("wd")}"></ellipse><ellipse cx="860" cy="718" rx="130" ry="16" fill="{F("w")}"></ellipse>'+T(860,716,cup)
    s+=s.ltag(70,660,130,'4 sur 5',92,52)
    return s.done('Five blue stars land, the comment ends on missing coffee capsules, one star breaks loose and falls: 4 out of 5.')

def p_air_con():
    s=Z('Kclm'); s.open=True; s.day(660,60,150,360,480); F=s.f; T0,T1=6,44
    s+=s.fx('sh',rr(60,48,500,164,34,F('w')))+gloss(s,60,48,500,164,28,.5)+rr(92,164,436,24,12,F('kd'))+s.g(rr(96,178,428,16,8,F('wd')),s.an([(0,'transform:translateY(0px);animation-timing-function:ease-in-out'),(50,'transform:translateY(8px);animation-timing-function:ease-in-out'),(100,'transform:translateY(0px)')],'',1.7))+s.g(ci(508,96,9,AC),s.an([(0,'opacity:1'),(50,'opacity:.3'),(100,'opacity:1')],'',.8))+tx(96,110,'18°',46,'#98A8B8',UI,800)
    for i in range(6): 
        x=130+i*72; s+=s.g(li(f'M{x},214C{x-26},262 {x+26},300 {x},348C{x-20},390 {x+16},414 {x-4},446',WH,15,f' filter="url(#{s.u}_b4)"')+li(f'M{x},222C{x-22},264 {x+22},300 {x},340','#A0E4FF',6),s.an([(0,'opacity:0;transform:translateY(-50px)'),(35,'opacity:1;transform:none'),(100,'opacity:0;transform:translateY(80px)')],f'animation-delay: -{i*.21:.2f}s',1.25))
    bed_=rr(44,404,34,290,14,F('kh'))+rr(560,560,26,134,12,F('kh'))+rr(60,590,520,70,16,F('c'))+s.fx('s2',rr(88,500,170,88,34,F('w')))+pa('M226,600C236,540 280,528 330,530H520C560,530 578,560 578,604V640H226Z',F('a'))+pa('M226,600C236,540 280,528 330,530H372C330,540 306,570 300,612H226Z',F('w'))+spec('M400,548H520',8,.4)
    s+=s.cast(320,694,290,14,.5)+s.fx('sh',bed_)
    s+=s.fx('sh',ci(820,214,164,F('kh')))+ci(820,214,142,F('w'))+''.join(li(f'M{820+math.cos(q)*118:.0f},{214+math.sin(q)*118:.0f}L{820+math.cos(q)*(98 if j%2 else 88):.0f},{214+math.sin(q)*(98 if j%2 else 88):.0f}','#98A8B8',7) for j,q in enumerate([math.pi/6*i for i in range(12)]))+tx(820,300,'kWh',38,SO,UI,800,'middle')
    s+=s.tf(li('M820,238V116',AC,13),[(0,'rotate(0deg)','I'),(T0+6,'rotate(300deg)','l'),(T1-4,'rotate(2900deg)','O'),(T1,'rotate(3240deg)','B'),(T1+4,'rotate(3216deg)')],(820,214))+s.fx('s2',ci(820,214,22,F('bk')))+pa('M724,120A134,134 0 0 1 840,82',"none",WH,14,' opacity=".8"')
    s+=tx(820,446,'Check-out à 11 h',46,SO,UI,800,'middle')+s.num([(0,'11 h')]+[(round(T0+(T1-T0)*(i+1)/9,1),f'{12+i} h') for i in range(9)],820,590,150,K,d=1.6)
    s+=s.g(rr(-260,-900,1600,3200,0,'#8FA9C4'),s.an([(0,'opacity:0'),(T0,'opacity:0;animation-timing-function:linear'),(T1,'opacity:.3'),(100,'opacity:.3')],'opacity: .3'))
    s+=s.ltag(0,694,108,'9 h pour rien',70,49,way='right',right=1040)
    return s.done('An empty room after check-out: the air conditioner blows, the meter spins, the hour goes from 11 to 20.')

def p_welcome_book():
    s=Z('Kliv'); s.day(664,560,20,440,600); F=s.f; 
    def row6(y,ic,t,d,a): 
        bl=s.fx('s2',ci(612,y,40,F('ba')))+(ic if ic[0]=='<' else '')
        return s.ap(bl,a,(612,y))+s.ap(tx(676,y-4,t,46,K,TITLE,800)+tx(676,y+36,d,34,SO,UI,700),a+1,(676,y),X(-40,0,0,.9))
    wf=T(612,196,ci(0,17,6,ON)+li('M-13,4a18,18 0 0 1 26,0M-24,-8a34,34 0 0 1 48,0',ON,6)); rg=T(612,338,rr(-17,-21,34,42,6,ON)+li('M-8,-9H8M-8,1H8M-8,11H3',AC,4)); pk6=tx(612,498,'P',50,ON,TITLE,800,'middle')
    RP=pa('M540,84H950a16,16 0 0 1 16,16V584a16,16 0 0 1 -16,16H540Z',F('w')); LP=pa('M540,84H130a16,16 0 0 0 -16,16V584a16,16 0 0 0 16,16H540Z',F('w'))
    mp=clip('Kliv_xm',rr(150,120,356,444,24,F('wd'))+pa('M130,250L520,190V230L130,292ZM250,100H296V600H250ZM400,100L430,600H394L364,100Z',WH)+rr(306,330,70,90,10,'#A0E4FF')+pa('M130,460C240,420 380,470 520,430V600H130Z','#77DAFE'),rr(150,120,356,444,24,'#000'))
    pn=s.fx('sh',pa('M330,350C290,290 268,266 268,232a62,62 0 0 1 124,0C392,266 370,290 330,350Z',F('ah')))+ci(330,232,24,WH)
    bk6=s.fx('sh',pa('M540,70H964a18,18 0 0 1 18,18V598a18,18 0 0 1 -18,18H540Z',F('kh')))+''.join(rr(540,88+j*2,428-j*2,508-j*4,8,('#D8E2EC','#F3F6FA')[j%2]) for j in range(4))+RP+pa('M540,84H600L540,600Z','#98A8B8',e=' opacity=".18"')
    bk6+=row6(196,wf,'Wifi','code maison',24)+row6(338,rg,'Règles','calme dès 22 h',30)+row6(480,pk6,'Parking','rue 4, à gauche',36)
    lf6=s.tf(s.fx('sh',pa('M540,70H116a18,18 0 0 0 -18,18V598a18,18 0 0 0 18,18H540Z',F('kh')))+LP+pa('M540,84H470L540,600Z','#98A8B8',e=' opacity=".22"')+mp,[(0,'scaleX(0)'),(13,'scaleX(0)','O'),(18,'scaleX(1.02)','i'),(21,'scaleX(1)')],(540,340))+s.ap(pn,19,(330,350),X(0,-90,0,.4))
    cv=s.tf(pa('M540,70H964a18,18 0 0 1 18,18V598a18,18 0 0 1 -18,18H540Z',F('ah'))+rr(552,70,12,546,0,'#1C77A7',' opacity=".5"')+pa(star8(766,280,104),'none','#D1F1FE',7)+pa(star8(766,280,52),WH)+tx(766,480,'Bienvenue',76,ON,TITLE,800,'middle')+pa('M590,90H900L640,600H590Z',WH,e=' opacity=".08"'),[(0,'scaleX(1)'),(7,'scaleX(1)','I'),(13,'scaleX(0)'),(100,'scaleX(0)')],(540,340))
    s+=s.tf(s.cast(540,650,400,18,.5)+bk6+lf6+cv,[(0,X(-216,24)),(7,X(-216,24),'m'),(18,X(0,24))])
    s+=s.ltag(0,700,112,'1 seul lien',78,50,way='pop',right=800)
    return s.done('A blue welcome book opens on the map, the wifi code, the house rules and the parking.')

def p_three_homes():
    s=Z('Kbie'); s.day(0,520,10,470,640); F=s.f; HA=(5,30,34)
    def hs6(i,x,a):
        g=T(x,268,s.fx('sh',house3(s,1,'k' if i else 'k','a'))); wn=lambda f: ''.join(pa(archp(x+q,268-178,48,64),f) for q in(-84,-24,36))
        return s.land(s.cast(x,272,120,9,.45)+g+wn('#2F395B')+s.g(s.fx('gy',wn(LIT)),s.an([(0,'opacity:0'),(a+4,'opacity:0'),(a+4.6,'opacity:1'),(100,'opacity:1')])),a,0,-420,0,(x,268),d=4)
    s+=s.fx('s2',rr(40,266,1000,22,11,F('w')))+''.join(hs6(i,200+i*340,a) for i,a in enumerate(HA))
    s+=s.cast(540,744,470,14,.4)+s.fx('sh',f'<g transform="rotate(-.6 540 520)">{rr(56,318,968,410,18,F("w"))}</g>')+''.join(li(f'M90,{y}H990','#D8E2EC',2.5) for y in(430,532,650))
    s+=s.write(tx(96,418,'500 MAD × 18 nuits = 9 000',86,K,HAND,700),9,9)+s.write(tx(96,520,'× 20 % pour toi = 1 800',86,K,HAND,700),19,8)+s.write(tx(96,636,'× 3 biens =',94,K,HAND,700),37,5)
    s+=s.ltag(522,618,118,'5 400 MAD',77,46,way='right')
    return s.done('Three homes land on a shelf and light up while the sum writes itself: 9 000, then 1 800, then 5 400 dirhams for three homes.')

def p_70_30():
    s=Z('Ksep'); s.day(0,560,20,440,640); F=s.f; T0,T1=8,42; cx,cy=322,392
    s+=s.cast(cx+20,cy+270,230,20,.45)+s.fx('sh',f'<circle cx="{cx}" cy="{cy}" r="210" fill="none" stroke="{F("k")}" stroke-width="112"></circle>')
    s+=f'<circle class="mv" cx="{cx}" cy="{cy}" r="210" fill="none" stroke="{F("a")}" stroke-width="124" pathLength="100" stroke-dasharray="70 200" transform="rotate(-90 {cx} {cy})" style="{s.an([(0,"stroke-dashoffset:66"),(T0,f"stroke-dashoffset:66;animation-timing-function:{MOVE}"),(T1-3,"stroke-dashoffset:-1.5;animation-timing-function:ease-in-out"),(T1,"stroke-dashoffset:0"),(100,"stroke-dashoffset:0")])}"></circle>'
    s+=f'<path d="M{cx-250},{cy-10}A250,250 0 0 1 {cx+60},{cy-243}" fill="none" stroke="{WH}" stroke-width="14" stroke-linecap="round" opacity=".45"></path><circle cx="{cx}" cy="{cy}" r="266" fill="none" stroke="{WH}" stroke-width="3" opacity=".35"></circle>'
    s+=s.fx('sh',ci(cx,cy,150,F('bw')))+tx(cx,cy-8,'Ta',72,K,TITLE,800,'middle')+tx(cx,cy+60,'journée',72,K,TITLE,800,'middle')
    s+=s.tf(s.fx('s2',ci(cx,cy-210,46,F('bw')))+ico('broom',cx,cy-210,.62,K),[(0,'rotate(14deg)'),(T0,'rotate(14deg)','m'),(T1-3,'rotate(257deg)','i'),(T1,'rotate(252deg)')],(cx,cy))
    s+=s.ap(tx(640,330,'chercher des',54,K,UI,800)+tx(640,394,'propriétaires',54,K,UI,800),47,(640,360),X(0,40,0,.9))
    s+=s.ap(tx(640,560,'30 %',116,K,TITLE,800)+tx(644,628,'opérationnel',54,SO,UI,800),30,(640,560),X(0,40,0,.8))
    s+=s.ltag(640,190,150,'70 %',108,45,way='right')
    return s.done('A day that is almost all cleaning, keys and messages turns into 70 percent finding owners and 30 percent running homes.')

def p_four_doors():
    s=Z('Kpor'); s.day(600,60,10,470,560); F=s.f; OA=(5,14,23,32)
    s+=tx(48,114,'Ton propriétaire ?',68,K,TITLE,800)
    DX=[48+i*254 for i in range(4)]
    it6=[lambda x:T(x+72,430,bust3(s,'c')+head3(s,'open','smile'),0,.42)+T(x+140,460,bust3(s,'k')+head3(s,'happy','grin'),0,.46),
     lambda x:T(x+110,430,phone3(s,-52,-94,104,188,pa('M0,34c-50,-34 -46,-68 -20,-68c12,0 20,12 20,12s8,-12 20,-12c26,0 30,34 -20,68Z',F('ah')),20),6),
     lambda x:T(x+110,360,s.fx('s2',key3(s,'ah')),8,.95),
     lambda x:T(x+110,440,s.fx('sh',rr(-62,-92,124,184,8,F('w')))+pa(archp(-32,-66,64,70),F('ah'))+rr(-40,24,80,10,5,K)+rr(-40,46,54,10,5,'#98A8B8'),8)]
    for i,x in enumerate(DX):
        s+=s.g(f'<ellipse cx="{x+105}" cy="420" rx="230" ry="260" fill="{F("Lw")}"></ellipse>',s.an([(0,'opacity:0'),(OA[i],'opacity:0'),(OA[i]+7,'opacity:.9'),(100,'opacity:.7')]))
        s+=door3(s,x+8,206,210,394,('k','a')[i%2],OA[i],8,.13,s.tf(it6[i](x),[(0,X(0,60,0,.7)),(OA[i]+2,X(0,60,0,.7),'B'),(OA[i]+9,X())],(x+110,560)))
        s+=s.ap(tx(x+113,680,('Entourage','Réseaux','Gardien','Flyers')[i],46,K,UI,800,'middle'),OA[i]+4,(x+113,670),X(0,40,0,.7))
    s+=s.ltag(0,96,112,'4 portes',76,46,right=1046)
    return s.done('Four doors open one after the other onto the light: people you know, social networks, the building guard, flyers.')

def p_nine_posts():
    s=Z('Kpub'); s.day(690,540,20,460,620); F=s.f; T9=[3+i*3.6 for i in range(9)]
    def tl(i): 
        m=('ah','k','wd','k','wd','ah','wd','ah','k')[i]; c=WH if m=='k' else ON; g=rr(-54,-54,108,108,14,F(m))
        ic=[pa(archp(-22,-30,44,60),c),pa(star8(0,0,34),c)+pa(star8(0,0,14),AC if m=='ah' else K),ico('bed',0,2,.8,c),pa(star5(0,2,36),c),T(0,-22,key3(s,'kh'),0,.36),T(0,-4,ci(0,-14,16,c)+pa('M-30,34a30,30 0 0 1 60,0Z',c)),T(0,34,palm3(s,-4,0,.36,'k')),pa('M-38,28L-8,-24L12,8L22,-6L40,28Z',c)+ci(24,-26,9,c),pa('M-32,-2L0,-32L32,-2V30H-32Z',c)][i]
        return g+ic+gloss(s,-54,-54,108,108,10,.35)
    scr=ci(134,150,42,F('ba'))+T(134,152,ci(0,-10,13,ON)+pa('M-22,24a22,20 0 0 1 44,0Z',ON))+rr(196,124,170,18,9,K)+rr(196,156,110,14,7,'#98A8B8')
    for i in range(9): X0_,Y0_=139+(i%3)*121,276+(i//3)*121; scr+=rr(X0_-54,Y0_-54,108,108,14,'#E8EFF4')+s.ap(T(X0_,Y0_,tl(i)),T9[i],(X0_,Y0_),d=3.4)
    ntf=s.fx('sh',rr(82,56,356,118,28,F('a')))+gloss(s,82,56,356,118,22,.4)+ci(138,115,34,WH)+phoneicon(138,115,.8,K)+tx(188,108,'Propriétaire',38,ON,TITLE,800)+tx(188,148,'appel entrant',32,ON,UI,700)
    s+=s.cast(260,702,210,16,.5)+s.shake(phone3(s,54,28,412,664,scr,52)+s.land(ntf,40,0,-260,0,d=4),(41,50,60,72,84),(260,690),8,1.6)
    s+=s.num([(0,'0')]+[(round(a+1,1),str(i+1)) for i,a in enumerate(T9)],760,350,360,K,d=1.8)+s.steps([(0,'publication'),(round(T9[1]+1,1),'publications')],760,436,62,SO,'middle',font=UI)
    s+=s.ltag(0,610,132,'Il t’appelle',84,46,way='right',right=1040)
    return s.done('An empty Instagram grid fills up to nine posts, then the owner calls.')

def p_double_booking():
    s=Z('Kcad'); s.day(0,40,10,470,640); F=s.f; HT=16; MV=37; x0,cw=78,132
    bx=x0+cw*3.5+4; bw=cw*3-8
    gd=calb(s,50,76,980,500,x0,cw,12,'Ton appartement')
    gd+=s.tf(cap3(s,x0+cw*.5+4,284,bw,104,'Airbnb','k',50),[(0,'scaleX(0)'),(2,'scaleX(0)','O'),(7,'scaleX(1.02)','i'),(9,'scaleX(1)')],(x0+cw*.5,330))
    rg6=rr(bx-cw*2-10,268,cw*2+18,200,36,'none',f' stroke="{AL}" stroke-width="13"'); rt=tx(540,540,'2 voyageurs, 1 porte',66,AL,TITLE,800,'middle')
    gd+=s.seen(s.g(rg6,s.an([(0,'opacity:1'),(50,'opacity:.35'),(100,'opacity:1')],'',.45)),HT+1,MV-1,.4)+s.seen(rt,HT+2,MV-1,.5)
    s+=s.shake(gd,(HT,),(540,76),9,1.2)
    s+=s.tf(cap3(s,bx,284,bw,104,'Booking','ah',50),[(0,X(-cw*2,-520,-12)),(HT-6,X(-cw*2,-520,-12),'I'),(HT,X(-cw*2,66,-3),'O'),(HT+2,X(-cw*2-4,46,2),'I'),(HT+4,X(-cw*2,62,-1)),(MV-4,X(-cw*2,62,-1),'m'),(MV,X(-cw*2,20,0),'m'),(MV+6,X(12,0,0),'i'),(MV+9,X())],(bx+bw/2,336))
    s+=s.ltag(0,668,130,'0 double réservation',74,49,way='pop',right=1000)
    return s.done('Two bookings land on the same nights, the calendar shakes, then one slides to the free days.')

def p_one_calendar():
    s=Z('Kune'); s.day(0,320,10,470,640); F=s.f; x0,cw=78,132; HB=(10,22,34)
    b=s.fx('sh',rr(46,190,988,540,44,F('c')))+gloss(s,46,190,988,540,36,.25)+rr(66,210,948,500,32,F('w'))
    b+=''.join(tx(x0+cw*i+cw/2,276,d,42,SO,UI,800,'middle') for i,d in enumerate(('lun','mar','mer','jeu','ven','sam','dim')))+''.join(li(f'M{x0+cw*i},300V690','#D8E2EC',3) for i in range(1,7))
    SL6=((0,3,'Airbnb','ah',312),(2,3,'Booking','k',440),(4,3,'Abritel','c',568)); bl=''
    for (c,n,t,m,y),a,(fx_,fy,fr_) in zip(SL6,HB,((-700,-200,-30),(120,-640,24),(760,-260,32))):
        x=x0+cw*c+6; w=cw*n-12; b+=rr(x,y,w,112,30,'#BDCCD9')+rr(x+3,y+9,w-6,103,27,'#E6EDF5')
        bl+=s.tf(cap3(s,x+4,y+4,w-8,104,t,m,56),[(0,X(fx_,fy,fr_,1.25)),(a-6,X(fx_,fy,fr_,1.25),'O'),(a-1.6,X(0,-26,-3,1.16),'I'),(a,X(0,3,0,1),'O'),(a+3,X())],(x+w/2,y+56))
    s+=s.squash(b+bl,HB,(540,730),.018)
    s+=s.ltag(0,98,128,'1 seul calendrier',80,44,right=970)
    return s.done('Airbnb, Booking and Abritel each drop their bookings into one board, like blocks into their slots.')

def p_who_is_free():
    s=Z('Klib'); s.sky(); F=s.f; FREE=(3,11,17); s+=pa('M-40,700C200,670 700,680 1120,690V800H-40Z',F('fl'))
    g=s.cast(380,716,340,16,.5)+pa('M668,196l34,-20V700L668,716Z',F('wd'))+s.fx('sh',rr(72,196,596,520,0,F('w')))+pa('M52,196l34,-24H716L688,196Z',WH)+rr(52,192,636,26,6,F('c'))
    rn=random.Random(11); off=[i for i in range(20) if i not in FREE]; rn.shuffle(off); wt={i:14+j*1.35 for j,i in enumerate(off)}
    for i in range(20):
        x=104+(i%5)*110; y=244+(i//5)*116; a=archp(x,y,74,90); g+=pa(archp(x-7,y-7,88,97),'#CBD7E2')+pa(a,F('kd'))+rr(x-10,y+88,94,10,4,F('wd'))
        on=s.fx('gy',pa(a,F('y')))+pa(a,F('gl'),e=' opacity=".5"')+li(f'M{x+37},{y+4}V{y+90}M{x},{y+46}h74',K,4,' opacity=".35"')
        g+=on if i in FREE else s.g(on,s.an([(0,'opacity:1'),(round(wt[i],1),'opacity:1'),(round(wt[i]+.5,1),'opacity:0'),(100,'opacity:0')],'opacity: 0'))
        if i in FREE: g+=s.ap(s.fx('gy',pa(a,F('y'))+pa(a,F('gl'),e=' opacity=".6"')+pa(star8(x+37,y+52,20),K)),40+FREE.index(i)*2,(x+37,y+50),X(0,0,0,.6))
    s+=g+s.ap(s.fx('sh',bubble(46,34,690,112,F('w'),'l',34))+gloss(s,46,34,690,112,28,.5)+tx(86,107,'4 personnes, du 12 au 15 ?',48,K,UI,800),3,(46,146))
    nn=[(0,'20')]+[(round(wt[off[j]]+.3,1),str(19-j)) for j in(3,7,11,14,16)]; s+=s.num(nn,890,400,250,K,d=1.8)
    s+=s.steps([(0,'logements'),(39,'logements')],890,476,56,SO,'middle',font=UI)
    s+=s.ltag(0,606,126,'libres',86,45,way='right',right=1040)
    return s.done('A guest asks for four people from 12 to 15. Twenty windows are lit, then only three stay blue.')

# ---------------------------------------------------------------- clients, a founder's story, owners, rules, cleaning
def p_cold_call():
    s=Z('Kapl'); s.day(690,560,20,440,620); F=s.f; T0,T1=2,42
    scr=ci(238,196,70,F('ba'))+T(238,200,ci(0,-18,22,ON)+pa('M-38,38a38,36 0 0 1 76,0Z',ON))+tx(238,326,'Conciergerie',46,K,TITLE,800,'middle')+tx(238,376,'appel en cours',34,SO,UI,700,'middle')
    scr+=s.fx('s2',ci(238,560,58,F('r')))+f'<g transform="rotate(135 238 560)">{phoneicon(238,560,1.25,WH)}</g>'+''.join(ci(x,560,36,'#D8E2EC') for x in(126,350))
    for j in range(3): s+=s.g(f'<circle cx="238" cy="196" r="96" fill="none" stroke="{AC}" stroke-width="9"></circle>',s.an([(0,'opacity:.8;transform:scale(.8)'),(100,'opacity:0;transform:scale(2.5)')],f'animation-delay: -{j*.5}s',1.5),(238,196))
    s+=s.cast(240,702,190,16,.5)+s.shake(phone3(s,54,36,368,660,scr,54),(3,),(238,696),6,1.2)
    HB=(70,130,96,190,240,150,280,210,120,250,170,90,140,64)
    for i,h in enumerate(HB):
        x=478+i*42; d=.38+(i*7%5)*.09
        b=s.g(rr(x,400-h/2,26,h,13,F('ah' if i%3 else 'kh')),s.an([(0,'transform:scaleY(1);animation-timing-function:ease-in-out'),(50,f'transform:scaleY({.3+(i*3%4)*.14:.2f});animation-timing-function:ease-in-out'),(100,'transform:scaleY(1)')],'',d),(x+13,400))
        s+=s.tf(b,[(0,'scaleY(1)'),(T1,'scaleY(1)','O'),(T1+4,'scaleY(.22)')],(x+13,400))
    s+=s.num([(0,'0:05')]+[(round(T0+(T1-T0)*i/8,1),f'0:{5+i*5:02d}') for i in range(1,9)],766,210,190,K,d=1.6)
    s+=s.ltag(0,612,106,'« OK, montre-moi »',57,48,way='right',right=1052)
    return s.done('A phone call: the sound bars move, the timer runs to 45 seconds, then the answer is OK, show me.')

def p_twenty_no():
    s=Z('Knon'); s.day(716,560,10,440,650); F=s.f; TT=[2+i*1.95 for i in range(20)]
    s+=s.cast(340,724,320,16,.5); wl=''
    for i in range(20):
        c=i%5; r=i//5; x=44+c*126; y=594-r*126
        g=rr(x,y,120,120,18,F('k'))+rr(x+5,y+5,110,46,14,F('gl'),' opacity=".35"')+li(f'M{x+18},{y+2}H{x+102}','#98A8B8',3,' opacity=".8"')+tx(x+60,y+78,'non',50,WH,TITLE,800,'middle')
        wl+=s.land(g,round(TT[i]+1.5,1),0,-760,(-14,10,-8,12,-10)[c],(x+60,y+60),d=4)
    s+=s.squash(wl,(12,22,32,41),(340,714),.012)
    ii=[0,2,4,6,8,10,12,14,16,18,19]; s+=s.num([(0,'0')]+[(round(TT[i]+1.6,1),str(i+1)) for i in ii],860,300,250,K,d=1.5)+tx(860,380,'fois non',62,SO,UI,800,'middle')
    s+=s.conf(860,520,51,14,3,(170,320),(720,60,1010,300),.75)
    s+=s.ltag(0,590,126,'1 oui',88,48,right=1046)
    return s.done('Twenty blocks fall into a wall, each one says non, then one blue tag drops: one oui.')

def p_three_contracts():
    s=Z('Ktro'); s.sky(); s.sun=False; s.bg=s.bg.split('<g class="mv"')[0]; F=s.f; SG=(9,22,35)
    sa='M90,330C260,40 800,20 1000,250'; s+=pa(sa,'none',WH,7,' stroke-dasharray="2 22"')
    sun=f'<circle cx="0" cy="0" r="230" fill="{F("Ly")}"></circle>'+ci(0,0,62,LIT)+s.g(''.join(li(f'M{math.cos(q)*80:.0f},{math.sin(q)*80:.0f}L{math.cos(q)*106:.0f},{math.sin(q)*106:.0f}',LIT,11) for q in [math.pi/6*i for i in range(12)]),s.an([(0,'transform:none'),(100,'transform:rotate(30deg)')],'',2.5),(0,0))
    s+=s.tf(sun,[(t,X(round(x),round(y)),'l') for t,x,y,_ in follow(sa,0,46,14)])
    s+=rr(-40,640,1160,160,0,F('fl'))+rr(-40,640,1160,5,0,WH)
    pn=[(0,X(1180,300,20))]
    for i,a in enumerate(SG):
        x=52+i*334; sd=f'M{x+44},566c26,-74 50,-66 40,-14c28,-46 48,-38 44,-4c26,-34 58,-22 96,-34'
        s+=s.cast(x+154,656,140,12,.4)+s.fx('sh',rr(x,250,308,396,16,F('w')))+gloss(s,x,250,308,396,12,.3)+tx(x+36,326,'Contrat',54,K,TITLE,800)+''.join(rr(x+36,y,w,14,7,'#C6D3DF') for y,w in((362,220),(396,190),(430,226),(464,140)))+li(f'M{x+36},586H{x+272}','#98A8B8',4)+s.draw(sd,a,6,AC,10)
        q=along(sd,a,6,8); pn+=[(a-5,X(round(q[0][1])+90,round(q[0][2])-120,8),'i')]+[(t,X(round(u),round(v)),'l') for t,u,v in q]+[(a+7,X(round(q[-1][1])+30,round(q[-1][2])-60,6),'m')]
        s+=s.ap(chk(s,x+262,304,1.05),a+7,(x+262,304),d=4)
    pn+=[(47,X(1260,200,30))]; pn=[k for i,k in enumerate(pn) if i==0 or k[0]>pn[i-1][0]]
    s+=s.tf(T(0,0,s.fx('sh',pen3(s)),28),pn)
    s+=s.ltag(0,704,112,'3 signés, 1 jour',74,51,way='pop',right=840)
    return s.done('The sun crosses the sky while a blue pen signs three contracts one after the other.')

def p_the_city_grows():
    s=Z('Kvil'); s.front=True; s.night(0); F=s.f; rn=random.Random(21)
    for i in range(16): s+=s.g(pa(star8(rn.randint(30,1050),rn.randint(20,330),rn.uniform(4,8)),'#E6EDF5'),s.an([(0,'opacity:.2'),(50,'opacity:.95'),(100,'opacity:.2')],'',1.2+i%5*.4))
    s+=s.fx('gy',pa(crescent(960,110,54,986,92,48),F('y')))
    GRP=[[] for _ in range(9)]; first=[]
    for (x,w,h,c,r,m) in ((-30,130,250,3,5,'c'),(108,150,360,3,7,'k'),(276,120,250,3,5,'c'),(408,160,420,4,8,'k'),(590,130,300,3,6,'c'),(730,150,380,3,7,'k'),(900,120,270,3,5,'c'),(1024,110,340,2,6,'k')):
        g,o=bld(s,x,790,w,h,c,r,m); s+=g
        for (a,b,q,v) in o:
            wv_=rr(round(a,1),round(b,1),round(q,1),round(v,1),3,LIT if rn.random()<.6 else LIT2); s+=rr(round(a,1),round(b,1),round(q,1),round(v,1),3,'#212749')
            if b<700: (first if len(first)<5 and rn.random()<.09 else GRP[rn.randrange(9)]).append(wv_)
    s+=s.fx('gy',''.join(first))
    for i,gp in enumerate(GRP): s+=s.seen(s.fx('gy',''.join(gp),' opacity=".96"') if i%3==0 else ''.join(gp),11+i*3.7,d=.6)
    s+=s.seen(s.num([(0,'10')]+[(11+i*4.7,v) for i,v in enumerate(('40','90','150','220','290','350','400'))],60,196,210,'#121437','start',d=1.8),0,46,.6)
    s+=s.seen(tx(64,266,'apparts, gérés sur WhatsApp',50,'#4E5F7C',UI,700),0,10,.6)
    s+=s.ltag(96,150,158,'+400 biens',108,46)
    return s.done('A city at night: a few windows are lit, then the whole city lights up while the number climbs from 10 flats to more than 400 homes.')

def p_the_excel_file():
    s=Z('Kxls'); s.day(0,60,10,470,640); F=s.f; CR=29; rn=random.Random(2)
    sh=rr(0,0,860,600,14,F('w'))+rr(0,0,860,64,14,F('c'))+rr(0,40,70,560,0,'#E8EFF4')
    sh+=''.join(tx(70+i*132+66,46,'ABCDEF'[i],36,WH,UI,800,'middle')+li(f'M{70+i*132},64V600','#C2E7FF',3) for i in range(6))+''.join(tx(35,64+j*67+46,str(j+1),32,SO,UI,800,'middle')+li(f'M0,{64+j*67}H860','#C2E7FF',3) for j in range(8))
    for j in range(8):
        for i in range(6):
            if rn.random()<.2: continue
            if (i,j) in((3,2),(1,4),(4,6)): sh+=rr(70+i*132+3,64+j*67+3,126,61,0,'#EAEFF5')+tx(70+i*132+66,64+j*67+46,'#REF!',34,AL,UI,800,'middle')
            else: sh+=rr(70+i*132+20,64+j*67+26,rn.randint(44,92),16,8,('#98A8B8','#4F5F80','#C6D3DF')[(i+j)%3])
    zz='420,-20 470,70 396,150 480,240 402,330 476,420 398,510 450,620'
    L6=clip('Kxls_l',sh,f'<path d="M-40,-20H{zz.split()[0]}'+''.join('L'+q for q in zz.split()[1:])+'H-40Z"></path>'); R6=clip('Kxls_rr',sh,f'<path d="M900,-20H{zz.split()[0]}'+''.join('L'+q for q in zz.split()[1:])+'H900Z"></path>')
    L6=L6.replace('H420,-20','H420'); R6=R6.replace('H420,-20','H420')
    app=rr(400,110,150,26,13,K)+ci(664,122,18,F('ba'))+s.fx('s2',rr(400,164,280,170,22,F('w')))+''.join(rr(416+c*51,180+r*50,42,40,9,'#D5E0EA') for r in range(3) for c in range(5))+rr(416,180,93,40,9,F('a'))+rr(518,230,144,40,9,F('k'))+rr(467,280,144,40,9,F('a'))+''.join(s.fx('s2',rr(400,y,280,72,20,F('w')))+chk(s,440,y+36,.7)+rr(478,y+22,w,12,6,K)+rr(478,y+42,w*.6,12,6,'#98A8B8') for y,w in((360,150),(448,120)))
    s+=s.g(f'<ellipse cx="540" cy="350" rx="480" ry="440" fill="{F("Lw")}"></ellipse>',s.an([(0,'opacity:0'),(CR,'opacity:0'),(CR+8,'opacity:1'),(100,'opacity:.9')]))
    s+=s.tf(phone3(s,370,36,340,600,app,52),[(0,X(0,60,0,.5),None,0),(CR+1,X(0,60,0,.5),None,0),(CR+4,X(0,30,0,.92),None,0),(CR+4.1,X(0,30,0,.92),'B',.01),(CR+12,X(),None,1)],(540,340))
    sq6=[(0,X(110,70,0,.72)),(1,X(110,70,0,.72),'i'),(10,X(110,70,-.6,.84),'i'),(CR-4,X(110,70,-1,1),'i')]
    WHL=s.tf(s.fx('sh',sh),sq6+[(CR,X(110,70,-1,1))],(430,300)); s+=s.seen(WHL,0,CR,.1)
    hq=[(0,X(110,70,-1),None,0),(CR-.1,X(110,70,-1),None,0)]
    s+=s.tf(s.fx('sh',L6),hq+[(CR,X(110,70,-1),'I',1),(CR+7,X(50,80,-6),'i',1),(CR+15,X(-60,170,-13),None,0)],(430,300))
    s+=s.tf(s.fx('sh',R6),hq+[(CR,X(110,70,-1),'I',1),(CR+7,X(170,80,5),'i',1),(CR+15,X(280,170,12),None,0)],(430,300))
    s+=s.ltag(0,688,122,'On l’a construit',82,48,way='pop',right=885)
    return s.done('An Excel sheet grows bigger and bigger until it cracks in two; behind it, the app.')

def p_two_guests_one_door():
    s=Z('Kval'); s.night(654); F=s.f; HT=25
    s+=s.fx('gy',pa(crescent(120,120,54,146,102,48),F('y')))+''.join(s.g(pa(star8(x,y,r),'#E6EDF5'),s.an([(0,'opacity:.25'),(50,'opacity:1'),(100,'opacity:.25')],'',d)) for x,y,r,d in((250,80,8,1.3),(330,190,6,1.9),(800,120,8,1.6),(930,70,6,2.1),(1000,210,9,1.4),(70,260,6,1.7)))
    s+=f'<ellipse cx="540" cy="360" rx="470" ry="440" fill="{F("Lg")}"></ellipse>'+f'<ellipse cx="540" cy="660" rx="420" ry="46" fill="{F("Lw")}" opacity=".45"></ellipse>'
    s+=s.shake(door3(s,410,196,260,458,'a'),(HT,),(540,654),4,.5)+s.bob(rr(526,96,28,26,6,F('s'))+pa('M506,122H574L590,176H490Z',LIT)+s.fx('gy',f'<ellipse cx="540" cy="177" rx="50" ry="9" fill="{LIT2}"></ellipse>'),1.5,2.2,(540,96))
    def roll7(x,m,t,d): 
        g=s.cast(0,2,110,10,.7)+suit3(s,m,t); D0=X(d*620,0,0); f=s.tf(g,[(0,D0),(5,D0,'O'),(HT-6,X(d*40,0,d*3),'I'),(HT,X(-d*8,0,-d*4),'O'),(HT+4,X(d*20,0,d*5),'i'),(HT+8,X(d*12,0,-d*1.5),'i'),(HT+11,X(d*12,0))],(0,0))
        return T(x,654,f,0,1.12)
    s+=roll7(256,'c','Airbnb',-1)+roll7(824,'w','Booking',1)
    s+=s.seen(s.g(''.join(li(d,WH,11) for d in('M372,470l-34,-28','M366,520h-44','M708,470l34,-28','M714,520h44')),s.an([(0,'opacity:1'),(50,'opacity:.4'),(100,'opacity:1')],'',.4)),HT,HT+9)
    s+=tx(540,84,'23 h 40',56,'#121437',TITLE,800,'middle')
    s+=s.ltag(0,704,112,'La même nuit',78,42,way='pop',right=800)
    return s.done('At night, two suitcases, one from Airbnb and one from Booking, roll up to the same blue door and bump.')

def p_month_end():
    s=Z('Kmoi'); s.day(690,560,10,450,640); F=s.f; OUT=24
    pgm=rr(120,40,440,560,10,F('w'))+tx(160,120,'Novembre',68,K,TITLE,800)+tx(160,168,'Appart 3, 18 nuits',36,SO,UI,700)+li('M160,200H520','#BDCCD9',5)
    def ln7(y,a,b,t): return s.ap(tx(160,y,a,46,K,UI,700),t,(160,y),X(-30,0))+s.ap(tx(520,y,b,50,K,TITLE,800,'end'),t+1.4,(520,y-16),X(0,0,0,.4))
    pgm+=ln7(272,'Revenus','12 400',27)+ln7(346,'Frais','− 3 100',32)+s.draw('M160,384H520',36,3,K,6)+s.ap(tx(160,456,'Net pour lui',52,K,TITLE,800),38,(160,456),X(-30,0))
    pks=[(0,X(0,560)),(3,X(0,560),'l')]; 
    for j in range(6): t=3+j*3.5; pks+=[(t+.1 if j else 3.1,X(0,560-j*82),'m'),(t+2.6,X(0,560-(j+1)*82),'l')]
    pks+=[(OUT,X(0,68),'O'),(OUT+2,X(0,-6),'i'),(OUT+4,X())]
    s+=s.cast(340,700,360,18,.5)+s.fx('sh',pa('M50,560C50,536 64,524 88,524H592C616,524 630,536 630,560V690H50Z',F('kh')))+rr(92,548,496,26,13,'#06071A')
    s+=clip('Kmoi_xp',s.fx('sh',s.tf(pgm,pks)),rr(-40,-60,1200,622,0,'#000'))
    s+=pa('M50,574H630V672a24,24 0 0 1 -24,24H74a24,24 0 0 1 -24,-24Z',F('k'))+rr(50,574,580,6,3,'#98A8B8',' opacity=".7"')+s.g(ci(566,634,13,F('ba')),s.an([(0,'opacity:1'),(50,'opacity:.35'),(100,'opacity:1')],'',.5))+rr(100,622,150,24,12,'#2F395B')+rr(270,622,60,24,12,'#2F395B')
    cn=lambda x,y: f'<ellipse cx="{x}" cy="{y+20}" rx="62" ry="20" fill="{F("ad")}"></ellipse>'+rr(x-62,y,124,20,0,F('ah'))+f'<ellipse cx="{x}" cy="{y}" rx="62" ry="20" fill="#A0E4FF"></ellipse><ellipse cx="{x}" cy="{y}" rx="44" ry="13" fill="none" stroke="#FFFFFF" stroke-width="4" opacity=".8"></ellipse>'
    s+=s.cast(850,700,170,14,.45)
    for q,(x,n) in enumerate(((760,3),(890,5),(1000,2))):
        for j in range(n): s+=s.land(cn(x,662-j*24),26+q*3+j*2.2,0,-760,0,(x,662),d=4)
    s+=s.ltag(0,440,116,'9 300 MAD',74,47,way='right',right=1050)
    return s.done('A printer pushes out one page: income 12 400, costs 3 100, net 9 300 dirhams, while coins stack up.')

def p_keys_handed_over():
    s=Z('Kcon'); s.day(650,300,10,440,600); F=s.f; IN=33
    s+=s.fx('sh',rr(610,52,430,120,28,F('w')))+gloss(s,610,52,430,120,22,.5)
    for x,t in((700,(146,186)),(950,(128,164))): s+=s.shake(s.bob(s.fx('s2',T(x,254,key3(s,'kh',t),0,.92)),1.7,2.3,(x,212)),(IN+1,),(x,212),4,3)+s.fx('s2',li(f'M{x},150V200a17,17 0 0 0 34,0','#98A8B8',12))
    s+=s.cast(230,656,190,16,.5)+T(222,650,s.fx('sh',house3(s,1.6,'k','a'))+s.fx('gy',''.join(pa(archp(q,-176,48,62),LIT) for q in(-84,-24,36))),0,1.55)
    kp='M222,560C300,250 560,330 700,300C770,280 800,250 825,238'
    kq=[(0,X(222,560,0,.3)),(5,X(222,560,0,.3),'O')]+[(t,X(round(x),round(y),round(-30+i*5.5),round(.5+.055*i,2)),'l') for i,(t,x,y,_) in enumerate(follow(kp,9,20,9,_bz))]+[(IN,X(825,250,0,1),'O')]
    s+=s.tf(s.tf(s.fx('ga',key3(s,'ah')),[(0,'rotate(0deg)'),(IN,'rotate(0deg)','O'),(IN+3,'rotate(17deg)','i'),(IN+7,'rotate(-12deg)','i'),(IN+11,'rotate(7deg)','i'),(IN+15,'rotate(-3deg)','i'),(IN+19,'rotate(0deg)')],(0,-44)),kq)+s.fx('s2',li('M825,150V196a17,17 0 0 0 34,0','#98A8B8',12))
    s+=tx(222,712,'Le propriétaire',46,K,UI,800,'middle')+tx(825,128,'Ta conciergerie',48,K,UI,800,'middle')
    s+=s.ltag(0,590,140,'Confié',98,48,way='pop',right=1030)
    return s.done('A blue key leaves the owner’s house, hangs on the conciergerie’s hook and swings: entrusted.')

def p_looks_in():
    s=Z('Kvue'); s.day(690,40,20,440,600); F=s.f; VB=(130,190,250,220,180,292)
    eif=pa('M-6,-250H6L16,-120L58,0H34C28,-40 -28,-40 -34,0H-58L-16,-120Z',F('kh'))+rr(-32,-92,64,10,3,'#687A96')+rr(-20,-150,40,9,3,'#687A96')+li('M0,-250V-280','#3F4D71',6)
    isl=lambda x,y,r: s.cast(x+14,y+26,r,14,.45)+f'<ellipse cx="{x}" cy="{y+12}" rx="{r}" ry="26" fill="{F("wd")}"></ellipse><ellipse cx="{x}" cy="{y}" rx="{r}" ry="25" fill="{F("w")}"></ellipse>'
    s+=isl(124,300,96)+T(124,304,eif,0,.94)+tx(240,190,'Il vit',76,K,TITLE,800)+tx(240,270,'à Paris.',76,K,TITLE,800)
    s+=isl(150,574,128)+T(112,578,s.fx('s2',house3(s,1,'w','a'))+''.join(pa(archp(q,-170,42,56),F('a')) for q in(-76,-20,36)),0,.66)+palm3(s,226,582,.72)
    s+=tx(302,500,'Son appart',58,K,TITLE,800)+tx(302,566,'est à Agadir.',58,K,TITLE,800)
    pth='M124,344C220,372 300,350 300,386C300,420 180,396 150,424'; s+=pa(pth,'none',AC,8,' stroke-dasharray="2 20"')
    s+=s.tf(s.fx('ga',ci(0,0,14,F('ba'))),[(t,X(round(x),round(y)),'l') for t,x,y,_ in follow(pth,0,100,14)],None,1.7)
    br=tx(872,150,'Mon appart',50,K,TITLE,800,'middle')+tx(872,196,'Revenus du mois',34,SO,UI,700,'middle')+li('M716,560H1028','#BDCCD9',5)
    for i,h in enumerate(VB):
        x=720+i*52; hot=i==5; a=6+i*5; br+=s.tf(rr(x,560-h,40,h+10,8,F('ah' if hot else 'kh')),[(0,'scaleY(0)'),(a,'scaleY(0)','O'),(a+4,'scaleY(1.07)','i'),(a+7,'scaleY(1)')],(x+20,560))+tx(x+20,604,'jjason'[i],34,SO,UI,800,'middle')
    br+=rr(716,630,200,14,7,'#C6D3DF')
    s+=s.cast(872,702,200,16,.5)+phone3(s,672,40,400,656,br.replace('M716,560H1028','M716,562H1028'),54)
    s+=s.ltag(330,452,0,'',1,46) if 0 else ''
    s+=s.ltag(0,694,108,'Il voit tout',74,46,way='pop',right=600)
    return s.done('An owner lives in Paris, the flat is in Agadir; a phone shows the monthly income growing.')

def p_the_date_page():
    s=Z('Kdat'); s.day(690,560,20,440,620); F=s.f; TR=12
    def leaf7(n): return rr(60,190,430,440,24,F('w'))+tx(275,520,n,320,K,TITLE,800,'middle')
    c7=s.cast(275,702,230,16,.5)+s.fx('sh',rr(52,90,446,600,36,F('kh')))+rr(66,214,418,444,24,'#D8E2EC')+rr(63,204,424,440,24,'#E8EFF4')+leaf7('20')
    c7+=s.tf(s.fx('sh',leaf7('19')),[(0,X()),(TR-3,X(),'I'),(TR,X(0,-6,-3),'I'),(TR+4,X(-40,60,14),'I'),(TR+13,X(-560,820,70))],(275,200))
    c7+=pa('M52,126a36,36 0 0 1 36,-36H462a36,36 0 0 1 36,36V206H52Z',F('a'))+rr(60,96,430,46,22,F('gl'),' opacity=".5"')+tx(275,184,'Novembre',58,ON,TITLE,800,'middle')+''.join(rr(x,48,22,66,11,F('s')) for x in(136,392))
    s+=s.shake(c7,(TR,),(275,690),4,.8)
    s+=s.ap(s.fx('sh',rr(544,110,496,360,34,F('w')))+gloss(s,544,110,496,360,28,.4)+tx(584,184,'Le site ne permet plus :',38,SO,UI,800),17,(560,290),X(80,0,0,.8))
    for i,(t,y,a) in enumerate((('Demander la CIN',274,22),('Imposer un contrat',382,28))):
        w=round(tw(t,44)); s+=s.ap(tx(588,y,t,44,K,TITLE,800),a,(588,y),X(-30,0),d=3)+s.draw(f'M576,{y-12}C{620+w//3},{y-24} {600+w*2//3},{y-6} {606+w},{y-20}',a+9,4,AL,13)
    s+=s.ltag(0,592,128,'20 novembre',80,48,way='right',right=1046)
    return s.done('A page tears off the calendar and shows 20 November; two lines get crossed out: asking for the ID card and imposing a contract.')

def p_three_papers():
    s=Z('Kpie'); s.day(0,540,10,470,640); F=s.f
    ctr=rr(-170,-230,340,460,16,F('w'))+gloss(s,-170,-230,340,460,12,.3)+tx(-134,-160,'Contrat',56,K,TITLE,800)+''.join(rr(-134,y,w,14,7,'#C6D3DF') for y,w in((-124,240),(-92,200),(-60,250),(-28,170),(4,230)))+li('M-134,160H60','#98A8B8',4)+li('M-120,146c24,-66 44,-58 36,-12c26,-40 44,-34 40,-4c22,-28 44,-18 76,-28',AC,9)
    sfs=pa('M-140,-230h280v460h-280Z','#E8EFF4')+T(0,-10,bust3(s,'k')+head3(s,'open','smile'),0,.78)
    sfs+=''.join(li(d,AC,10) for d in('M-104,-150V-184H-70','M104,-150V-184H70','M-104,110V144H-70','M104,110V144H70'))+s.g(rr(-116,-6,232,8,4,AC)+rr(-116,-60,232,54,0,F('La'),' opacity=".5"'),s.an([(0,'transform:translateY(-150px);animation-timing-function:ease-in-out'),(50,'transform:translateY(120px);animation-timing-function:ease-in-out'),(100,'transform:translateY(-150px)')],'',1.5))
    cin=rr(-210,-130,420,260,28,F('a'))+gloss(s,-210,-130,420,260,22,.4)+s.fx('s2',rr(-180,-70,130,160,16,F('w')))+clip('Kpie_xh',T(-115,24,bust3(s,'k')+head3(s,'open','smile'),0,.46),rr(-180,-70,130,160,16,'#000'))+tx(-180,-86,'CIN',44,ON,TITLE,800)+rr(-20,-60,190,18,9,WH)+rr(-20,-20,150,14,7,'#D1F1FE')+rr(-20,12,170,14,7,'#D1F1FE')+rr(-20,60,110,26,8,F('s'))
    s+=s.cast(540,640,330,22,.4)
    s+=T(806,330,s.land(phone3(s,-140,-230,280,460,sfs,40),5.5,760,-120,40,(0,0),d=7),9)+T(486,318,s.land(s.fx('sh',ctr),17,-60,-780,-24,(0,0),d=6),-3)+T(388,452,s.land(s.fx('sh',cin),27,-820,140,-40,(0,0),d=6),-7)
    clp=li('M0,60V-60a30,30 0 0 1 60,0V84a46,46 0 0 1 -92,0V-40',F('s'),15)+li('M0,60V-60a30,30 0 0 1 60,0V84a46,46 0 0 1 -92,0V-40',WH,4,' opacity=".8"')
    s+=s.tf(T(640,108,s.fx('s2',clp),14),[(0,X(0,-420)),(34,X(0,-420),'I'),(39,X(0,12),'O'),(42,X())])
    s+=s.ltag(0,690,118,'C’est bien lui',80,46,way='pop',right=800)
    return s.done('A selfie, a signed contract and an ID card land on each other and a metal clip slides on: it is really him.')

def p_the_exception():
    s=Z('Kbar'); s.open=True; s.words='w'; s.sky(); F=s.f; UP=42; s+=rr(-260,640,1600,1300,0,F('c'))+rr(-260,640,1600,7,0,WH)+s.g(''.join(rr(x,706,120,12,6,WH,' opacity=".85"') for x in range(-320,1420,220)),'')
    s+=s.ap(s.fx('sh',rr(50,60,480,164,30,F('w')))+gloss(s,50,60,480,164,24,.5)+tx(86,130,'CIN et contrat',56,K,TITLE,800)+tx(86,190,'interdits par le site',42,AL,UI,800),2,(290,140))
    dc=T(0,0,s.fx('sh',rr(-150,-236,190,236,12,F('w')))+tx(-128,-184,'Contrat',42,K,TITLE,800)+''.join(rr(-128,y,w,11,5,'#C6D3DF') for y,w in((-160,130),(-134,104),(-108,136),(-82,90)))+li('M-126,-34c16,-34 28,-30 24,-6c16,-20 28,-16 26,-2c14,-14 26,-10 44,-14',AC,7)+s.fx('sh',rr(-30,-124,176,124,18,F('a')))+tx(58,-44,'CIN',58,ON,TITLE,800,'middle')+gloss(s,-30,-124,176,124,14,.4))
    s+=s.tf(s.squash(dc,(15,24,33),(0,0),.05),[(0,X(-300,676)),(6,X(-300,676),'I'),(15,X(420,676,5),'O'),(18,X(330,676),'I'),(24,X(420,676,5),'O'),(27,X(330,676),'I'),(33,X(420,676,5),'O'),(36,X(330,676)),(UP+7,X(330,676),'m'),(UP+16,X(610,676))],(0,0))
    st7=''.join(pa(f'M{-520+i*88},-21h44l-22,42h-44Z',AC) for i in range(1,7)); arm7=clip('Kbar_xa',rr(-510,-21,560,42,21,F('w'))+st7+rr(-510,-19,560,14,7,WH,' opacity=".55"'),rr(-510,-21,560,42,21,'#000'))
    s+=s.cast(880,682,100,12,.6)
    s+=s.tf(s.fx('sh',arm7)+ci(-480,0,13,F('r')),[(0,X(880,520)),(14.6,X(880,520),'O'),(16,X(880,520,1.6),'B'),(19,X(880,520)),(23.6,X(880,520),'O'),(25,X(880,520,1.6),'B'),(28,X(880,520)),(32.6,X(880,520),'O'),(34,X(880,520,1.6),'B'),(37,X(880,520)),(UP,X(880,520),'m'),(UP+8,X(880,520,76),'i'),(UP+11,X(880,520,71),'i'),(UP+14,X(880,520,73))])
    s+=s.fx('sh',rr(826,450,108,230,26,F('kh')))+rr(812,664,136,24,10,F('kd'))+ci(880,520,34,F('s'))+ci(880,520,14,F('bk'))+s.fx('gw',ci(880,606,20,F('r')))+s.seen(s.fx('ga',ci(880,606,21,F('ba'))),UP)
    s+=s.ltag(84,352,136,'C’est la loi',94,37)
    return s.done('A barrier stops the contract and the ID card three times; the tag It is the law drops and the barrier lifts.')

def p_before_and_after():
    s=Z('Kava'); s.day(650,620,30,360,480); F=s.f; W0_,W1=12,34
    def room7(ok):
        g=s.cast(400,706,390,18,.5)+s.fx('sh',rr(70,210,660,330,44,F('kh')))+rr(96,236,608,120,30,F('kd'))+''.join(ci(180+i*110,296,8,F('bw')) for i in range(5))
        g+=rr(50,560,700,130,24,F('c'))+rr(80,680,26,40,8,F('kd'))+rr(694,680,26,40,8,F('kd'))
        if ok: g+=s.fx('s2',rr(130,392,240,120,44,F('w')))+s.fx('s2',rr(430,392,240,120,44,F('w')))+pa('M50,600V540C50,510 70,496 100,496H700C730,496 750,510 750,540V600Z',F('a'))+pa('M50,560V540C50,510 70,496 100,496H700C730,496 750,510 750,540V560Z',F('w'))+spec('M110,586H690',7,.4)
        else: g+=s.fx('s2',T(230,470,rr(-120,-56,240,112,44,F('w')),-24))+s.fx('s2',T(610,540,rr(-120,-56,240,112,44,F('wd')),38))+pa('M50,600C60,520 130,560 190,520C260,470 300,560 380,530C450,500 480,580 560,540C640,510 700,570 750,520V640C690,690 620,620 540,660C460,700 380,630 300,664C200,700 120,640 50,660Z',F('a'))+li('M200,540C240,580 250,610 240,650M400,550C440,590 440,610 430,640M600,560C620,590 620,610 610,640','#1C77A7',7,' opacity=".5"')
        tb=rr(800,540,210,150,18,F('kh'))+rr(820,606,170,8,4,'#687A96')+ci(905,640,9,F('bw')); lp=rr(894,452,20,90,8,F('s'))+pa('M850,450L880,340H930L960,450Z',F('c'))
        if ok: g+=tb+lp+s.fx('gy',pa('M850,450L880,340H930L960,450Z',F('y'))+f'<ellipse cx="905" cy="452" rx="54" ry="8" fill="{LIT2}"></ellipse>')
        else: g+=tb+T(930,540,T(-905,-540,lp),64)+T(820,716,rr(-70,-22,90,40,16,F('wd')),-14)+T(960,726,pa('M-26,-60H26L18,0H-18Z',F('wh')),78)+pa('M780,740c30,-30 70,-30 90,0Z',F('c'))
        return g
    BX=rr(0,0,1080,768,0,'none') # both rooms are cut on the same line, so the wall behind them stays the frame's own
    s+=s.seen(s.g(BX+room7(0),s.an([(0,'clip-path:inset(-10% -4% -10% 3.6%)'),(W0_,'clip-path:inset(-10% -4% -10% 3.6%);animation-timing-function:'+MOVE),(W1,'clip-path:inset(-10% -4% -10% 108.2%)'),(100,'clip-path:inset(-10% -4% -10% 108.2%)')])),0,W1+1)
    cln=BX+room7(1)
    s+=s.g(cln,s.an([(0,'clip-path:inset(-10% 96.4% -10% 0)'),(W0_,'clip-path:inset(-10% 96.4% -10% 0);animation-timing-function:'+MOVE),(W1,'clip-path:inset(-10% -8.2% -10% 0)'),(100,'clip-path:inset(-10% -8.2% -10% 0)')]))
    s+=s.tf(rr(24,-60,30,900,15,F('wh'))+s.fx('gw',rr(34,-60,10,900,5,WH)),[(0,X(-60)),(W0_-2,X(-60)),(W0_,X(0),'m'),(W1,X(1130)),(100,X(1130))])
    s+=s.seen(plate(s,50,44,210,88,'Avant',52,'k',sh='sh'),0,W1-8)+s.ap(plate(s,50,44,210,88,'Après',52,'a',sh='sh'),W1-7,(155,88))
    s+=s.ap(''.join(li(d,WH,13) for d in('M330,110V60H380','M1030,110V60H980')) if 0 else ''.join(li(d,K,12) for d in('M28,226V166H88','M1052,226V166H992','M28,690V740H88','M1052,690V740H992')),W1+3,(540,450),X(0,0,0,1.2))
    s+=s.g(rr(-60,-60,1200,900,0,WH),s.an([(0,'opacity:0'),(44,'opacity:0'),(44.6,'opacity:1;animation-timing-function:ease-out'),(50,'opacity:0'),(100,'opacity:0')],'opacity: 0'))
    s+=s.ltag(0,100,120,'Photo à 14 h 32',74,48,right=1040)
    return s.done('A bar of light crosses an untidy bedroom and leaves it clean, then the camera flashes and stamps the time.')

def p_the_round():
    s=Z('Ktou'); s.day(0,520,10,470,640); F=s.f; TA=(5,17,29); YS=(98,254,410)
    s+=s.fx('sh',rr(106,60,32,600,16,F('kh')))+s.g(rr(112,90,20,520,10,AC),s.an([(0,'transform:scaleY(0)'),(TA[0],'transform:scaleY(0);animation-timing-function:ease-in-out'),(TA[1],'transform:scaleY(.3);animation-timing-function:ease-in-out'),(TA[2],'transform:scaleY(.6);animation-timing-function:ease-in-out'),(42,'transform:none'),(100,'transform:none')]),(122,90))
    ib=[pa('M-30,-14H30V34H-30Z',ON)+li('M-14,-14V-32H14V-14',ON,8),ico('broom',0,0,.86,ON),pa('M-36,-18H-18L-10,-32H10L18,-18H36V28H-36Z',ON)+ci(0,4,15,AC)+ci(0,4,7,ON)]
    for i,(t,h) in enumerate((('Check-out','11 h 00'),('Ménage envoyé','11 h 01'),('Photo reçue','13 h 40'))):
        y=YS[i]; a=TA[i]; s+=s.land(s.fx('sh',rr(222,y-58,800,120,36,F('w')))+gloss(s,222,y-58,800,120,28,.5)+tx(268,y+20,t,58,K,TITLE,800)+tx(980,y+18,h,48,SO,UI,800,'end'),a+3,940,0,0,d=6)
        s+=ci(122,y,60,F('wd'))+s.ap(s.fx('s2',ci(122,y,64,F('ba')))+T(122,y,ib[i])+spec(f'M78,{y-20}A48,48 0 0 1 108,{y-46}',6,.6),a,(122,y))
    s+=ci(122,592,64,F('wd'))+s.ap(s.fx('ga',ci(122,592,72,F('ba')))+tick(122,594,1.9,ON,14),42,(122,592))
    s+=s.ltag(230,592,150,'Prêt pour 15 h',94,45,way='right')
    return s.done('Check-out at 11, cleaning sent a minute later, photo received, then ready for 3 pm.')

def p_nine_groups():
    s=Z('Kgrp'); s.day(0,560,10,450,640); F=s.f; GO=20
    cb=s.cast(540,712,300,18,.5)+s.fx('sh',rr(230,56,620,640,36,F('a')))+gloss(s,230,56,620,640,30,.25)+s.fx('s2',rr(262,110,556,560,16,F('w')))+tx(306,208,'Ménages du jour',60,K,TITLE,800)+li('M306,238H774','#BDCCD9',5)
    for i,(t,h) in enumerate((('Appart 3','11 h'),('Appart 7','12 h'),('Appart 1','14 h'),('Appart 9','16 h'))):
        y=306+i*88; cb+=s.ap(chk(s,336,y-16,.95),38+i*2.7,(336,y-16),d=4)+s.ap(tx(390,y,t,50,K,UI,800)+tx(774,y,h,48,SO,UI,800,'end'),36.5+i*2.7,(390,y),X(-40,0),d=3)
    cb+=s.fx('s2',rr(430,26,220,72,20,F('s')))+rr(480,8,120,44,16,F('s'))+ci(540,34,12,F('bk'))
    s+=s.tf(cb,[(0,X(0,900)),(GO-5,X(0,900),'O'),(GO+3,X(0,-16),'i'),(GO+6,X())]+[(GO+18,X())],(540,700))
    for i in range(9):
        c,r=i%3,i//3; x=200+c*340; y=140+r*236; n=(6,12,3,9,21,4,8,15,6)[i]
        g=s.fx('sh',rr(-140,-92,280,184,34,F('w')))+gloss(s,-140,-92,280,184,28,.5)+T(-62,-18,bubble(-46,-36,92,66,AC,'l',18)+rr(-28,-16,56,8,4,WH)+rr(-28,2,34,8,4,WH))+tx(0,66,f'Appart {i+1}',44,K,UI,800,'middle')+s.fx('s2',ci(104,-64,40,F('r')))+tx(104,-48,str(n),44,WH,TITLE,800,'middle')
        g=s.g(g,s.an([(0,'transform:rotate(-1.6deg)'),(50,'transform:translateY(-4px) rotate(1.2deg)'),(100,'transform:rotate(-1.6deg)')],'',.8+i%4*.12))
        a=GO+3+i*1.15; s+=s.tf(g,[(0,X(x,y),None,1),(a,X(x,y),'I',1),(a+5,X(540,380,(-1)**i*40,.16),None,1),(a+5.1,X(540,380,0,.1),None,0)])
    s+=s.ltag(0,694,116,'1 seule liste',80,50,way='pop',right=800)
    return s.done('Nine WhatsApp groups with unread messages shake, then get pulled into one list of today’s cleanings.')

PICS = {'desk-bell': p_desk_bell, 'many-hats': p_many_hats, 'runway': p_runway, '3-12-am': p_3_12_am, 'the-tenth': p_the_tenth, 'tea-first': p_tea_first, 'one-app': p_one_app, 'sketch-to-app': p_sketch_to_app, 'wrong-keys': p_wrong_keys, 'iceberg': p_iceberg, 'while-you-sleep': p_while_you_sleep, 'all-over-morocco': p_all_over_morocco, 'ring-the-doorbell': p_ring_the_doorbell, 'the-road': p_the_road, 'on-stage': p_on_stage, 'two-doors': p_two_doors, 'one-thank-you': p_one_thank_you, 'rollercoaster': p_rollercoaster, 'a-client-leaves': p_a_client_leaves, 'the-corridor': p_the_corridor, 'the-discount': p_the_discount, 'rewind': p_rewind, 'all-in-your-head': p_all_in_your_head, 'welcome-kit': p_welcome_kit, 'price-by-night': p_price_by_night, 'office-on-wheels': p_office_on_wheels, 'day-off': p_day_off, 'two-batteries': p_two_batteries, 'one-message': p_one_message, 'guest-review': p_guest_review, 'air-con': p_air_con, 'welcome-book': p_welcome_book, 'three-homes': p_three_homes, '70-30': p_70_30, 'four-doors': p_four_doors, 'nine-posts': p_nine_posts, 'double-booking': p_double_booking, 'one-calendar': p_one_calendar, 'who-is-free': p_who_is_free, 'cold-call': p_cold_call, 'twenty-no': p_twenty_no, 'three-contracts': p_three_contracts, 'the-city-grows': p_the_city_grows, 'the-excel-file': p_the_excel_file, 'two-guests-one-door': p_two_guests_one_door, 'month-end': p_month_end, 'keys-handed-over': p_keys_handed_over, 'looks-in': p_looks_in, 'the-date-page': p_the_date_page, 'three-papers': p_three_papers, 'the-exception': p_the_exception, 'before-and-after': p_before_and_after, 'the-round': p_the_round, 'nine-groups': p_nine_groups}
