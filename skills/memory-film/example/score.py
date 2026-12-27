import json; from sound import *; import sound as S
S.SCALE.update({'G':6/5,'G*':12/5,'g':.6,'N':16/9,'n':8/9})            # kafi: the soft third and seventh, for a summer night
m=Mix(json.load(open('timeline.json'))); m.BASE=196.; o,rm,up,al,bh,fo,en=m.start; D=m.dur
PW=m.cue('power'); ON=m.cue('back')
# the air of each place, overlapping at every join
m.room('room',-1,up+.6,.8); m.room('night',rm-.5,PW+.2,.25); m.room('night',PW-.5,al+.7,1.); m.room('night',al-.4,bh+.7,.45); m.room('room',al-.5,bh+.5,.8); m.room('night',bh-.4,fo+.7,1.1); m.room('night',fo-.4,fo+4.6,.4); m.room('street',fo+3.6,D+1,1.3)
# the fan itself: the narrator's own voice under everything, and the hole it leaves
t=np.arange(m.n)/SR; turn=np.where(t<PW,np.clip(t/1.2,0,1),np.exp(-(t-PW)*1.15)); turn=np.where((t>ON),np.clip((t-ON)*.45,0,1),turn*(t<al)); turn=np.where((t>fo+4.2)&(t<en),turn*np.maximum(.25,1-(t-fo-4.2)*2),turn); turn=np.where(t>=en,np.clip(.25+(t-en),0,1),turn); m.fx(fanhum(turn),0,.085,0,w=.05)
m.fx(click(),PW-.03,.5); m.fx(powerdown(),PW,.24); m.fx(dog(3),PW+3.0,.05,-.7,OPEN,.6)
for i,p in enumerate(('m0','m1','m2','m3')):                                # children: a cheer when the light goes, then laughter upstairs
    y=load(f'v/{p}.wav',rate=1.16+.05*i); m.fx(lp(y/np.abs(y).max(),2600),PW+.42+.11*i,.05,(-.5,.4,-.2,.6)[i],ROOM,.35) if i in(0,2) else None
m.fx(steps(13,.29),up-.3,.13,.2,OPEN,.3); m.fx(steps(11,.36),up+.1,.10,-.3,OPEN,.3)
m.fx(swell(muffled([f'v/m{i}.wav' for i in range(4)],5.8),.8,1.2),al+.3,.13,.1,ROOM,.5)
for i in range(11): m.fx(swell(bp(nz(.42),250,1500),.18,.2),bh+.35+i*(math.pi/3.1),.07,.35,OPEN,.2)      # the palm leaf
m.fx(click(),ON-.02,.42); m.fx(crow(3),fo+4.9,.10,.45,OPEN,.5); m.fx(koel(2),fo+7.3,.07,-.6,OPEN,.6); m.fx(crow(2),en+1.4,.05,.6,OPEN,.6)
# the tune: warm and busy downstairs, one flute upstairs, almost nothing for the empty room
b=.40; m.play(drone(98,8.4),0,.07); m.tune(.5,'S _ G M P _ M G | R _ G R S _ _ _',b*.9,.12)
m.tune(rm+.6,'P M G R | S _ G M | P _ N P | M G R S',b,.10); m.tune(rm+.6,'s _ _ _ | p _ _ _ | s _ _ _ | p _ _ _',b,.08,pan=.2)
m.play(drone(98,al-up+.8),up-.3,.06); m.tune(up+.2,'S _ R G | M _ P _ | N _ P _ | M G R _ | S _ _ _',b,.15,'flute',pan=.2); m.tune(up+.2,'s _ p _ | S _ p _ | s _ p _ | n _ p _ | s _',b,.075)
m.play(pad((196,294,235),7.2),al-.2,.05); m.tune(al+4.2,'P _ _ _ G _',.5,.09)
m.play(drone(98,8.6),bh-.4,.06); m.tune(bh+3.7,'G _ M P _ M | G _ R _ S _ _',.46,.15,'flute',pan=-.1); m.tune(bh+.4,'s _ _ G _ _ P _ _ G _ _ s _ _ G',.46,.07)
m.tune(ON+.35,'S G M P N S*',.13,.11); m.play(drone(98,D-ON),ON+.1,.06); m.tune(fo+4.3,'P _ M _ | G _ _ _ | R _ G _ | S _ _ _ | _ _',.44,.13,'flute',pan=.1); m.tune(fo+4.3,'s _ _ _ p _ _ _ n _ _ _ s _ _ _',.44,.08)
m.tune(en+.5,'S G P N P _ | S* _ _',.24,.11); m.play(pad((196,235,294,392),4.6),en+.2,.05)
m.finish('sound.wav')
