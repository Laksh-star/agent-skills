"""The places: a 1200x900 world each, drawn as SVG. room() is the house, terrace() the roof, lane() the street (3200 wide).
Put people in with cast.py. Nothing here names a real family, brand or person."""
import math,random,re
import cast as CA
from cast import spl,line,el,tube,dark,light,ss,lr,cl
def back(a,b,t):
    """ease that overshoots a little: for things that spring open"""
    u=cl((t-a)/(b-a),0,1); return 1+2.7*(u-1)**3+1.7*(u-1)**2
R0=random.Random(12)
PATCH=''.join(f'<ellipse cx="{R0.uniform(0,1200):.0f}" cy="{R0.uniform(70,420):.0f}" rx="{R0.uniform(40,130):.0f}" ry="{R0.uniform(16,46):.0f}" fill="url(#pt{i%2})"/>' for i in range(16))
DEF2='''<defs><radialGradient id="pt0"><stop offset="0" stop-color="#fff6dc" stop-opacity=".34"/><stop offset="1" stop-color="#fff6dc" stop-opacity="0"/></radialGradient><radialGradient id="pt1"><stop offset="0" stop-color="#8a6a44" stop-opacity=".20"/><stop offset="1" stop-color="#8a6a44" stop-opacity="0"/></radialGradient>
<linearGradient id="cone" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ffe9b0" stop-opacity=".62"/><stop offset="1" stop-color="#ffe2a0" stop-opacity=".10"/></linearGradient><radialGradient id="lg"><stop offset="0" stop-color="#ffdf96" stop-opacity=".75"/><stop offset="1" stop-color="#ffdf96" stop-opacity="0"/></radialGradient><linearGradient id="wg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#d9c496"/><stop offset="1" stop-color="#cdb283"/></linearGradient><linearGradient id="fg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#8f4636"/><stop offset="1" stop-color="#ab5b43"/></linearGradient>
<linearGradient id="us" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#1c0f16" stop-opacity=".5"/><stop offset="1" stop-color="#1c0f16" stop-opacity=".06"/></linearGradient><linearGradient id="cs" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#1c0f16" stop-opacity=".30"/><stop offset="1" stop-color="#1c0f16" stop-opacity="0"/></linearGradient></defs>'''
def frame_(x,y,w,h,inner,g=0): 
    s=f'<rect x="{x+4}" y="{y+6}" width="{w}" height="{h}" fill="#1c0f16" opacity=".22"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#5f3a22"/><rect x="{x+4}" y="{y+4}" width="{w-8}" height="{h-8}" fill="none" stroke="#b98a45" stroke-width="2.4"/><rect x="{x+8}" y="{y+8}" width="{w-16}" height="{h-16}" fill="#efe4c8"/>{inner}'
    if g: s+=''.join(f'<circle cx="{x+w/2+(w/2+4)*math.cos(a)*1.02:.1f}" cy="{y+4+(h*.62)*max(0,math.sin(a)):.1f}" r="5" fill="{"#f0962a" if i%2 else "#f6c44a"}"/>' for i,a in enumerate([j*math.pi/15 for j in range(16)]))
    return s
def portrait(x,y,k,c,hair,tash=1): return f'<g transform="translate({x},{y}) scale({k})"><path d="M-22,34 Q-22,12 0,12 Q22,12 22,34z" fill="{c}"/><ellipse cx="0" cy="-2" rx="11" ry="13.5" fill="#b99b78"/><path d="M-12,-4 Q-13,-20 0,-20 Q13,-20 12,-4 Q8,-12 0,-12 Q-8,-12 -12,-4z" fill="{hair}"/>'+('<path d="M-6,4 q6,-4 12,0" stroke="#40342c" stroke-width="2.6" fill="none"/>' if tash else '')+'<path d="M-5,-2 h2 M3,-2 h2" stroke="#2c221c" stroke-width="2.4" stroke-linecap="round"/></g>'
def room_(sky,out,clock,cal,door='#241c19',curtain=False,extra_window='',fan=True,radio=True):
    R0=random.Random(5)
    day=door not in('#241c19',)
    s=DEF2+'<rect width="1200" height="900" fill="url(#wg)"/>'+PATCH+'<rect y="0" width="1200" height="66" fill="#e4d7b6"/><rect y="62" width="1200" height="7" fill="#a98f62"/><rect y="69" width="1200" height="60" fill="url(#cs)"/>'
    s+='<rect y="430" width="1200" height="152" fill="#739a86"/><rect y="424" width="1200" height="9" fill="#4d6f5e"/><rect y="433" width="1200" height="4" fill="#a7c4ae"/>'+''.join(f'<ellipse cx="{R0.uniform(0,1200):.0f}" cy="{y}" rx="{w}" ry="13" fill="url(#pt{i%2})"/>' for i,(y,w) in enumerate(((470,120),(540,150),(505,100),(555,130),(480,140))))+'<rect y="560" width="1200" height="22" fill="#5b4136"/><rect y="560" width="1200" height="4" fill="#84604c"/>'
    s+='<path d="M0,580 H1200 V900 H0z" fill="url(#fg)"/>'
    for i in range(-14,15): s+=f'<path d="M{600+i*62},582 L{600+i*190},900" stroke="#6f3225" stroke-width="2.3"/>'
    for yy in(612,656,716,796): s+=f'<path d="M0,{yy} H1200" stroke="#6f3225" stroke-width="2.3"/>'
    s+='<rect y="582" width="1200" height="34" fill="url(#cs)"/>'
    # window: frame, sill, shutters folded back, a plant
    s+=f'<rect x="80" y="136" width="306" height="262" fill="#1c0f16" opacity=".18"/><rect x="84" y="138" width="294" height="254" fill="#6b4528"/><rect x="90" y="144" width="282" height="242" fill="none" stroke="#94683f" stroke-width="3"/><clipPath id="w"><rect x="102" y="156" width="258" height="218"/></clipPath><g clip-path="url(#w)"><rect x="102" y="156" width="258" height="218" fill="{sky}"/>{out}{extra_window}</g>'
    for i in range(1,6): s+=f'<path d="M{102+i*43},156 V374" stroke="#3c2a1e" stroke-width="5"/>'
    s+='<path d="M102,265 H360" stroke="#3c2a1e" stroke-width="5"/>'
    if not curtain: s+='<path d="M84,138 L40,126 V404 L84,392z M378,138 L418,128 V402 L378,392z" fill="#58857c"/><path d="M76,152 L50,145 V250 L76,250z M76,266 L50,267 V385 L76,378z M386,152 L409,147 V250 L386,250z M386,266 L409,267 V383 L386,378z" fill="none" stroke="#365a53" stroke-width="3"/>'
    s+='<rect x="70" y="386" width="322" height="15" fill="#7d5533"/><rect x="70" y="386" width="322" height="4" fill="#a87c4e"/><rect x="74" y="401" width="314" height="12" fill="url(#cs)"/>'
    if curtain: s+='<path d="M70,142 H396" stroke="#8a6a3a" stroke-width="7"/><circle cx="68" cy="142" r="7" fill="#c49a4a"/><circle cx="398" cy="142" r="7" fill="#c49a4a"/>'+''.join(f'<path d="M{92+i*37},146 q20,120 2,246 h39 q14,-124 -2,-246z" fill="{"#c2602f" if i%2 else "#ab4e28"}"/><path d="M{110+i*37},150 q9,120 0,238" stroke="#7d341a" stroke-width="2" fill="none"/>' for i in range(8))+'<path d="M90,380 H392" stroke="#f0c65a" stroke-width="5"/>'
    # door: toran, leaf, light from outside
    s+=f'<rect x="858" y="124" width="262" height="462" fill="#1c0f16" opacity=".18"/><rect x="862" y="128" width="254" height="458" fill="#6b4528"/><rect x="870" y="136" width="238" height="450" fill="none" stroke="#94683f" stroke-width="3"/><rect x="882" y="148" width="214" height="438" fill="{door}"/>'
    if day: s+=f'<rect x="882" y="420" width="214" height="166" fill="{dark(door,.88)}"/><path d="M882,420 H1096" stroke="{dark(door,.7)}" stroke-width="4"/>'+''.join(f'<rect x="{886+i*36}" y="{442+(j%2)*0+j*26}" width="32" height="22" fill="none" stroke="{dark(door,.78)}" stroke-width="2"/>' for i in range(6) for j in range(3))+f'<path d="M905,520 h44 l-6,46 h-32z" fill="#b4623a"/>'+''.join(f'<ellipse cx="{927+18*math.cos(a):.0f}" cy="{498+20*math.sin(a):.0f}" rx="13" ry="9" fill="#6d8f4a"/>' for a in [i*1.05 for i in range(6)])
    else: s+='<rect x="882" y="148" width="214" height="438" fill="url(#cs)"/><path d="M882,520 H1096 V586 H882z" fill="#35281f"/>'
    s+='<path d="M1096,148 L1160,166 V604 L1096,586z" fill="#58857c"/><path d="M1106,172 L1150,184 V350 L1106,344z M1106,366 L1150,372 V578 L1106,564z" fill="none" stroke="#365a53" stroke-width="4"/><circle cx="1108" cy="356" r="4.5" fill="#d8b04a"/>'
    s+='<path d="M872,140 Q990,166 1106,140" stroke="#4e6b2c" stroke-width="3" fill="none"/>'+''.join(f'<path d="M{880+i*20.5:.0f},{144+11*math.sin(math.pi*i/11):.0f} q-9,16 0,32 q9,-16 0,-32z" fill="{"#7d9c3e" if i%3 else "#f0a02e"}"/>' for i in range(12))
    # on the wall
    s+=frame_(436,112,72,90,portrait(472,152,1.05,'#6d5a48','#4a4038'),1)+frame_(524,126,58,46,'<rect x="532" y="134" width="42" height="30" fill="#a9c6c9"/><path d="M532,164 v-9 l12,-11 l9,8 l8,-6 l13,12 v6z" fill="#7b9462"/>')
    s+='<rect x="418" y="318" width="152" height="8" fill="#7d5533"/><path d="M430,326 l0,16 l12,-16z M546,326 l0,16 l12,-16z" fill="#5f3a22"/><rect x="420" y="326" width="148" height="10" fill="url(#cs)"/>'
    s+='<rect x="428" y="268" width="80" height="50" rx="5" fill="#8a4a2a"/><rect x="434" y="274" width="40" height="38" rx="3" fill="#d9c08a"/>'+''.join(f'<path d="M436,{278+i*6} h36" stroke="#a8874e" stroke-width="2"/>' for i in range(6))+'<circle cx="491" cy="286" r="9" fill="#f1e3bd"/><path d="M491,286 l5,-6" stroke="#a02a22" stroke-width="2"/><circle cx="484" cy="306" r="4" fill="#3c2419"/><circle cx="498" cy="306" r="4" fill="#3c2419"/><path d="M502,268 L520,238" stroke="#b9b4a8" stroke-width="2.5"/>'
    s+=''.join(f'<rect x="{518+i*9}" y="{278+(i*7)%9}" width="8" height="{40-(i*7)%9}" fill="{c}"/>' for i,c in enumerate(('#7a2f3a','#2f5d73','#b98a34','#4f6b3a')))
    s+='<rect x="838" y="318" width="18" height="34" rx="2" fill="#2f2622"/><rect x="842" y="323" width="10" height="8" fill="#e8dfc8"/><rect x="842" y="337" width="10" height="8" fill="#e8dfc8"/><path d="M847,318 V66" stroke="#8d7850" stroke-width="3.5"/>'
    s+='<rect x="664" y="88" width="168" height="12" rx="4" fill="#ddd8c8"/><rect x="674" y="98" width="148" height="7" rx="3.5" fill="#f7f4ea"/><rect x="664" y="105" width="168" height="8" fill="url(#cs)"/>'
    # clock and calendar
    h,m=clock; ah=math.radians((h%12+m/60)*30-90); am=math.radians(m*6-90)
    s+='<circle cx="624" cy="185" r="46" fill="#1c0f16" opacity=".2"/><circle cx="620" cy="178" r="46" fill="#5a3520"/><circle cx="620" cy="178" r="41" fill="none" stroke="#a5743f" stroke-width="2.5"/><circle cx="620" cy="178" r="36" fill="#f6eed8"/>'+''.join(f'<path d="M{620+31*math.cos(a):.1f},{178+31*math.sin(a):.1f} L{620+(24 if i%3==0 else 27.5)*math.cos(a):.1f},{178+(24 if i%3==0 else 27.5)*math.sin(a):.1f}" stroke="#4a3426" stroke-width="{3.2 if i%3==0 else 1.8}"/>' for i,a in enumerate([j*math.pi/6 for j in range(12)]))+f'<path d="M620,178 l{17*math.cos(ah):.1f},{17*math.sin(ah):.1f}" stroke="#222" stroke-width="5" stroke-linecap="round"/><path d="M620,178 l{26*math.cos(am):.1f},{26*math.sin(am):.1f}" stroke="#222" stroke-width="3" stroke-linecap="round"/><circle cx="620" cy="178" r="3.5" fill="#a02a22"/>'
    if cal: s+=f'<rect x="729" y="172" width="92" height="136" fill="#1c0f16" opacity=".2"/><path d="M770,150 L740,168 M770,150 L800,168" stroke="#6b4528" stroke-width="2"/><rect x="724" y="166" width="92" height="136" fill="#f6eeda"/><rect x="724" y="166" width="92" height="5" fill="#6b4528"/><rect x="730" y="176" width="80" height="40" fill="#e3a04a"/><circle cx="752" cy="194" r="9" fill="#f7dd8a"/><path d="M730,216 v-10 q14,-12 26,-4 q14,-16 30,-2 q12,-6 24,2 v14z" fill="#5f8a5a"/><rect x="724" y="221" width="92" height="30" fill="#b23a2a"/><text x="770" y="244" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="21" fill="#fff">{cal[0]}</text><text x="770" y="{288 if (cal[2] if len(cal)>2 else 30)<34 else 291}" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="{min(38,cal[2] if len(cal)>2 else 30)}" fill="#333">{cal[1]}</text>'
    # water pot in the corner
    s+='<ellipse cx="66" cy="612" rx="58" ry="10" fill="#1c0f16" opacity=".35"/><path d="M34,612 L46,560 M98,612 L86,560 M66,616 V562" stroke="#5a3a24" stroke-width="7"/><path d="M36,562 H96" stroke="#6b4528" stroke-width="7"/><path d="M66,474 q48,4 46,46 q-4,42 -46,42 q-42,0 -46,-42 q-2,-42 46,-46z" fill="#b5653c"/><path d="M28,512 q38,14 76,0" stroke="#8a4526" stroke-width="3" fill="none"/><path d="M92,494 q12,20 2,46" stroke="#d98e5e" stroke-width="5" fill="none" stroke-linecap="round"/><rect x="44" y="460" width="44" height="16" rx="4" fill="#9c5230"/><ellipse cx="66" cy="460" rx="27" ry="7" fill="#c9cdd0"/><path d="M56,458 v-18 h20 v18z" fill="#dfe3e4"/><path d="M60,441 v14" stroke="#fff" stroke-width="3"/>'
    if fan: s+=FAN0
    # the cot
    s+='<path d="M408,512 H838 V600 H408z" fill="url(#us)"/><ellipse cx="622" cy="602" rx="222" ry="13" fill="#1c0f16" opacity=".32"/>'
    for x in(418,808): s+=f'<path d="M{x},508 h22 l-3,30 q6,10 0,20 l2,40 h-20 l2,-40 q-6,-10 0,-20z" fill="#5b331d"/><path d="M{x+5},512 v80" stroke="#8a5a36" stroke-width="3"/>'
    s+='<rect x="404" y="466" width="438" height="26" rx="8" fill="#e6d6a8"/>'+''.join(f'<path d="M{412+i*18},467 l9,12 l-9,12" stroke="#c4ac74" stroke-width="2.4" fill="none"/>' for i in range(24))+'<path d="M408,472 H838" stroke="#a83b32" stroke-width="5"/><path d="M408,487 H838" stroke="#3f6a7a" stroke-width="4"/><rect x="404" y="490" width="438" height="22" rx="4" fill="#774528"/><rect x="404" y="490" width="438" height="5" fill="#a36a40"/>'
    return s
FAN0='<path d="M480,0 v52" stroke="#555" stroke-width="8"/><ellipse cx="480" cy="58" rx="24" ry="11" fill="#6b6b63"/>'
def fan(t):
    s='<path d="M480,0 v46" stroke="#6b6b63" stroke-width="7"/><path d="M470,0 h20 l-4,14 h-12z" fill="#8b8a7e"/><ellipse cx="480" cy="55" rx="186" ry="14" fill="#8b8a7e" opacity=".20"/>'; a=t*13
    for g,o in((-.32,.16),(-.16,.28),(0,.85)):
        for j in range(3):
            q=a+g+j*2.094; c,z=math.cos(q),math.sin(q); s+=f'<path d="M{480+20*c:.1f},{53+z*2:.1f} L{480+184*c:.1f},{47+z*11:.1f} Q{480+192*c:.1f},{54+z*11:.1f} {480+182*c:.1f},{61+z*11:.1f} L{480+20*c:.1f},{61+z*2:.1f}z" fill="#9b8f76" opacity="{o}"/>'
    return s+'<path d="M456,54 q24,-14 48,0 v8 q-24,16 -48,0z" fill="#77705f"/><ellipse cx="480" cy="53" rx="24" ry="7" fill="#a59c84"/>'
MAT='<path d="M244,694 L956,694 L1040,858 L160,858z" fill="#1c0f16" opacity=".25"/><path d="M250,690 L950,690 L1030,850 L170,850z" fill="#3a6e5c"/>'+''.join(f'<path d="M{250-(y-690)*.5:.0f},{y} L{950+(y-690)*.5:.0f},{y}" stroke="{c}" stroke-width="{w}"/>' for y,c,w in((700,'#d9b75a',4),(709,'#b8443a',7),(719,'#d9b75a',3),(820,'#d9b75a',4),(831,'#b8443a',9),(842,'#d9b75a',4)))+''.join(f'<path d="M{330+i*77-(i-3.5)*0:.0f},{768} l{24+i*0},-17 l24,17 l-24,17z" fill="#d9b75a" opacity=".85"/><path d="M{342+i*77},768 l12,-9 l12,9 l-12,9z" fill="#b8443a"/>' for i in range(8))+''.join(f'<path d="M{250-u*80:.0f},{690+u*160:.0f} l-13,3 M{950+u*80:.0f},{690+u*160:.0f} l13,3" stroke="#e8d9a8" stroke-width="3"/>' for u in [i/20 for i in range(21)])
def slipper(x,y,k,c,rot=0): return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({k:.3f})">'+''.join(f'<ellipse cx="{dx+1.5}" cy="3" rx="9" ry="17" fill="#1c0f16" opacity=".3"/><path d="M{dx-7},-8 q0,-10 7,-10 q8,0 8,11 q0,6 -2,12 q0,12 -6,12 q-6,0 -6,-11 q-1,-7 -1,-14z" fill="{c}"/><path d="M{dx-7},0 L{dx+.4},-10 L{dx+7.4},0" stroke="#f1e6d0" stroke-width="2.8" fill="none" stroke-linejoin="round"/>' for dx in(-10,10))+'</g>'
def nightstreet():
    s='<circle cx="318" cy="186" r="13" fill="#fdf2cf"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="1.5" fill="#fff"/>' for x,y in((130,176),(176,190),(214,170),(268,182),(350,210),(196,214)))
    s+='<rect x="102" y="262" width="96" height="120" fill="#141c36"/><rect x="96" y="256" width="108" height="8" fill="#232d4e"/><rect x="250" y="286" width="112" height="90" fill="#17203c"/><path d="M244,288 L262,268 H366 V288z" fill="#2b2a44"/><rect x="118" y="284" width="26" height="28" fill="#f2b957"/><path d="M131,284 v28 M118,298 h26" stroke="#5a3a24" stroke-width="2.4"/><rect x="160" y="326" width="22" height="46" fill="#0d1328"/><rect x="284" y="308" width="24" height="24" fill="#f2b957"/><path d="M296,308 v24" stroke="#5a3a24" stroke-width="2.4"/><rect x="322" y="318" width="24" height="54" fill="#0d1328"/>'
    s+='<path d="M222,374 Q226,300 220,232" stroke="#1a2038" stroke-width="7" fill="none"/>'+''.join(f'<path d="M220,232 q{dx*.5:.0f},{-14} {dx},{dy}" stroke="#25345a" stroke-width="6" fill="none" stroke-linecap="round"/>' for dx,dy in((-34,4),(-26,-14),(30,4),(24,-14),(-20,20),(20,20)))
    return s+'<path d="M238,374 V214 q0,-12 16,-12" stroke="#48527a" stroke-width="5" fill="none"/><circle cx="258" cy="208" r="8" fill="#ffd68a"/><circle cx="258" cy="208" r="26" fill="#ffc861" opacity=".22"/>'

# ---------------------------------------------------------------- furniture and the lane
def chair(x,y,k=1.,front=False):
    """the easy chair: teak arms and a cane back"""
    s=f'<g transform="translate({x},{y}) scale({k})">'
    if not front:
        s+='<ellipse cx="0" cy="36" rx="96" ry="12" fill="#1c0f16" opacity=".3"/><path d="M-62,-60 L-70,-196 Q0,-226 70,-196 L62,-60z" fill="#6b4024"/><path d="M-52,-62 L-59,-188 Q0,-212 59,-188 L52,-62z" fill="#d9bd84"/>'+''.join(f'<path d="M{-54+i*12},-64 L{-60+i*13.2:.0f},-190" stroke="#a88a52" stroke-width="1.8"/><path d="M-57,{-72-i*13} H57" stroke="#a88a52" stroke-width="1.6"/>' for i in range(10))
        return s+'<path d="M-66,-60 H66 L70,-34 H-70z" fill="#c9a86c"/><path d="M-72,-38 H72 V-26 H-72z" fill="#6b4024"/><path d="M-70,-30 l-6,64 h13 l5,-64z M70,-30 l6,64 h-13 l-5,-64z" fill="#5b331d"/></g>'
    return s+''.join(f'<path d="M{sx*56},-104 Q{sx*66},-112 {sx*82},-106 L{sx*90},-84 Q{sx*76},-78 {sx*60},-84z" fill="#8a5a36"/><path d="M{sx*58},-101 Q{sx*70},-107 {sx*81},-102" stroke="#b98450" stroke-width="3" fill="none"/><path d="M{sx*70},-84 L{sx*74},-30 h{sx*11} L{sx*84},-84z" fill="#6b4024"/>' for sx in(-1,1))+'</g>'
def tiles(x,y,w,h,c='#b5633f',d=26):
    s=f'<path d="M{x},{y+h} L{x+d},{y} H{x+w-d} L{x+w},{y+h}z" fill="{c}"/>'
    for r in range(1,int(h//17)): yy=y+r*17; k=d*(1-r*17/h); s+=''.join(f'<path d="M{q},{yy} q9,11 18,0" stroke="#7c3d26" stroke-width="2.6" fill="none"/>' for q in range(int(x+k),int(x+w-k-12),18))
    return s+f'<path d="M{x-6},{y+h} H{x+w+6}" stroke="#6b3421" stroke-width="7"/>'
def win(x,y,w=70,h=84,lit=0,sh='#4f7f86'):
    s=f'<rect x="{x-6}" y="{y-6}" width="{w+12}" height="{h+12}" fill="#7b5638"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{"#ffd98a" if lit else "#4b4a52"}"/>'+''.join(f'<path d="M{x+i*w/5:.0f},{y} v{h}" stroke="#2f241d" stroke-width="3.5"/>' for i in range(1,5))
    return s+f'<path d="M{x-8},{y-4} l-30,10 v{h-8} l30,6z M{x+w+8},{y-4} l30,10 v{h-8} l-30,6z" fill="{sh}"/>'
def door(x,y,w=84,h=170,c='#4f7f86',op=0):
    s=f'<rect x="{x-9}" y="{y-9}" width="{w+18}" height="{h+9}" fill="#7b5638"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{"#ffdf9c" if op==2 else "#3d3536"}"/>'
    if not op: s+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/><path d="M{x+w/2},{y} v{h}" stroke="#2c4a50" stroke-width="4"/>'+''.join(f'<rect x="{x+8+i*w/2}" y="{y+12+j*52}" width="{w/2-16}" height="40" fill="none" stroke="#2c4a50" stroke-width="3"/>' for i in(0,1) for j in range(3))
    return s+f'<path d="M{x-12},{y-18} q{w/2+12},26 {w+24},0" stroke="#5e8a3a" stroke-width="11" fill="none" stroke-dasharray="9 5"/>'
def aerial(x,y,k=1,a=0,c='#54505a'): return f'<g transform="translate({x},{y}) scale({k}) rotate({a})"><path d="M0,0 V-150" stroke="{c}" stroke-width="6"/>'+''.join(f'<path d="M{-w},{q} H{w}" stroke="{c}" stroke-width="5"/>' for w,q in((46,-146),(38,-128),(32,-112),(24,-97)))+'</g>'
def crow(x,y,k=1,hop=0,f=1): return f'<g transform="translate({x},{y-hop}) scale({k*f},{k})"><path d="M-26,-6 q-20,4 -34,16 q26,2 38,-2z" fill="#2c2a33"/><ellipse cx="-6" cy="-14" rx="26" ry="15" fill="#33313b" transform="rotate(-18 -6 -14)"/><circle cx="17" cy="-30" r="12" fill="#2c2a33"/><path d="M26,-33 l20,5 l-20,5z" fill="#1d1b22"/><circle cx="20" cy="-33" r="2.6" fill="#fff"/><path d="M-6,0 v10 M4,-1 v11" stroke="#1d1b22" stroke-width="3"/></g>'
def tree(x,y,k=1,t=0):
    r=random.Random(int(x)); s=f'<g transform="translate({x},{y}) scale({k})"><ellipse cx="0" cy="4" rx="210" ry="16" fill="#1c0f16" opacity=".2"/><path d="M-30,4 Q-14,-60 -22,-130 Q-30,-200 -86,-262 L-66,-272 Q-18,-214 -8,-176 Q10,-232 62,-272 L78,-258 Q24,-206 16,-140 Q10,-60 32,4z" fill="#77563c"/>'+CA.line([(-8,-10),(-6,-80),(-12,-150)],3,'#4a3322',.6)+CA.line([(10,-6),(6,-70),(4,-140)],3,'#4a3322',.6)
    bl=[(r.uniform(-175,170),r.uniform(-420,-250)) for _ in range(20)]+[(-20,-330),(40,-300),(-60,-300),(10,-370),(70,-340),(0,-280)]
    r.shuffle(bl)
    for lay_,(cs,dy,sz) in enumerate(((("#56733a","#4f6b36"),16,1.05),(("#6f8f49","#66864a"),0,.9),(("#8fae5c","#9ab868"),-20,.62))):
        for i,(bx,by) in enumerate(bl[:26-lay_*4]):
            q=3.2*math.sin(t*.9+i*.8+lay_); bx*=(1-.12*lay_); s+=f'<path d="'+CA.spl([(bx+q+(46*sz)*math.cos(a)*(1+.16*math.sin(a*3+i)),by+dy+(30*sz)*math.sin(a)*(1+.16*math.cos(a*4+i))) for a in [j*math.pi/4 for j in range(8)]],1)+f'" fill="{cs[i%2]}"/>'
    s+=CA.Fx(''.join(f'<path d="M{bx+r.uniform(-30,30):.0f},{by+r.uniform(-24,16):.0f} q7,-7 14,0 q-7,6 -14,0z" fill="#c3d58a" fill-opacity=".8"/>' for bx,by in bl for _ in range(3)))
    return s+'</g>'
def charminar(x,y,k=1):
    s=f'<g transform="translate({x},{y}) scale({k})"><rect x="-90" y="-190" width="180" height="190" fill="#d9c49a"/><path d="M-52,0 v-70 q52,-90 104,0 v70z" fill="#a8946e"/><rect x="-96" y="-206" width="192" height="18" fill="#c9b384"/>'+''.join(f'<path d="M{-72+i*30},-150 q12,-22 24,0 v26 h-24z" fill="#a8946e"/>' for i in range(5))
    for q in(-104,-34,34,104): 
        big_=abs(q)>50; h=330 if big_ else 262
        if big_: s+=f'<rect x="{q-13}" y="{-h}" width="26" height="{h}" fill="#e0cda5"/>'+''.join(f'<rect x="{q-19}" y="{-h+j*62+22}" width="38" height="9" fill="#bfa877"/>' for j in range(4))+f'<path d="M{q-15},{-h} q15,-44 30,0z" fill="#cdb88b"/><path d="M{q},{-h-32} v-16" stroke="#a8946e" stroke-width="4"/>'
    return s+'</g>'
def lamp(x,y,k=1,on=0): return f'<g transform="translate({x},{y}) scale({k})"><path d="M0,0 V-330 q0,-34 44,-34" stroke="#5d6168" stroke-width="10" fill="none"/><path d="M30,-366 h34 l10,20 h-54z" fill="#4a4e55"/>'+(CA.Fx('<path d="M34,-344 h28 l116,344 h-270z" fill="url(#cone)"/><ellipse cx="47" cy="-338" rx="60" ry="56" fill="url(#lg)"/>') if on else '')+f'<circle cx="47" cy="-342" r="10" fill="{"#fff0b8" if on else "#e8e2cf"}"/></g>'
def pole(x,y): return f'<path d="M{x},{y} V{y-470} M{x-44},{y-440} h88 M{x-34},{y-412} h68" stroke="#6f6259" stroke-width="9"/>'
def cycle(x,y,k=1,a=0,c='#3d4a57'):
    w=lambda q: f'<circle cx="{q}" cy="-36" r="36" fill="none" stroke="#33313b" stroke-width="6"/>'+''.join(f'<path d="M{q},-36 l{34*math.cos(a+j*.785):.1f},{34*math.sin(a+j*.785):.1f}" stroke="#7a7880" stroke-width="2"/>' for j in range(8))
    return f'<g transform="translate({x},{y}) scale({k})">{w(-56)}{w(56)}<path d="M-56,-36 L-20,-92 L34,-92 L4,-34 L-56,-36 M4,-34 L-24,-100 M56,-36 L32,-112 M20,-116 h22 M-38,-102 h26" stroke="{c}" stroke-width="6" fill="none"/></g>'
def house(x,y,w,h,wall,roof,kind=0,**k):
    s=f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{wall}"/><rect x="{x}" y="{y-46}" width="{w}" height="46" fill="#a85f45" opacity=".8"/>'
    rr=random.Random(int(x)); s+=''.join(f'<ellipse cx="{x+rr.uniform(20,w-20):.0f}" cy="{y-rr.uniform(60,h-20):.0f}" rx="{rr.uniform(30,80):.0f}" ry="{rr.uniform(14,34):.0f}" fill="url(#pt{i%2})"/>' for i in range(8))+f'<rect x="{x}" y="{y-h}" width="{w}" height="60" fill="url(#us)"/>'
    s+=tiles(x-26,y-h-92,w+52,98,roof) if kind==0 else f'<rect x="{x-12}" y="{y-h-16}" width="{w+24}" height="20" fill="#b9a88a"/><rect x="{x}" y="{y-h-62}" width="{w}" height="46" fill="{wall}"/>'+''.join(f'<path d="M{x+14+i*30},{y-h-54} v30" stroke="#8d7c60" stroke-width="7"/>' for i in range(int((w-20)//30)))
    return s
GROUND=770
def rickshaw(x,t,go=1):
    a=t*4.6*go; b=3*math.sin(t*8)*go; b0=b; wh=lambda q,r: f'<circle cx="{q}" cy="{-r}" r="{r}" fill="none" stroke="#33313b" stroke-width="8"/>'+''.join(f'<path d="M{q},{-r} l{r*math.cos(a+j*.628):.1f},{r*math.sin(a+j*.628):.1f}" stroke="#7a7880" stroke-width="2.4"/>' for j in range(10))
    s=f'<g transform="translate({x:.1f},{GROUND+46+b*.3:.1f})"><ellipse cx="30" cy="4" rx="260" ry="14" fill="#1c0f16" opacity=".24"/>'+''.join(f'<ellipse cx="{-150-((t*70+i*31)%150):.0f}" cy="{-6-((t*70+i*31)%150)*.12:.0f}" rx="{8+((t*70+i*31)%150)*.16:.0f}" ry="{5+((t*70+i*31)%150)*.08:.0f}" fill="#e9d3a6" opacity="{max(0,.55-((t*70+i*31)%150)/270):.2f}"/>' for i in range(5))
    # father on the seat with the carton on his knees
    s+=f'<path d="M-190,-214 q-20,-128 92,-134 q28,0 40,30 l-52,18 q-42,10 -40,86z" fill="#355a86"/><path d="M-186,-214 q-8,-100 86,-122 M-160,-206 q0,-80 74,-110" stroke="#24405f" stroke-width="5" fill="none"/>'
    s+=f'<g transform="translate(-744,-700)">'+CA.sit(622,560,.92,'man','#e8e2d2','#4a5568',1,tash=True,cot=False,floor=False,smile=1.6,look=.8,dy=b*.6,tilt=b*.5,hands=[(640,486),(706,470)])+'</g>'
    s+=f'<g transform="translate({-34},{-168+b*.6:.1f}) rotate({b*.5:.1f})"><rect x="-66" y="-92" width="138" height="104" fill="#cfa46a"/><path d="M-66,-60 h138 M3,-92 v104" stroke="#a87c46" stroke-width="6"/><path d="M-50,-30 h40 M-50,-16 h28" stroke="#8a5f33" stroke-width="5"/><path d="M36,-44 v28 M28,-34 l8,-10 l8,10" stroke="#8a5f33" stroke-width="4.5" fill="none"/></g>'
    s+=f'<path d="M-206,-128 h190 l14,-28 M-206,-128 l-8,-86 h26 M-200,-124 q70,34 176,10" stroke="#8c2f2a" stroke-width="16" fill="none"/><path d="M-10,-124 L60,-60 L150,-150 M60,-60 L96,-172 M150,-150 L182,-44 M150,-150 l-4,-42 h-26" stroke="#3a3f49" stroke-width="9" fill="none"/>'+wh(-130,62)+wh(182,48)
    # the man who pedals
    sk,shd=CA.SKIN[3],CA.SHADE[3]; ph=t*4.6*go; hip=(66,-196); D=dict(CA.who('#8c5140','man'),build=.92); D['c1']='#d8ceb2'; sw_=3*math.sin(ph)
    s+=f'<path d="M44,-206 q24,-10 46,0 l-6,12 h-32z" fill="#3c2a22"/><path d="M64,-196 L60,-60" stroke="#3a3f49" stroke-width="8"/>'
    def leg(p,c,far):
        pd=(60+22*math.cos(p),-60+22*math.sin(p)); kn=max((CA.ik(hip,(pd[0]-2,pd[1]-12),74,72,1),CA.ik(hip,(pd[0]-2,pd[1]-12),74,72,-1)),key=lambda q:q[0]); f=.82 if far else 1
        return CA.skt([(kn[0],kn[1],22),(CA.lr(kn[0],pd[0],.5),CA.lr(kn[1],pd[1]-12,.5),19),(pd[0]-3,pd[1]-13,13)],CA.dark(sk,f),shd)+CA.tube([(hip[0],hip[1],38),(CA.lr(hip[0],kn[0],.5),CA.lr(hip[1],kn[1],.5),35),(kn[0],kn[1],29)],CA.dark(c,f),f'stroke="{CA.dark(c,.5)}" stroke-width="1.4"')+f'<g transform="translate({pd[0]+3:.1f},{pd[1]-7:.1f}) rotate({12*math.sin(p):.0f})"><path d="M-14,2 Q-15,-9 -2,-9 Q14,-8 19,0 Q20,5 10,5z" fill="#5a3a28"/></g><path d="M{pd[0]-14:.0f},{pd[1]+3:.0f} h30" stroke="#24262c" stroke-width="6"/>'
    s+=leg(ph+math.pi,'#7d6f5c',1)
    sh=(112+sw_*.4,-286+abs(sw_)*.6); s+=CA.tube([(sh[0]+6,sh[1]+4,19),(140,-236,17),(152,-196,12)],CA.dark(sk,.82))
    b=CA.spl([(50,-190),(48,-226),(78,-278),(sh[0]-4,sh[1]-14),(sh[0]+16,sh[1]-2),(sh[0]+10,-250),(98,-214),(88,-188)],1); s+=f'<path d="{b}" fill="#d8ceb2"/><path d="{b}" fill="url(#ssd)"/>'+CA.line([(66,-226),(80,-216),(92,-212)],1.7,'#6b5f48',.6)+CA.line([(70,-248),(88,-236)],1.7,'#6b5f48',.6)
    s+=leg(ph,'#8d7f6a',0)
    s+=CA.arm((sh[0]-4,sh[1]+4),(150,-196),1,D,'#d8ceb2',sk,shd,'fist',l1=54,l2=52,hang_=60)
    s+=CA.tube([(sh[0]+2,sh[1]-6,17),(sh[0]+12,sh[1]-24,15)],sk)+f'<g transform="translate({sh[0]+18:.1f},{sh[1]-50+b0*.4:.1f}) rotate({4+2*math.sin(ph):.1f}) scale(.88)">'+CA.face((CA.SC,'puller'),dict(CA.who('#8c5140','man'),tash='thin',hs='wavy'),3.3,3,CA.HAIR,'man',2.1,1.1,False,True,.1,0,1)+'<path d="M-36,-14 Q-34,-50 4,-50 Q40,-48 37,-16 Q6,-30 -36,-14z" fill="#c4483b"/><path d="M-35,-15 Q4,-31 37,-16" stroke="#8c2f2a" stroke-width="4" fill="none"/><path d="M-34,-18 q-16,4 -22,16 q12,2 22,-6z" fill="#c4483b"/></g>'
    return s+'</g>'
def far_(t,lit,op=False):
    r=random.Random(21); s=''
    for i in range(30): x=i*112-30; h=r.uniform(330,430); w=r.uniform(90,130); s+=f'<rect x="{x:.0f}" y="{h:.0f}" width="{w:.0f}" height="400" fill="{r.choice(["#e6d8b6","#dccfb2","#e8d3b4","#d6d2bd"])}"/><rect x="{x+w*.3:.0f}" y="{h+24:.0f}" width="16" height="20" fill="#bfb090"/>'
    for i in range(9): x=200+i*360; y=350+(i*37)%40; s+=f'<path d="M{x},{y+90} Q{x+4},{y+30} {x-3},{y}" stroke="#a99b78" stroke-width="7" fill="none"/>'+''.join(f'<path d="M{x-3},{y} q{dx*.5:.0f},-18 {dx},{dy}" stroke="#a5b583" stroke-width="8" fill="none" stroke-linecap="round"/>' for dx,dy in((-44,6),(-32,-18),(40,6),(30,-20),(-24,26),(26,26)))
    kx,ky=(2560 if op else 1690)+40*math.sin(t*.5),150+26*math.sin(t*.9)
    if not lit: s+=f'<path d="M{kx:.0f},{ky-26:.0f} l20,26 l-20,26 l-20,-26z" fill="#c4483b"/><path d="M{kx:.0f},{ky+26:.0f} q18,90 -60,230" stroke="#9a8f86" stroke-width="1.8" fill="none"/>'+''.join(f'<path d="M{(x0+t*22)%3300:.0f},{y0+6*math.sin(t*1.3+x0):.0f} q12,{-10-4*math.sin(t*7+x0):.0f} 22,0 q10,{-10-4*math.sin(t*7+x0):.0f} 22,0" stroke="#7a736c" stroke-width="3.4" fill="none"/>' for x0,y0 in((2480,250),(2560,282),(2420,300)))
    return s
def cow(x,y,k,t):
    w=9*math.sin(t*1.7); ch=1.5*math.sin(t*5); e=3*math.sin(t*2.3)
    return f'<g transform="translate({x},{y}) scale({k})"><ellipse cx="0" cy="2" rx="120" ry="13" fill="#1c0f16" opacity=".22"/><path d="M96,-60 q30,20 {20+w:.0f},52" stroke="#a3734a" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M{112+w:.0f},-12 q8,10 0,20 q-10,-8 0,-20z" fill="#5a4636"/><path d="M-70,-84 Q-40,-108 -8,-92 Q50,-98 92,-72 Q118,-44 104,-10 Q60,8 0,4 Q-60,8 -84,-12 Q-98,-52 -70,-84z" fill="#b98556"/><path d="M-20,-92 q14,-26 34,2z" fill="#b98556"/><path d="M20,-90 q34,10 28,40 q-34,4 -40,-18z M70,-50 q24,2 26,26 q-22,4 -30,-8z" fill="#f0e4cc"/><path d="M-60,-6 q30,-20 64,-2 q-10,12 -34,10z M40,-4 q30,-18 58,-2 q-16,12 -36,10z" fill="#a3734a"/><path d="M-74,-74 Q-112,-92 -128,-66 Q-140,-34 -124,-22 Q-104,-20 -92,-40z" fill="#b98556"/><path d="M-118,-86 q-10,-22 2,-34 M-98,-88 q2,-24 16,-30" stroke="#e6d9bd" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M-92,-74 q22,{-6+e:.0f} 30,8 q-18,10 -30,2z" fill="#a3734a"/><ellipse cx="{-131+ch:.1f}" cy="{-32+abs(ch)*.6:.1f}" rx="13" ry="12" fill="#dcb39a"/><circle cx="-116" cy="-58" r="4.6" fill="#2a1712"/><path d="M-121,-64 q6,-5 11,1" stroke="#2a1712" stroke-width="2.4" fill="none"/><circle cx="-108" cy="-26" r="6" fill="#d8a83a"/></g>'
def pot(x,y,k,t,c='#b4623a',fl='#d23b5a'): return f'<g transform="translate({x},{y}) scale({k})"><path d="M-22,0 l-6,-34 h56 l-6,34z" fill="{c}"/><rect x="-31" y="-42" width="62" height="11" rx="3" fill="{CA.dark(c,.85)}"/>'+''.join(f'<ellipse cx="{24*math.cos(a)+1.6*math.sin(t*1.4+a):.1f}" cy="{-64+22*math.sin(a):.1f}" rx="16" ry="10" fill="{"#6d8f4a" if i%2 else "#86a85a"}" transform="rotate({a*57:.0f} {24*math.cos(a):.1f} {-64+22*math.sin(a):.1f})"/>' for i,a in enumerate([j*.9 for j in range(7)]))+''.join(f'<circle cx="{x_}" cy="{y_}" r="6.5" fill="{fl}"/>' for x_,y_ in((-14,-78),(10,-86),(20,-62)))+'</g>'
def washing(x0,x1,y,t):
    s=f'<path d="M{x0},{y} Q{(x0+x1)/2},{y+26} {x1},{y}" stroke="#5a5048" stroke-width="3" fill="none"/>'; n=5
    for i,(c,w,h) in enumerate((('#b8405e',46,70),('#e8e2d2',38,50),('#e0a02e',34,42),('#5d86b5',52,74),('#7d9c5e',36,46))):
        u=(i+.7)/(n+.4); x=x0+(x1-x0)*u; yy=y+26*4*u*(1-u)*.5; q=5*math.sin(t*1.9+i*.9); s+=f'<path d="M{x-w/2:.0f},{yy:.0f} L{x+w/2:.0f},{yy:.0f} Q{x+w/2+q*.4:.0f},{yy+h*.6:.0f} {x+w/2+q:.0f},{yy+h:.0f} Q{x+q*1.2:.0f},{yy+h+5:.0f} {x-w/2+q:.0f},{yy+h-3:.0f} Q{x-w/2+q*.4:.0f},{yy+h*.5:.0f} {x-w/2:.0f},{yy:.0f}z" fill="{c}"/>'+CA.line([(x-w*.12,yy+4),(x-w*.1+q*.6,yy+h*.8)],1.8,CA.dark(c,.6),.5)
    return s
def muggu(x,y,k): return f'<g transform="translate({x},{y}) scale({k},{k*.34})" fill="none" stroke="#fffaf0" stroke-width="6">'+''.join(f'<path d="M0,0 Q{40*math.cos(a-.35):.0f},{40*math.sin(a-.35):.0f} {74*math.cos(a):.0f},{74*math.sin(a):.0f} Q{40*math.cos(a+.35):.0f},{40*math.sin(a+.35):.0f} 0,0"/>' for a in [i*math.pi/4 for i in range(8)])+'<circle r="80"/></g>'
def lane(t,x=None,go=1,kids=False,lit=False,ant=None,roofman=None,n_ant=1,sky='#dfe9e4',landmark=''):
    """the street, 3200x900; doors stand on GROUND. x: a cycle rickshaw with Father and a parcel at that x. lit: evening. landmark: any svg on the skyline, e.g. charminar(1510,560,.92) for Hyderabad"""
    s=DEF2+f'<defs><linearGradient id="sky" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{sky if not lit else "#d8c6d6"}"/><stop offset=".75" stop-color="{"#f7ecd0" if not lit else "#fbd2a0"}"/></linearGradient></defs><rect width="3200" height="900" fill="url(#sky)"/>'+far_(t,lit,kids and x is not None)
    s+=landmark+''.join(f'<path d="M{q},{470+z} q26,-20 52,0 q26,-20 52,0" stroke="#8d8a86" stroke-width="4" fill="none"/>' for q,z in((3090,-40),))
    s+=house(-40,GROUND,420,300,'#e8cf9a','#b5633f')+win(60,560)+door(230,600)
    s+=house(420,GROUND,330,270,'#c9d7c4','#a9583a',1)+win(470,590,64,70)+door(610,600,76,170,'#a4573c')
    s+=house(800,GROUND,440,320,'#ecd9b4','#b5633f')+win(870,545)+win(1130,545)+door(1000,600)
    s+=tree(1330,GROUND+6,1.0,t)
    s+=house(1660,GROUND,300,250,'#d9a98c','#a9583a',1)+win(1700,600,60,66)+door(1840,600,74,170)
    H=house(2020,GROUND,560,330,'#f0dcae','#b5633f',1)+win(2090,540,84,90,lit)+win(2430,540,84,90,lit)+door(2250,596,100,174,op=2 if lit else 0)+f'<rect x="2210" y="{GROUND-8}" width="180" height="22" fill="#b9a88a"/><rect x="2190" y="{GROUND+12}" width="220" height="22" fill="#c9b99a"/>'
    s+=H+(roofman(t) if roofman else '')
    if ant is not None: s+=aerial(2480,GROUND-392,1.0,ant)
    s+=house(2660,GROUND,340,460,'#c4d0d8','#a9583a',1)+win(2710,590)+door(2860,600)+win(2720,380,64,76,lit)+win(2880,380,64,76,lit)+tree(1990,GROUND+8,1.22,t)+house(3020,GROUND,300,250,'#e8cf9a','#b5633f',1)+win(3070,600)
    if n_ant>1: s+=''.join(aerial(q,z,.8,a) for q,z,a in((560,GROUND-332,2),(1000,GROUND-405,-3),(1790,GROUND-312,3),(3120,GROUND-312,2),(180,GROUND-385,1)))
    s+=f'<path d="M0,{GROUND} H3200 V900 H0z" fill="#d8bd8e"/><path d="M0,{GROUND+4} H3200" stroke="#8d6f45" stroke-width="5"/>'+''.join(f'<path d="M{(i*173)%3200},{GROUND+40+(i*37)%80} q22,-7 46,0" stroke="#a98a5c" stroke-width="4" fill="none"/>' for i in range(34))
    s+=washing(1990,2030,GROUND-150,t) if 0 else ''
    s+=f'<rect x="0" y="{GROUND}" width="3200" height="26" fill="url(#cs)"/>'+('' if lit else muggu(2300,GROUND+66,1.25))+muggu(1042,GROUND+60,.9)+''.join(pot(q,GROUND+6,z,t,c,fc) for q,z,c,fc in((2196,.95,'#b4623a','#d23b5a'),(2418,.95,'#b4623a','#e8a02e'),(966,.8,'#8a5a3a','#e8a02e'),(1122,.8,'#8a5a3a','#d23b5a'),(214,.8,'#b4623a','#d23b5a')))+cow(1420,GROUND+36,.95,t)+washing(1262,1650,GROUND-226,t)
    s+=pole(790,GROUND+4)+pole(2004,GROUND+4)+pole(3010,GROUND+4)+f'<path d="M-200,{GROUND-400} Q300,{GROUND-350} 790,{GROUND-436} Q1390,{GROUND-340} 1990,{GROUND-436} Q2500,{GROUND-370} 3000,{GROUND-436} L3300,{GROUND-420}" stroke="#4a454a" stroke-width="3" fill="none"/>'
    s+=crow(1560,GROUND-405+6,.7,9*max(0,math.sin(t*2.6)))+lamp(1610,GROUND+10,1,lit)+cycle(430,GROUND+26,1.0)
    if not go: return s
    if x is not None:
        s+=rickshaw(x,t,1)
    return s

# ---------------------------------------------------------------- the house, ready to use
SKY={'night':'#1b2444','dusk':'#d98a6a','day':'#bfe0e6','dawn':'#f0c9a8','rain':'#5a6a86'}
DAYSTREET='<rect x="102" y="250" width="110" height="130" fill="#e4cfa2"/><path d="M96,252 l14,-18 h100 l12,18z" fill="#b5633f"/><rect x="126" y="286" width="26" height="30" fill="#4b4a52"/><rect x="250" y="270" width="112" height="110" fill="#c9d7c4"/><rect x="286" y="296" width="26" height="30" fill="#4b4a52"/><path d="M224,374 Q228,300 222,236" stroke="#77563c" stroke-width="8" fill="none"/><ellipse cx="222" cy="222" rx="46" ry="34" fill="#8fae5c"/><ellipse cx="200" cy="236" rx="30" ry="22" fill="#6f8f49"/>'
def room(when='night',clock=(9,0),calendar=None,fan=True,door=None,curtain=False,out=None,blackout=False):
    """the front room: window, cot (seat people with floor=False, y=560), door, clock, calendar=('MAY','18'). fan=False hides it: draw fan_at() yourself. blackout: no lights in the street either"""
    if out is None and when in('night','rain'): out=nightstreet(); out=re.sub('#f2b957','#1a2340',out).replace('fill="#ffd68a"','fill="#48527a"').replace('r="26" fill="#ffc861"','r="1" fill="#48527a"') if blackout else out
    return room_(SKY.get(when,when),out if out is not None else DAYSTREET,clock,calendar,door or ('#241c19' if when in('night','rain','dusk') else '#d9e6cf'),curtain,fan=False)+(fan_at(0) if fan is True else '')
def fan_at(turn,blur=0.,x=480,k=1.):
    """the ceiling fan. turn: radians turned so far; blur 0 still .. 1 full speed"""
    s=f'<g transform="translate({x-480*k:.1f},0) scale({k})"><path d="M480,0 v46" stroke="#6b6b63" stroke-width="7"/><path d="M470,0 h20 l-4,14 h-12z" fill="#8b8a7e"/>'
    if blur>.05: s+=f'<ellipse cx="480" cy="55" rx="186" ry="14" fill="#8b8a7e" opacity="{.22*blur:.2f}"/>'
    for g,o in ((-.32,.16*blur),(-.16,.28*blur),(0,.92)):
        if o<.02: continue
        for j in range(3):
            q=turn+g+j*2.094; c,z=math.cos(q),math.sin(q); s+=f'<path d="M{480+20*c:.1f},{53+z*2:.1f} L{480+184*c:.1f},{47+z*11:.1f} Q{480+192*c:.1f},{54+z*11:.1f} {480+182*c:.1f},{61+z*11:.1f} L{480+20*c:.1f},{61+z*2:.1f}z" fill="#9b8f76" opacity="{o:.2f}"/>'
    return s+'<path d="M456,54 q24,-14 48,0 v8 q-24,16 -48,0z" fill="#77705f"/><ellipse cx="480" cy="53" rx="24" ry="7" fill="#a59c84"/></g>'
def tubelight(on=1.): return CA.Fx(f'<ellipse cx="748" cy="112" rx="230" ry="120" fill="url(#lg)" opacity="{on:.2f}"/><rect x="674" y="98" width="148" height="7" rx="3.5" fill="#ffffff" opacity="{on:.2f}"/>') if on>.02 else ''
def stars(n,w,h,seed,t,y0=0):
    r=random.Random(seed); return ''.join(f'<circle cx="{r.uniform(0,w):.0f}" cy="{y0+r.uniform(0,1)**1.4*h:.0f}" r="{r.choice((1.5,1.8,2.2,3.0))}" fill="#fff6dc" opacity="{.55+.45*math.sin(t*r.uniform(1,3)+i):.2f}"/>' for i in range(n))
def terrace(t,when='night',moon=(930,140),dark_city=True):
    """the open roof. Floor from y=560 to 900: lay mats, seat people at y 640-840"""
    n=when=='night'; c=dict(night=('#131a38','#3a4170','#2a2f52','#1f2443','#8f86a0','#7a728f','#a59bb0'),dawn=('#8aa6c4','#f6cfa2','#a99aa0','#94889a','#d9c3a0','#c4ab86','#e6d3b2'),day=('#a9d3e0','#eef0dc','#d9c9a4','#c9b792','#dcc79c','#c9b184','#ecdab4'))[when]; r=random.Random(9)
    s=DEF2+f'<defs><linearGradient id="tsky" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{c[0]}"/><stop offset="1" stop-color="{c[1]}"/></linearGradient></defs><rect width="1200" height="900" fill="url(#tsky)"/>'
    if n: s+=stars(90,1200,380,3,t)
    if n and moon: s+=CA.Fx(f'<circle cx="{moon[0]}" cy="{moon[1]}" r="190" fill="url(#lg)" opacity=".42"/>')+f'<circle cx="{moon[0]}" cy="{moon[1]}" r="44" fill="#fdf2cf"/><circle cx="{moon[0]-12}" cy="{moon[1]-8}" r="9" fill="#ead9ab"/><circle cx="{moon[0]+14}" cy="{moon[1]+12}" r="6" fill="#ead9ab"/>'
    if when=='dawn': s+='<circle cx="860" cy="430" r="60" fill="#fff0c2"/>'
    x=-30
    while x<1220:
        w=r.uniform(70,150); h=r.uniform(300,410); s+=f'<rect x="{x:.0f}" y="{h:.0f}" width="{w:.0f}" height="260" fill="{c[2] if r.random()<.5 else c[3]}"/>'; lit=n and not dark_city
        if r.random()<.6: s+=f'<rect x="{x+w*.35:.0f}" y="{h+26:.0f}" width="17" height="21" fill="{"#f2b957" if lit else dark(c[3],.75)}"/>'
        if r.random()<.4: s+=aerial(x+w*.6,h,.42,r.uniform(-6,6),dark(c[3],.7))
        x+=w+r.uniform(-6,10)
    # the room at the head of the stairs, a water tank, the parapet, the floor
    s+=f'<rect x="-20" y="250" width="250" height="330" fill="{c[4]}"/><rect x="-20" y="236" width="270" height="22" fill="{c[6]}"/><rect x="92" y="350" width="104" height="230" fill="{dark(c[5],.45)}"/><path d="M196,350 l44,16 v222 l-44,-8z" fill="#4f7f86"/><path d="M204,372 l28,10 v80 l-28,-4z M204,478 l28,4 v84 l-28,-4z" fill="none" stroke="#2c4a50" stroke-width="3"/>'
    s+=f'<rect x="20" y="150" width="130" height="88" rx="8" fill="{dark(c[5],.8)}"/><path d="M20,176 h130 M20,204 h130" stroke="{dark(c[5],.6)}" stroke-width="4"/>'
    s+=f'<rect x="230" y="470" width="990" height="98" fill="{c[4]}"/><rect x="224" y="456" width="1000" height="22" fill="{c[6]}"/>'+''.join(f'<path d="M{262+i*50},500 v40" stroke="{dark(c[5],.75)}" stroke-width="11"/>' for i in range(19))+f'<path d="M0,566 H1200 V900 H0z" fill="{c[5]}"/><path d="M0,568 H1200" stroke="{dark(c[5],.6)}" stroke-width="5"/>'
    s+=''.join(f'<path d="M0,{y} H1200" stroke="{dark(c[5],.82)}" stroke-width="3"/>' for y in(630,710,810))+''.join(f'<path d="M{600+i*110},568 L{600+i*215},900" stroke="{dark(c[5],.82)}" stroke-width="3"/>' for i in range(-6,7))
    s+=''.join(f'<ellipse cx="{r.uniform(0,1200):.0f}" cy="{r.uniform(590,890):.0f}" rx="{r.uniform(50,130):.0f}" ry="{r.uniform(10,22):.0f}" fill="url(#pt{i%2})"/>' for i in range(10))+aerial(1090,470,1.35,2.5*math.sin(t*.7),dark(c[3],.6))
    return s+f'<path d="M1086,330 Q940,400 700,372 T230,300" stroke="{dark(c[3],.6)}" stroke-width="3" fill="none"/>'
def mat(x,y,w,h=70,c='#3a6e5c',edge='#d9b75a'):
    """a woven mat on the floor, seen at a slant; x,y is its near left corner"""
    k=h*.35; return f'<path d="M{x+4},{y+6} L{x+k+4},{y-h+6} H{x+w-k+8} L{x+w+8},{y+6}z" fill="#1c0f16" opacity=".22"/><path d="M{x},{y} L{x+k:.0f},{y-h} H{x+w-k:.0f} L{x+w},{y}z" fill="{c}"/><path d="M{x+7},{y-9} H{x+w-7}" stroke="{edge}" stroke-width="6"/><path d="M{x+k+2:.0f},{y-h+7} H{x+w-k-2:.0f}" stroke="{edge}" stroke-width="4"/>'+''.join(f'<path d="M{x+w*u:.0f},{y-14} L{lr(x+k,x+w-k,u):.0f},{y-h+11}" stroke="{dark(c,.8)}" stroke-width="2"/>' for u in [i/14 for i in range(1,14)])
def handfan(x,y,a=0,k=1.,c='#d8b25a'): return f'<g transform="translate({x:.1f},{y:.1f}) rotate({a:.1f}) scale({k})"><path d="M0,34 V-6" stroke="#7a4e2a" stroke-width="7" stroke-linecap="round"/><path d="M0,0 C-46,-6 -50,-66 0,-74 C50,-66 46,-6 0,0z" fill="{c}"/><path d="M0,-2 V-70 M0,-4 L-26,-56 M0,-4 L26,-56 M0,-4 L-37,-34 M0,-4 L37,-34" stroke="{dark(c,.65)}" stroke-width="2.4" fill="none"/><path d="M-41,-40 Q0,-86 41,-40" stroke="#b8443a" stroke-width="5" fill="none"/></g>'
def lantern(x,y,k=1.,t=0.): return f'<g transform="translate({x},{y}) scale({k})"><path d="M-22,0 h44 v-10 h-44z M-16,-62 h32 l-5,-14 h-22z" fill="#7d3a2c"/><path d="M-15,-10 q-11,-26 0,-52 h30 q11,26 0,52z" fill="#ffe6a8"/><path d="M0,-18 q-{8+1.2*math.sin(t*9):.1f},-14 0,{-30-2*math.sin(t*7):.1f} q{8+1.2*math.sin(t*8):.1f},16 0,{30+2*math.sin(t*7):.1f}z" fill="#f08a2a"/><path d="M-20,-14 Q-34,-60 0,-104 Q34,-60 20,-14" stroke="#5a3a2a" stroke-width="4" fill="none"/></g>'
def transistor(x,y,k=1.): return f'<g transform="translate({x},{y}) scale({k})"><path d="M36,-46 L84,-104" stroke="#b9b4a8" stroke-width="3.5"/><rect x="-46" y="-50" width="92" height="50" rx="6" fill="#8c2f2a"/><rect x="-40" y="-44" width="48" height="38" rx="3" fill="#e8dcbc"/>'+''.join(f'<path d="M-37,{-39+i*6} h42" stroke="#a8874e" stroke-width="2"/>' for i in range(6))+'<circle cx="27" cy="-30" r="10" fill="#f1e3bd"/><path d="M27,-30 l5,-6" stroke="#a02a22" stroke-width="2.4"/><circle cx="20" cy="-10" r="4" fill="#3c2419"/><circle cx="34" cy="-10" r="4" fill="#3c2419"/><path d="M-34,-50 q34,-24 66,0" stroke="#5a3a28" stroke-width="5" fill="none"/></g>'
