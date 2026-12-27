"""The Fan That Stayed Behind. An invented memory, made to try the kit out."""
import math
from film import *; from places import *; from cast import sitting, standing, asleep, fromback, pose, dark, el, spl
V=lambda k: f'v/{k}.wav'
NIGHTLIGHT=((.34,.38,.58),[(230,250,560,.55,'#a9bcff')])
def lamp(u):                                                # the tube light: 1 on, 0 gone
    return (lr(.34,1,u),lr(.38,1,u),lr(.58,1,u)),([(230,250,560,.55*(1-u),'#a9bcff')] if u<1 else [])
class Open(Card):
    dur=4.4; fresh=True; title=('The Fan That Stayed Behind','a summer night, told from the ceiling')
    def art(s,t):
        b=''.join(f'<path d="M{x},0 L{x-40},150 h86 L{x+30},0z" fill="#a9825a"/><path d="M{x},0 L{x-40},150" stroke="#6b4a2e" stroke-width="5"/>' for x in(150,480,810,1140))
        return DEF2+'<rect width="1200" height="675" fill="#efe0bb"/><rect width="1200" height="150" fill="#d8c08e"/>'+b+'<rect y="146" width="1200" height="12" fill="#8a6a44"/><g transform="translate(0,104)">'+fan_at(t*5.2,.8,600,2.0)+'</g>',(0,0,1200,675)
class Room(Scene):
    PW=8.05; cues={'power':PW}; dur=11.0; note=('ఉక్కపోత','Nine o’clock','May 1983','the whole house, under one fan','te')
    shots=[(0,(480,170,2.2),(480,190,2.0),''),(1.9,(600,520,1.22),(600,480,1.12),'d'),(8.3,(600,460,1.10),(600,430,1.12),'c')]
    lines=[Line(1.3,'In summer, I was the most loved thing in the house.',V(1)),Line(6.15,'Then, at nine, the power went.',V(2)),Line(8.95,'The power’s gone!',None,1.5,own='కరెంటు పోయింది!')]
    def turn(s,t): d=max(0,t-s.PW); return 13*min(t,s.PW)+13*(1-math.exp(-d*1.1))/1.1,(1 if d==0 else math.exp(-d*1.6))
    def back(s,t): a,b=s.turn(t); u=1. if t<s.PW else .0; return room('night',(8,59) if t<4 else (9,0),('MAY','18'),fan=False,blackout=t>=s.PW)+tubelight(u)+MAT+fan_at(a,b)
    def people(s,t):
        g=ss(s.PW+.15,s.PW+.45,t); h=lambda a:lr(a,.0,g); up=lr(.9,.8,g)
        o=sitting('mother',520,560,.86,'back',floor=False,smile=h(1.4),up=.8*(1-g),look=lr(0,1.2,g),tilt=4*math.sin(t*.7))+sitting('father',640,560,.9,'thigh',floor=False,smile=h(.8),up=up,look=0)+sitting('grandmother',760,560,.84,'lap',floor=False,smile=1.2,up=.3*(1-g),look=lr(-.4,-1.2,g))
        k=g*(1-ss(s.PW+2.6,s.PW+3.1,t))
        return o+sitting('boy',400,790,1.06,'back',smile=lr(1.8,2.,g),up=up,arms=k)+sitting('girl',590,800,1.,'lap',smile=lr(1.3,2.,g),up=up,arms=k*.9,tilt=5*math.sin(t*.9))+sitting('cousin',770,790,.98,'knees',smile=lr(.9,2,g),up=up,arms=k*.95)
    def light(s,t): fl=1. if t<s.PW else .0; return lamp(fl)
def roll(x,y,a=0,c='#3a6e5c'): return f'<g transform="translate({x:.1f},{y:.1f}) rotate({a})"><rect x="-78" y="-17" width="156" height="34" rx="16" fill="{c}"/><path d="M-60,-17 v34 M-48,-17 v34 M48,-17 v34 M60,-17 v34" stroke="#d9b75a" stroke-width="4"/><ellipse cx="78" cy="0" rx="9" ry="17" fill="#2f5a4b"/><path d="M78,-10 q7,10 0,20 q-5,-8 0,-14" stroke="#d9b75a" stroke-width="2.6" fill="none"/></g>'
def pillow(x,y,a=0): return f'<g transform="translate({x:.1f},{y:.1f}) rotate({a})"><path d="{spl([(-34,14),(-38,-10),(-20,-17),(20,-17),(38,-10),(34,14),(0,19)],1)}" fill="#f3ead6"/><path d="M-22,8 q18,-9 40,0" stroke="#b9a98a" stroke-width="2.4" fill="none"/></g>'
class Up(Scene):
    dur=8.0; note=('మేడ','The roof','a little later','mats, pillows, one lantern','te')
    shots=[(0,(560,560,1.18),(660,560,1.22),''),(3.9,(640,640,1.65),(640,630,1.80),'d')]
    lines=[Line(.9,'They took the mats, the pillows, and the stories.',V(3))]
    def view(s,i,t):
        b=terrace(t); L=((.96,.96,1.),[(640,760,330,.35,'#ffc873')])
        if i==0:
            p=''; W=lambda a,b_,d: lr(a,b_,min(1,max(0,t+.6)/d)); go=lambda n,x,y,k,**q: standing(n,x,y,k,**q)
            x=W(-140,215,4.4); p+=go('mother',x,738,.92,smile=1,look=1.3,rh=(44,-150))+lantern(x+47,738-60,.8,t)
            x=W(300,800,4.4); p+=go('father',x,742,.98,smile=.6,look=1.5,rh=(58,-318),lh=(-50,-318))+roll(x+4,742-341*.98,-3)
            x=W(40,400,4.4); p+=go('grandmother',x,750,.86,smile=.8,look=1.4)
            x=W(330,1010,4.0); p+=go('girl',x,800,.92,smile=1.8,look=1.2,rh=(26,-176),lh=(-20,-176))+pillow(x+2,800-176*.92,8)
            x=W(-180,370,4.4); p+=go('cousin',x,846,.95,smile=1.6,look=1.3)
            x=W(60,590,4.4); p+=go('boy',x,828,1.0,smile=2,look=1.4,rh=(26,-196),lh=(-18,-196))+pillow(x+3,828-198,-8); return b,p,'',L
        a=.5+.5*math.sin(t*2.3); p=mat(300,860,700,130)+sitting('grandmother',640,730,1.06,'lap',smile=1.2,look=.8*math.sin(t*1.1),talk=1.2+1.1*math.sin(t*9),hands=[(640-96-14*a,730-150-40*a),(640+96+14*a,730-150-40*(1-a))],tilt=4*math.sin(t*1.7))
        for n,x,y,k,q in(('girl',450,800,.98,1.5),('boy',560,838,1.02,.7),('cousin',760,836,.98,-.9),('mother',884,774,1.0,-1.6)): p+=sitting(n,x,y,k,{'girl':'chin','boy':'knees','cousin':'lap','mother':'back'}[n],smile=1.2,look=q,up=.7,tilt=3*math.sin(t+x))
        return b,p,lantern(980,846,1.15,t),((.92,.93,1.),[(800,800,520,.5,'#ffc873')])
class Alone(Scene):
    dur=6.6; note=('','Downstairs','the same night','nobody left to cool')
    shots=[(0,(620,560,1.18),(600,470,1.12),''),(3.3,(520,240,1.7),(490,190,2.05),'d')]
    lines=[Line(.9,'I heard them through the ceiling, laughing.',V(4))]
    def back(s,t):
        lz=lr(690,676,ss(1.2,1.5,t)); a=3*math.sin(t*6)*(1.2<t<1.5)
        lizard=f'<g transform="translate({lz:.1f},{270-26*ss(1.2,1.5,t):.1f}) rotate({-24+a:.1f}) scale(.9)"><path d="M0,0 q-8,-14 0,-26 q8,12 0,26z M0,0 q3,22 -8,38" fill="#b9a27a" stroke="#8f7a55" stroke-width="4"/><path d="M-3,-14 l-11,-7 M3,-14 l11,-7 M-3,-3 l-11,6 M3,-3 l11,6" stroke="#8f7a55" stroke-width="3.4"/></g>'
        return room('night',(21,40),('MAY','18'),fan=False,blackout=True)+slipper(700,820,1.5,'#8c2f2a',18)+fan_at(.6+.05*math.sin(t*.9),0)+lizard
    def people(s,t): return pillow(420,790,-12)
    def light(s,t): return NIGHTLIGHT
def sleepers(t,r=0.):
    p=mat(110,850,570,190)+mat(560,866,560,130,'#8c4a3a')
    p+=asleep('father',252,682,1.03,'#cfd6cf')+asleep('mother',236,742,1.,'#c9a9b8')+asleep('cousin',700,756,1.02,'#b9c7a4',restless=.3)+asleep('girl',214,806,1.04,'#d29a86')
    return p
def fanning(t): return 16*math.sin(t*3.1)
class ByHand(Scene):
    dur=7.4; note=('విసనకర్ర','By hand','past midnight','palm leaf, one speed','te')
    shots=[(0,(600,600,1.16),(640,610,1.22),''),(3.6,(840,650,2.0),(850,645,2.15),'d')]
    lines=[Line(1.2,'Grandmother did my job, by hand.',V(5))]
    def back(s,t): return terrace(t,moon=(560,120))
    def people(s,t):
        a=fanning(t); hx,hy=856+a*.9,640-abs(a)*.3
        return sleepers(t)+sitting('grandmother',930,800,1.12,'side',smile=.8,look=-.8,up=-.7,hands=[(hx,hy+44),(968,762)],tilt=-4+1.5*math.sin(t*.6),blink=ss(.92,1,math.sin(t*.8)))+handfan(hx-6,hy+22,-38+a*1.3,1.15)+asleep('boy',650,846,1.12,'#e0c48a',smile=.9)
    def light(s,t): return ((.95,.96,1.),[(560,160,520,.18,'#cfd8ff')])
class Four(Scene):
    ON=.75; cues={'back':ON,'dawn':4.15}; dur=9.6; note=('','Four o’clock','May 19','the power, right on time')
    shots=[(0,(500,260,1.55),(520,300,1.42),''),(2.0,(600,470,1.12),(600,480,1.08),'d'),(4.15,(620,560,1.12),(610,520,1.06),'d')]
    lines=[Line(1.35,'At four o’clock, I came back.',V(6)),Line(5.0,'Nobody came down.',V(7))]
    def view(s,i,t):
        if i==2:
            p=sleepers(t)+asleep('boy',650,846,1.12,'#e0c48a',smile=.9)+sitting('grandmother',930,800,1.12,'side',smile=.5,up=-1,blink=1,tilt=-13+1.2*math.sin(t*1.3),hands=[(884,752),(968,762)])+handfan(858,800,-74,1.1)
            return terrace(t,'dawn')+crow(520,452,.62,7*max(0,math.sin(t*2.6))),p,'',((1.,.97,.95),[(860,430,520,.25,'#ffd9a0')])
        d=max(0,t-s.ON); f=(.0 if t<s.ON else .35 if t<s.ON+.09 else .05 if t<s.ON+.2 else 1.); a=.6+13*(d-(1-math.exp(-d*.9))/.9)
        return room('night',(4,0),('MAY','18'),fan=False,blackout=t<s.ON)+tubelight(f)+slipper(700,820,1.5,'#8c2f2a',18)+fan_at(a,min(1,d*.45)),pillow(420,790,-12),'',lamp(f)
class End(Open):
    dur=5.0; fresh=False; at=(.5,.9); size=84; title=('The Fan That Stayed Behind','an invented memory, drawn and scored in code')
film=Film([Open(),Room(),Up(),Alone(),ByHand(),Four(),End()],'tall' if 'tall' in __file__ else 'wide')   # save a copy as story_tall.py for the vertical version
if __name__=='__main__': main(film)
