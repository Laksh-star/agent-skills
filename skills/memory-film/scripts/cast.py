"""The people. Every joint is on a spring, so poses can change suddenly and the body follows.
Use the friendly calls at the end: sitting(), standing(), fromback(), asleep(). Add your own family with add_person()."""
import math,random
CLK=0.0; SC=0                      # the scene clock and scene number, set by film.py
SKIN=['#c08a5e','#a9724a','#cf9c72','#96643f']
SHADE=['#9a6540','#83512f','#ad7850','#734626']
DEFS='''<defs><radialGradient id="blush"><stop offset="0" stop-color="#d9583c" stop-opacity=".42"/><stop offset="1" stop-color="#d9583c" stop-opacity="0"/></radialGradient>
<linearGradient id="sdn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1420" stop-opacity="0"/><stop offset=".45" stop-color="#2a1420" stop-opacity="0"/><stop offset="1" stop-color="#2a1420" stop-opacity=".30"/></linearGradient>
<linearGradient id="ssd" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff4d8" stop-opacity=".20"/><stop offset=".45" stop-color="#2a1420" stop-opacity="0"/><stop offset="1" stop-color="#2a1420" stop-opacity=".26"/></linearGradient>
<linearGradient id="fdn" x1="0" y1="0" x2="0" y2="1"><stop offset=".35" stop-color="#7a2a14" stop-opacity="0"/><stop offset="1" stop-color="#7a2a14" stop-opacity=".26"/></linearGradient><radialGradient id="grd"><stop offset="0" stop-color="#150a14" stop-opacity=".5"/><stop offset=".6" stop-color="#150a14" stop-opacity=".28"/><stop offset="1" stop-color="#150a14" stop-opacity="0"/></radialGradient>
<pattern id="chk" width="14" height="14" patternUnits="userSpaceOnUse"><path d="M7,0 V14 M0,7 H14" stroke="#fff" stroke-opacity=".42" stroke-width="1.6"/><path d="M1,0 V14 M0,1 H14" stroke="#1d2a18" stroke-opacity=".35" stroke-width="1.6"/></pattern>
<pattern id="str" width="10" height="13" patternUnits="userSpaceOnUse"><rect width="10" height="5.5" fill="#f3e3d0" fill-opacity=".85"/></pattern>
<pattern id="dot" width="13" height="13" patternUnits="userSpaceOnUse"><circle cx="3.5" cy="3.5" r="1.7" fill="#fff" fill-opacity=".72"/><circle cx="10" cy="10" r="1.7" fill="#fff" fill-opacity=".72"/></pattern>
<pattern id="btt" width="17" height="17" patternUnits="userSpaceOnUse"><path d="M5,3 q3,3 0,6 q-3,-3 0,-6z M13,11 q3,3 0,6 q-3,-3 0,-6z" fill="#f0c65a" fill-opacity=".85"/></pattern>
<pattern id="pin" width="9" height="9" patternUnits="userSpaceOnUse"><path d="M4.5,0 V9" stroke="#46566b" stroke-opacity=".34" stroke-width="1.3"/></pattern></defs>'''
def cl(v,a,b): return min(b,max(a,v))
def lr(a,b,u): return a+(b-a)*u
def ss(a,b,t): t=cl((t-a)/(b-a),0,1); return t*t*(3-2*t)
def h_(s): 
    v=7
    for ch in s: v=(v*131+ord(ch))%1000003
    return v
# ---------------------------------------------------------------- motion: every joint is on a spring
ST={}
def sm(key,name,target,hz=4.,z=.6):
    """follow the target like a body would: late, and slightly past it"""
    d=ST.setdefault(key,{}); q=d.get(name)
    if q is None or CLK<q[2]-1e-6 or CLK-q[2]>.3: d[name]=[target,0.,CLK]; return target
    dt=CLK-q[2]
    if dt<1e-6: return q[0]
    n=max(1,int(dt/.005)); h=dt/n; w=2*math.pi*hz; x,v=q[0],q[1]
    for _ in range(n): v+=(w*w*(target-x)-2*z*w*v)*h; x+=v*h
    d[name]=[x,v,CLK]; return x
def vel(key,name): return ST.get(key,{}).get(name,[0,0,0])[1]
def lidof(ph,forced):
    p=2.7+(ph*7.3)%1.9; u=(CLK+ph*3.1)%p; b=math.exp(-((u-.14)/.055)**2)
    if int((CLK+ph*3.1)/p)%4==1: b=max(b,math.exp(-((u-.42)/.05)**2))
    return b
def sacc(ph,ax):
    n=int(CLK/1.45+ph*2.3+ax*.5); return ((h_(f'{n}{ax}{ph:.2f}')%100)/50-1)
# ---------------------------------------------------------------- pen helpers
def spl(p,closed=False,t=.5):
    n=len(p); s=f'M{p[0][0]:.1f},{p[0][1]:.1f}'
    for i in range(n if closed else n-1):
        a=p[(i-1)%n] if closed or i>0 else p[i]; b=p[i]; c=p[(i+1)%n]; d=p[(i+2)%n] if closed or i+2<n else c; k=t/3*1.0*2/2
        s+=f' C{b[0]+(c[0]-a[0])*k:.1f},{b[1]+(c[1]-a[1])*k:.1f} {c[0]-(d[0]-b[0])*k:.1f},{c[1]-(d[1]-b[1])*k:.1f} {c[0]:.1f},{c[1]:.1f}'
    return s+('z' if closed else '')
def cat(p,m=5):
    o=[]; n=len(p)
    for i in range(n-1):
        a=p[max(0,i-1)]; b=p[i]; c=p[i+1]; d=p[min(n-1,i+2)]
        for j in range(m):
            f=j/m; o.append(tuple(.5*(2*b[q]+(c[q]-a[q])*f+(2*a[q]-5*b[q]+4*c[q]-d[q])*f*f+(3*b[q]-a[q]-3*c[q]+d[q])*f**3) for q in range(len(b))))
    return o+[p[-1]]
def tube(p,fill,extra='',cap=(1,1)):
    """a limb: points (x,y,width), drawn as a tapering outline"""
    q=cat(p,5); L=[]; R=[]; n=len(q)
    for i,(x,y,w) in enumerate(q):
        a=q[max(0,i-1)]; b=q[min(n-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy) or 1; nx,ny=-dy/d,dx/d; L.append((x+nx*w/2,y+ny*w/2)); R.append((x-nx*w/2,y-ny*w/2))
    w0,w1=q[0][2]/2,q[-1][2]/2
    s='M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in L)+(f' A{w1:.1f},{w1:.1f} 0 0 0 {R[-1][0]:.1f},{R[-1][1]:.1f}' if cap[1] else f' L{R[-1][0]:.1f},{R[-1][1]:.1f}')+' L'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in R[::-1])+(f' A{w0:.1f},{w0:.1f} 0 0 0 {L[0][0]:.1f},{L[0][1]:.1f}' if cap[0] else '')+'z'
    return f'<path d="{s}" fill="{fill}" {extra}/>'
def Fx(q): return '<!--F-->'+q+'<!--E-->'
import re
PAT=re.compile(r'<path d="[^"]*" fill="url\(#(?:chk|str|dot|btt|pin)\)"/>')
def plain(q):
    """the drawing without its fine marks: what the broad pen traces"""
    return PAT.sub('',re.sub(r'<!--L-->.*?<!--l-->','',re.sub(r'<!--F-->.*?<!--E-->','',q,flags=re.S),flags=re.S))
def line(p,w,c='#3a2020',o=.5): return f'<!--L--><path d="{spl(p)}" stroke="{c}" stroke-opacity="{o}" stroke-width="{w}" fill="none" stroke-linecap="round"/><!--l-->'
def el(x,y,a,b,c,r=0,o=1): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a:.1f}" ry="{b:.1f}" fill="{c}"'+(f' transform="rotate({r:.1f} {x:.1f} {y:.1f})"' if r else '')+(f' opacity="{o:.2f}"' if o<1 else '')+'/>'
# ---------------------------------------------------------------- who is who (the shirt colour names the person)
BASE=dict(face=1.,jaw=24,chin=36,ear=1.,eye=1.,brow=2.6,nose=1.,hs='side',build=1.,top='shirt',pat=None,r=28,bag=0,lash=0,stub=0,neck=1.)
WHO={
'#e0a02e':dict(hs='mop',top='shirt',r=33,jaw=22,chin=33,eye=1.22,nose=.8,ear=1.15,brow=2.8,shorts=1),
'#4f9a94':dict(hs='plaits',top='frock',pat='dot',r=32,jaw=20,chin=33,eye=1.24,nose=.72,lash=1,brow=2.0),
'#c8d2d6':dict(hs='oiled',top='shirt',r=31,face=.93,jaw=19,chin=35,eye=1.15,nose=.9,ear=1.4,build=.9,shorts=1),
'#9c4f7d':dict(hs='curly',top='tee',pat='str',r=33,face=1.05,jaw=25,chin=33,eye=1.08,nose=.85,build=1.2,shorts=1,brow=3.0),
'#e8e2d2':dict(hs='side',top='shirt',pat='pin',pen=1,jaw=25,chin=38,nose=1.12,brow=3.4,build=1.04,tash='brush'),
'#7d2f4b':dict(hs='bun',top='saree',pat='btt',jaw=20,chin=36,eye=1.1,lash=1,brow=2.0,gajra=1),
'#e9e4da':dict(hs='granbun',top='saree',jaw=19,chin=35,face=.96,brow=1.8,nose=1.05,wr=1,build=.92,glass=1),
'#6f8a4c':dict(hs='receding',top='shirt',pat='chk',jaw=27,chin=36,face=1.06,nose=1.2,brow=3.4,build=1.14,tash='thick'),
'#355a86':dict(hs='bun',top='saree',jaw=22,chin=35,face=1.05,eye=1.04,lash=1,brow=2.0,build=1.12,pat='dot'),
'#7a4a8c':dict(hs='bunlow',top='saree',jaw=18,chin=37,face=.94,eye=1.1,lash=1,brow=1.9,build=.92,pat='btt'),
'#9a5a1e':dict(hs='bunlow',top='saree',jaw=23,chin=35,face=1.03,lash=1,brow=2.1,nose=1.1,build=1.06),
'#5a2f3a':dict(hs='bun',top='saree',jaw=19,chin=36,lash=1,eye=1.08,brow=1.9,build=.96,pat='dot',gajra=1),
'#2f6d54':dict(hs='bun',top='saree',jaw=20,chin=36,lash=1,eye=1.05,brow=2.,build=1.,pat='btt'),
'#a03c5a':dict(hs='bunlow',top='saree',jaw=20,chin=36,lash=1,eye=1.05,brow=2.,build=.95),
'#a9b8c4':dict(hs='bald',top='kurta',jaw=22,chin=37,nose=1.2,brow=3.0,wr=1,build=.96,glass=1),
'#8c5140':dict(hs='wavy',top='shirt',jaw=26,chin=37,nose=1.15,brow=3.4,build=1.05,tash='thick'),
'#efe3c2':dict(hs='sidegrey',top='kurta',jaw=23,chin=38,nose=1.2,brow=3.2,wr=1,build=1.,glass=1,tash='brush'),
'#8f8458':dict(hs='oiled',top='shirt',pen=1,jaw=22,chin=38,face=.95,nose=1.15,brow=3.,build=.95,tash='thin'),
'#d6cdb8':dict(hs='wavy',top='kurta',jaw=24,chin=38,nose=1.1,brow=3.2,build=1.,tash='thin'),
'#e6dcc4':dict(hs='side',top='kurta',jaw=24,chin=38,nose=1.1,brow=3.2,build=1.,tash='brush'),
'#5f86a8':dict(hs='side',top='shirt',pen=1,jaw=25,chin=38,nose=1.12,brow=3.4,build=1.04,tash='brush'),
'#7d93ad':dict(hs='sidegrey',top='shirt',jaw=25,chin=37,nose=1.1,brow=3.0,wr=.7,build=1.05,glass=1),
}
def who(c1,kind): 
    d=dict(BASE); 
    if kind in('boy','girl'): d['r']=32
    if kind=='woman': d.update(top='saree',hs='bun',lash=1,brow=2.,jaw=20)
    if kind=='girl': d.update(top='frock',hs='plaits',lash=1)
    d.update(WHO.get(c1,{})); return d
def hx6(c): return '#'+''.join(q*2 for q in c[1:]) if len(c)==4 else c
def dark(c,f=.72):
    c=hx6(c); return '#%02x%02x%02x'%tuple(int(int(c[i:i+2],16)*f) for i in(1,3,5))
def light(c,f=.35):
    c=hx6(c); return '#%02x%02x%02x'%tuple(int(int(c[i:i+2],16)*(1-f)+255*f) for i in(1,3,5))
# ---------------------------------------------------------------- the head, turning in space
def headL(W,sk,shd,hair,yaw,pit,ex,ey,mo,mw,mc,lid,br,ba,sw=0.,squint=0.,tash=False,glass=False,bindi=False,back=False,far=True):
    """local units, centre 0,0, head about 34 high each way. yaw/pit -1..1"""
    f=W['face']; J,C=W['jaw'],W['chin']; hs=W['hs']; s=''; Y=yaw*8.5; hl=light(hair,.22); hd=dark(hair,.6)
    fx=yaw*9.5; fy=-pit*5.5
    sq=lambda sx: 1-.30*max(0,yaw*sx)                     # the far side narrows
    lx=lambda x: (x*f)*(1-.10*max(0,yaw*(1 if x>0 else -1)))+yaw*2.2*(1-abs(x)/40)
    # ---- behind the head
    if hs in('bun','granbun'): bx=-yaw*17+sw*.4; s+=el(bx+ (6 if abs(yaw)<.2 else 0),-20 if hs=='bun' else -26,17,14,hair)+line([(bx-6,-27),(bx+4,-31),(bx+13,-26)],1.6,hl,.8)
    if hs=='bunlow': s+=el(-yaw*20+15+sw*.5,24,15,14,hair)+line([(-yaw*20+8,20),(-yaw*20+15,14),(-yaw*20+24,20)],1.6,hl,.8)
    if hs in('bun','bunlow','granbun'): s+=f'<path d="{spl([(lx(-35),6),(lx(-36),-14),(lx(-25),-38),(yaw*2,-45),(lx(25),-38),(lx(36),-14),(lx(35),6),(lx(27),24),(0,30),(lx(-27),24)],1)}" fill="{hair}"/>'
    if W.get('gajra'): s+=''.join(el(-yaw*17+6+17*math.cos(a)+sw*.4,-20+13*math.sin(a),4.2,3.8,'#fff8e6') for a in [i*.62+2.6 for i in range(9)])
    if hs=='plaits':
        for sx in(-1,1):
            x0=lx(30*sx); q=[(x0-3*sx,4,15),(x0+7*sx+sw*.5,26,14),(x0+7*sx+sw*1.2,48,13),(x0+4*sx+sw*2.1,68,10)]; s+=tube(q,hair)
            for i in range(5): u=.18+i*.17; xx=lr(x0,x0+6*sx,u)+sw*2*u*u; yy=lr(8,66,u); s+=line([(xx-6,yy-3),(xx,yy+3),(xx+6,yy-3)],1.5,hl,.75)
            x,y=q[-1][0],70; s+=f'<path d="M{x:.1f},{y} q-13,-9 -14,2 q1,10 14,-1 q13,-9 14,2 q-1,10 -14,-1z M{x-2:.1f},{y+1} l-5,13 l5,-3z M{x+2:.1f},{y+1} l6,12 l-6,-2z" fill="#d23b34"/>'
        s+=f'<path d="{spl([(lx(-34),8),(lx(-36),-14),(lx(-24),-38),(yaw*2,-44),(lx(24),-38),(lx(36),-14),(lx(34),8),(0,20)],1)}" fill="{hair}"/>'
    # ---- ears
    for sx in(-1,1):
        hid=yaw*sx
        if hid>.5: continue
        exx=sx*(32.5*f)+ (yaw*2.5 if hid<0 else -yaw*7); ea=W['ear']; s+=el(exx,4+fy*.3,6.4*ea,9.4*ea,sk,sx*10)+Fx(f'<path d="M{exx+sx*1.5-2:.1f},{-1+fy*.3:.1f} q{sx*5:.1f},4 {sx*.8:.1f},10" stroke="{shd}" stroke-width="1.7" fill="none"/>')
        if W['lash']: s+=el(exx-sx*.6,14.5*ea,2.4,2.9,'#f0c04a')+el(exx-sx*.6+sw*.35,19.5*ea,1.7,2.4,'#f0c04a')
    # ---- the face
    P=[(yaw*2,-39),(lx(22),-34),(lx(32),-14),(lx(31.5),6),(lx(J+3.5)+yaw*1.5,23+fy*.1),(10*f+yaw*5,C),( -10*f+yaw*5,C),(lx(-J-3.5)+yaw*1.5,23+fy*.1),(lx(-31.5),6),(lx(-32),-14),(lx(-22),-34)]
    drop=mo*4.5; P=[(x,y+(drop if i in(5,6) else drop*.35 if i in(4,7) else 0)) for i,(x,y) in enumerate(P)]
    fp=spl(P,1); s+=f'<path d="{fp}" fill="{sk}"/><path d="{fp}" fill="url(#fdn)"/>'
    if back: 
        return s+f'<path d="{spl([(-35,10),(-37,-12),(-24,-40),(0,-46),(24,-40),(37,-12),(35,10),(20,30),(0,33),(-20,30)],1)}" fill="{hair}"/>'+line([(-14,-30),(-4,-36),(10,-34)],2,hl,.7)
    kid=W['r']>30; i0=len(s)
    for sx in(-1,1): s+=f'<ellipse cx="{sx*17*f*sq(sx)+fx*.8:.1f}" cy="{15+fy*.7-mc*1.2:.1f}" rx="{(10 if kid else 8)*sq(sx):.1f}" ry="{7.5 if kid else 6}" fill="url(#blush)"/>'
    # ---- eyes: white, iris, lids. The lid rides on the eye.
    E=W['eye']
    for sx in(-1,1):
        cx=sx*13.4*f*sq(sx)+fx; cy=2.5+fy; w=8.0*E*sq(sx); hh=6.1*E*(1+.18*max(0,br)-.30*squint); L=cl(lid,0,1); top=cy-hh*(1-L*1.75); bot=cy+hh*(.78-.42*squint)
        if L<.8:
            s+=f'<path d="M{cx-w:.1f},{cy+.8:.1f} Q{cx-w*.45:.1f},{top-1.4:.1f} {cx+.1*w:.1f},{top-.6:.1f} Q{cx+w*.7:.1f},{top:.1f} {cx+w:.1f},{cy+.8:.1f} Q{cx+w*.4:.1f},{bot+1.6:.1f} {cx-.2*w:.1f},{bot+1.2:.1f} Q{cx-w*.75:.1f},{bot:.1f} {cx-w:.1f},{cy+.8:.1f}z" fill="#fbf4e6"/>'
            ir=4.5*E*(1.06 if kid else 1); ix=cx+cl(ex,-1.25,1.25)*w*.40; iy=cy+.1-cl(ey,-1,1)*hh*.34; vis=cl((bot-top)/(2*ir),.15,1)
            s+=el(ix,iy+(1-vis)*1.0,ir*.93,ir*min(1,vis*1.12),'#4a2a18')+el(ix,iy+(1-vis)*1.0,ir*.56,ir*.56*min(1,vis*1.2),'#170c0a')+(el(ix+ir*.34,iy-ir*.38,ir*.28,ir*.3,'#ffffff') if vis>.5 else '')
        ty=top if L<.8 else cy+2.4
        s+=f'<path d="M{cx-w-.8:.1f},{cy+1.0:.1f} Q{cx-w*.4:.1f},{ty-2.0:.1f} {cx+.1*w:.1f},{ty-1.0:.1f} Q{cx+w*.72:.1f},{ty-.3:.1f} {cx+w+.6:.1f},{cy+1.0:.1f}" stroke="#23130f" stroke-width="{3.0 if W["lash"] else 2.3}" fill="none" stroke-linecap="round"/>'
        if W['lash']: s+=f'<path d="M{cx+sx*w:.1f},{cy+.6:.1f} l{sx*3.6:.1f},-2.6" stroke="#23130f" stroke-width="2.2" stroke-linecap="round"/>'
        if W.get('wr'): s+=line([(cx-w*.7,bot+3.4),(cx,bot+5.4),(cx+w*.7,bot+3.6)],1.1,shd,.8)+line([(cx+sx*(w+3),cy-1),(cx+sx*(w+7),cy-3)],1,shd,.7)+line([(cx+sx*(w+3),cy+3),(cx+sx*(w+7),cy+4)],1,shd,.7)
        by=cy-hh-5.2-br*3.6; bw=9.6*sq(sx)*(.96 if kid else 1); inn,outr=(by-ba*2.6,by+1.6+ba*1.0); a=[(cx-sx*bw*.95,inn+1.2,W['brow']*1.05),(cx-sx*bw*.1,by-1.9,W['brow']*1.25),(cx+sx*bw,outr+.9,W['brow']*.45)]; s+=tube(a,hair if hair!='#1c1614' else '#1f1512')
    # ---- nose
    n=W['nose']; nx=fx*1.35; ny=12+fy*.95; sd=1 if yaw>=0 else -1
    s+=f'<path d="M{nx+sd*1.5*n:.1f},{ny-8.5*n:.1f} Q{nx+sd*(5.4+abs(yaw)*2.4)*n:.1f},{ny-.6:.1f} {nx+sd*(4.0+abs(yaw)*2)*n:.1f},{ny+1.8*n:.1f} Q{nx+sd*1.2:.1f},{ny+3.9*n:.1f} {nx-sd*3.6*n:.1f},{ny+1.5*n:.1f}" stroke="{shd}" stroke-width="2.0" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    if W['lash'] and not kid: s+=el(nx-sd*5,ny+.4,1.25,1.25,'#ffe28a')
    # ---- mouth
    mx=fx*1.05; my=22.5+fy*.8; w=9.8*mw*(1-.18*abs(yaw)); cu=mc*3.6; 
    if mo>.12:
        o=mo*12; tp=my-cu*.75
        s+=f'<path d="M{mx-w:.1f},{tp:.1f} Q{mx:.1f},{my-1.2+cu*.35:.1f} {mx+w:.1f},{tp:.1f} Q{mx+w*.82:.1f},{my+o*.9:.1f} {mx:.1f},{my+o+cu*.2:.1f} Q{mx-w*.82:.1f},{my+o*.9:.1f} {mx-w:.1f},{tp:.1f}z" fill="#5a1a1c" stroke="#7c3428" stroke-width="1.5" stroke-linejoin="round"/>'
        if mc>.35: s+=f'<path d="M{mx-w*.82:.1f},{tp+1.0:.1f} Q{mx:.1f},{my-.4+cu*.35:.1f} {mx+w*.82:.1f},{tp+1.0:.1f} L{mx+w*.68:.1f},{tp+3.0+o*.15:.1f} Q{mx:.1f},{my+2.8+cu*.35:.1f} {mx-w*.68:.1f},{tp+3.0+o*.15:.1f}z" fill="#fffaf0"/>'
        s+=el(mx,my+o*.80,w*.46,o*.22,'#c9605a')
    else:
        lip='#a8433c' if (W['lash'] and not kid) else '#7a3a2a'
        s+=f'<path d="M{mx-w*.86:.1f},{my-cu*.72:.1f} Q{mx-w*.3:.1f},{my+cu*.55:.1f} {mx:.1f},{my+cu*.6:.1f} Q{mx+w*.3:.1f},{my+cu*.55:.1f} {mx+w*.86:.1f},{my-cu*.72:.1f}" stroke="{lip}" stroke-width="{2.6 if W["lash"] and not kid else 2.2}" fill="none" stroke-linecap="round"/>'+line([(mx-3.4,my+5.0+cu*.4),(mx,my+6.0+cu*.4),(mx+3.4,my+5.0+cu*.4)],1.4,shd,.65)
        if mc>.7: s+=''.join(line([(mx+sx*(w*.86+1.4),my-cu*.72-2),(mx+sx*(w*.86+2.8),my-cu*.72+.4),(mx+sx*(w*.86+1.6),my-cu*.72+2.4)],1.2,shd,.7) for sx in(-1,1))
    if W.get('wr'): s+=''.join(line([(nx+sx*7.5*sq(sx),ny+1),(mx+sx*(w+3.6),my-4),(mx+sx*(w+4),my+2)],1.3,shd,.75) for sx in(-1,1))+line([(fx-11,-18+fy),(fx,-19.5+fy),(fx+11,-18+fy)],1.1,shd,.6)+line([(fx-8,-23+fy),(fx+1,-24+fy),(fx+9,-23+fy)],1.0,shd,.5)
    tk=W.get('tash') if tash else None
    if tash and not tk: tk='brush'
    if tk:
        b={'brush':(11.5,5.4,1.6),'thick':(14,7.2,3.2),'thin':(10.5,3.2,.8)}[tk]; tw,th,dr=b; ty=my-4.6-cu*.35-mo*1.2; tw*=(1-.12*abs(yaw))
        s+=f'<path d="M{mx:.1f},{ty-th*.45:.1f} Q{mx-tw*.55:.1f},{ty-th*.95:.1f} {mx-tw:.1f},{ty+dr:.1f} Q{mx-tw*.5:.1f},{ty+th*.62:.1f} {mx:.1f},{ty+th*.30:.1f} Q{mx+tw*.5:.1f},{ty+th*.62:.1f} {mx+tw:.1f},{ty+dr:.1f} Q{mx+tw*.55:.1f},{ty-th*.95:.1f} {mx:.1f},{ty-th*.45:.1f}z" fill="{hair}"/>'
    s=s[:i0]+Fx(s[i0:])
    # ---- hair in front
    H=lambda pts: f'<path d="{spl(pts,1)}" fill="{hair}"/>'
    T=[(lx(-34),0),(lx(-36),-17),(lx(-26),-38),(yaw*2-4,-47),(lx(20),-43),(lx(34),-22),(lx(34),0)]; Yh=yaw*7; py=fy*.7
    if hs in('side','sidegrey','oiled'):
        s+=H(T+[(lx(31),-12+py),(lx(24)+Yh*.4,-22+py),(6+Yh,-21+py),(-12+Yh,-26+py),(-19+Yh*.7,-23+py),(lx(-28),-17+py),(lx(-31),-8+py)])+line([(-15+Yh,-26+py),(-17+Yh*.8,-36),(-13+Yh*.6,-43)],1.6,hd if hs!='oiled' else hl,.9)+line([(-6+Yh,-30+py),(6+Yh,-37),(20+Yh*.6,-34)],1.7,hl,.7)+line([(2+Yh,-26+py),(14+Yh,-31),(26+Yh*.4,-24)],1.5,hl,.55)
    elif hs=='mop':
        s+=H([(lx(-35),3),(lx(-38),-16),(lx(-29),-38),(-8+yaw*3+sw*.1,-49),(12+yaw*3,-47),(lx(30),-37),(lx(38),-16),(lx(35),3),(lx(31),-9+py),(lx(26)+Yh*.4,-19+py),(16+Yh,-14+py),(9+Yh,-23+py),(-1+Yh,-13+py),(-9+Yh,-23+py),(-19+Yh*.8,-14+py),(lx(-29),-18+py),(lx(-32),-7+py)])
        s+=f'<path d="M{4+yaw*3:.1f},-46 q{2+sw*.6:.1f},-15 {14+sw:.1f},-13 q-7,4 -6,14z" fill="{hair}"/>'+line([(-20+Yh*.5,-31),(-9+Yh*.6,-39),(4+Yh*.6,-40)],1.9,hl,.7)+line([(10+Yh,-38),(20+Yh*.5,-34),(27+Yh*.3,-26)],1.7,hl,.6)
    elif hs=='curly':
        s+=H([(lx(-34),0),(lx(-37),-18),(lx(-25),-38),(0,-45),(lx(25),-38),(lx(37),-18),(lx(34),0),(lx(29),-14+py),(12+Yh,-21+py),(-12+Yh,-21+py),(lx(-29),-14+py)])+''.join(el(lx(35*math.cos(a))+0,-14+31*math.sin(a),8.6,8,hair) for a in [math.pi+i*math.pi/9 for i in range(10)])+''.join(el(x+Yh,-21+py+q,6.6,5.6,hair) for x,q in((-20,2),(-9,-1),(3,0),(14,-1),(23,3)))+''.join(f'<path d="M{x+Yh*.6:.1f},{y} q4,-5 8,0 q-1,5 -5,3" stroke="{hl}" stroke-opacity=".7" stroke-width="1.5" fill="none"/>' for x,y in((-22,-33),(-8,-39),(8,-38),(20,-30),(-14,-27),(3,-29)))
    elif hs=='wavy':
        s+=H([(lx(-34),2),(lx(-37),-16),(lx(-29),-38),(-8,-49),(12,-50),(lx(30),-40),(lx(38),-18),(lx(34),2),(lx(31),-10+py),(lx(25)+Yh*.4,-22+py),(10+Yh,-26+py),(-4+Yh,-22+py),(-17+Yh*.8,-26+py),(lx(-29),-16+py),(lx(-31),-7+py)])+line([(-20+Yh*.5,-34),(-10+Yh*.5,-42),(0+Yh*.5,-36),(10+Yh*.5,-43),(22+Yh*.3,-35)],1.9,hl,.7)
    elif hs=='receding':
        s+=H([(lx(-34),2),(lx(-36),-16),(lx(-26),-37),(yaw*2,-44),(lx(26),-37),(lx(36),-16),(lx(34),2),(lx(31),-10+py),(lx(27),-24+py),(16+Yh,-34+py),(2+Yh,-30+py),(-14+Yh,-35+py),(lx(-26),-25+py),(lx(-31),-10+py)])+line([(-10+Yh,-36+py),(0+Yh,-40),(12+Yh*.6,-38)],1.6,hl,.6)
    elif hs=='bald':
        for sx in(-1,1): s+=H([(lx(33*sx),10),(lx(37*sx),-4),(lx(34*sx),-20),(lx(28*sx),-26),(lx(29*sx),-12),(lx(30*sx),2)])
        s+=line([(-12+yaw*4,-33),(-3+yaw*4,-36),(8+yaw*4,-34)],2.2,'#fff',.35)
    elif hs in('bun','bunlow','granbun','plaits'):
        for sx in(-1,1): s+=H([(yaw*4,-45),(lx(18*sx),-42),(lx(33*sx),-25),(lx(35*sx),-4),(lx(33*sx),8),(lx(30.5*sx),-3),(lx(26*sx),-15+py),(lx(14*sx)+Yh*.5,-26+py),(Yh*.9,-32+py)])
        s+=line([(yaw*4,-45),(Yh*.9,-31+py)],1.7,sk,.9)+''.join(line([(Yh*.8+sx*4,-35+py),(lx(19*sx),-29),(lx(29*sx),-13)],1.5,hl,.65) for sx in(-1,1))
        if hs=='plaits': s+=''.join(f'<path d="M{Yh+x:.1f},{-31+py:.1f} q{x*.25:.1f},8 {x*.6:.1f},12" stroke="{hair}" stroke-width="3" fill="none" stroke-linecap="round"/>' for x in(-7,-2,6))
        if not W.get('wr') and hs!='plaits': s+=line([(yaw*4,-42),(Yh*.9,-31+py)],2.6,'#c02a2a',.9)
    i0=len(s)
    if bindi: s+=el(fx*1.05,-11.5+fy,2.7,2.9,'#b3202a')
    if glass:
        for sx in(-1,1): s+=f'<ellipse cx="{sx*13.4*f*sq(sx)+fx:.1f}" cy="{3+fy:.1f}" rx="{11.6*sq(sx):.1f}" ry="11.2" fill="#e6f0f4" fill-opacity=".20" stroke="#6d4a30" stroke-width="1.7"/><path d="M{sx*13.4*f*sq(sx)+fx-6:.1f},{-2+fy:.1f} l5,-3.6" stroke="#fff" stroke-opacity=".8" stroke-width="1.6" stroke-linecap="round"/>'
        s+=f'<path d="M{fx-2:.1f},{2+fy:.1f} q2,-2.6 4,0" stroke="#6d4a30" stroke-width="1.8" fill="none"/>'
        for sx in(-1,1):
            if yaw*sx<.4: s+=f'<path d="M{sx*24.6*f*sq(sx)+fx:.1f},{1+fy:.1f} L{sx*31.5*f:.1f},{fy*.3:.1f}" stroke="#6d4a30" stroke-width="1.6"/>'
    s=s[:i0]+Fx(s[i0:])
    return s
def mouthof(m):
    """old smile codes -> open, width, curve"""
    if m>=2.5: return .95,.62,.1
    if m>=1.95: return .74,1.12,1.0
    return 0.,lr(.88,1.08,cl(m/1.5,0,1)),cl(m*.62,-1.0,1.0)
def face(key,W,ph,skin,hair,kind,look,smile,glass,tash,up,blink,scale,tilt=0.,back=False):
    """everything the head does by itself, on springs"""
    hy=sm(key,'yaw',cl(look/2.0,-1,1),1.9,.72); fast=sm(key,'eye',look+.30*sacc(ph,0),9.,1.)
    hp=sm(key,'pit',cl(up,-1,1.),2.3,.7); fup=sm(key,'eyu',up+.16*sacc(ph,1),9.,1.)
    yaw=cl(hy+.055*math.sin(CLK*.71+ph*4)+.03*math.sin(CLK*1.9+ph),-1,1); pit=cl(hp*.9+.05*math.sin(CLK*.53+ph*7),-1,1)
    o,w,c=mouthof(smile); o=sm(key,'mo',o,7.5,.62); w=sm(key,'mw',w,7.,.7); c=sm(key,'mc',c,5.,.8); sup=1. if smile>=2.5 else 0.
    b=sm(key,'br',sup*1.0+cl(up,0,1)*.45+(.35 if 1.95<=smile<2.5 else 0)-(.25 if smile<-.3 else 0),5.,.6); a=sm(key,'ba',(-.5 if smile<-.3 else 0)+sup*.2,4.,.8); sq=sm(key,'sq',.85 if 1.95<=smile<2.5 else cl((smile-.9)*.5,0,.35) if smile<1.95 else 0,5.,.8)
    lid=max(.06 if kind in('boy','girl') else .13,lidof(ph,0),sm(key,'bl',1.05 if blink else 0,14.,.9)); sw=cl(-vel(key,'yaw')*2.0-sm(key,'swt',tilt,1.6,.22)*.55,-11,11)
    return headL(W,SKIN[skin],SHADE[skin],hair,yaw,pit,(fast/2.2-hy*.55)*1.5,(fup-hp*.45),max(0,o),w,c,cl(lid,0,1),b,a,sw,cl(sq,0,1),tash,glass,kind in('woman','girl') and hair!='#c9c4bb',back)
def head(x,y,r,skin,hair,kind,look=0,smile=0,glass=False,tash=False,grey=False,up=0,blink=0):
    """the old call: a head alone (close-ups, the rickshaw, the children upside down)"""
    sid=SKIN.index(skin) if skin in SKIN else {'#b9835a':0,'#a8714a':1,'#c99468':2,'#96623f':3}.get(skin,0)
    W=who({'boy':'#e0a02e' if sid==0 else '#c8d2d6','man':'#e8e2d2' if hair=='#1c1614' and sid==1 else '#7d93ad' if hair!='#1c1614' else '#8c5140','woman':'#7d2f4b','girl':'#4f9a94'}[kind],kind); key=(SC,'h',kind,sid,round(r)); k=r/33.
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})">'+face(key,W,(h_(kind)+sid*17)%97/9.7,sid,hair if hair!='#1c1614' else '#241812',kind,look,smile,glass,tash,up,blink,k)+'</g>'
# ---------------------------------------------------------------- hands and arms
def hand(x,y,a,sk,shd,pose='rest',side=1,z=1.):
    """a = direction the hand points, degrees (0 = right, 90 = down)"""
    s=f'<g transform="translate({x:.1f},{y:.1f}) rotate({a-90:.1f}) scale({z*side:.3f},{z:.3f})">'     # local: fingers point down (+y), thumb on +x
    if pose=='open':
        s+=''.join(tube([(q*.8,5,5.2),(q*1.05+d*.5,13,4.8),(q*1.2+d,l,3.7)],sk) for q,d,l in((-5.4,-4.0,19),(-1.9,-1.5,22),(1.9,1.0,21.5),(5.3,3.4,18)))+tube([(4,2,5.8),(10,5,5.2),(14.5,9.5,4.2)],sk)+el(0,3,8.0,8.6,sk)+line([(-3.6,5.5),(0,7.2),(4,5.4)],1.1,shd,.6)
    elif pose=='point':
        s+=tube([(2.6,5,5.4),(3.2,14,4.8),(3.4,22,3.7)],sk)+el(0,4,7.6,7.4,sk)+line([(-4.4,6.4),(-3.6,10)],1.3,shd,.8)+line([(-1,7),(-.6,10.6)],1.3,shd,.8)+tube([(5,1,5.4),(8.6,4.6,4.8),(7,9,4)],sk)
    elif pose=='fist': s+=el(0,5,8,7.6,sk)+''.join(line([(q,6.4),(q+.2,11)],1.3,shd,.8) for q in(-3.6,0,3.6))+tube([(6,2,5),(5,8,4.6),(0,8.6,4)],sk)
    else:
        s+=f'<path d="M-6.2,-1 Q-8.6,7 -6.4,14 Q-5,18.4 -2.4,17.6 Q.4,19.6 2.2,17.4 Q5.4,17.6 5.8,13.4 Q7.6,6 6,-1z" fill="{sk}"/>'+''.join(line([(q,9.4),(q*1.05,15.8)],1.15,shd,.75) for q in(-2.9,.2,3.1))+tube([(5.0,1.6,5.2),(9.0,6.4,4.7),(8.4,11.4,3.7)],sk)
    return s+'</g>'
def skt(p,sk,shd,**k): return tube(p,sk,f'stroke="{dark(shd,.72)}" stroke-width="1.3"',**k)
def ik(a,b,l1,l2,bend):
    dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy) or 1e-3; m=(l1+l2)*.985
    if d>m: k=d/m; l1*=k; l2*=k
    c=cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1); h=l1*math.sqrt(max(0,1-c*c)); ux,uy=dx/d,dy/d; return (a[0]+ux*l1*c-uy*h*bend,a[1]+uy*l1*c+ux*h*bend)
def arm(sh,hd,sx,W,c1,sk,shd,pose=None,l1=45,l2=42,bang=False,full=False,hang_=None,w=1.,elb=None):
    bend=sx if hd[1]>sh[1]-14 else sx                                 # elbows go out and down
    e1=ik(sh,hd,l1,l2,1); e2=ik(sh,hd,l1,l2,-1); e=max((e1,e2),key=lambda q: q[0]*sx*(1.0 if math.hypot(hd[0]-sh[0],hd[1]-sh[1])>58 else .25)+q[1]*(.35 if math.hypot(hd[0]-sh[0],hd[1]-sh[1])>58 else 1.))
    dd=math.hypot(hd[0]-sh[0],hd[1]-sh[1]); wq=ss(16,46,dd); e=(lr(sh[0]+sx*22*l1/45,e[0],wq),lr(sh[1]+38*l1/45,e[1],wq))
    if elb: e=(lr(e[0],elb[0],elb[2]),lr(e[1],elb[1],elb[2]))
    a=math.degrees(math.atan2(hd[1]-e[1],hd[0]-e[0])); up=hd[1]<sh[1]-18
    if pose is None: pose='open' if up else 'rest'
    z=.80*w*(1.05 if W['r']<30 else .92); H=hand(hd[0],hd[1],a if hang_ is None else hang_,sk,shd,pose,-sx if up else -sx,z); s=''
    aw=15*W['build']**.5*w
    fold=math.hypot(hd[0]-sh[0],hd[1]-sh[1])<44                     # hand brought back to the chest: the forearm passes in front of the sleeve
    tail=''
    if fold: s+=skt([(sh[0],sh[1],aw+3),(lr(sh[0],e[0],.6),lr(sh[1],e[1],.6),aw),(e[0],e[1],aw-1)],sk,shd); tail=skt([(e[0],e[1],aw-1),(lr(e[0],hd[0],.5),lr(e[1],hd[1],.5),aw-2.6),(hd[0],hd[1],aw-5.2)],sk,shd)+H
    else: s+=skt([(sh[0],sh[1],aw+3),(e[0],e[1],aw-1.5),(lr(e[0],hd[0],.55),lr(e[1],hd[1],.55),aw-3),(hd[0],hd[1],aw-5.2)],sk,shd)+H
    if bang:
        ux,uy=math.cos(math.radians(a)),math.sin(math.radians(a)); BG=''.join(f'<path d="M{hd[0]-ux*q-uy*5.2:.1f},{hd[1]-uy*q+ux*5.2:.1f} L{hd[0]-ux*q+uy*5.2:.1f},{hd[1]-uy*q-ux*5.2:.1f}" stroke="{c}" stroke-width="2.3"/>' for q,c in((3,'#e8b83e'),(6.2,'#b3302e'),(9.4,'#e8b83e')))
        if fold: tail+=BG
        else: s+=BG
    q=.72 if not full else 1.; m=(lr(sh[0],e[0],q),lr(sh[1],e[1],q)); 
    if full: s+=tube([(sh[0],sh[1],aw+8),(e[0],e[1],aw+4),(lr(e[0],hd[0],.86),lr(e[1],hd[1],.86),aw+1)],c1,cap=(1,0))
    else: s+=tube([(sh[0],sh[1],aw+8),(lr(sh[0],e[0],q*.5),lr(sh[1],e[1],q*.5),aw+6.5),(m[0],m[1],aw+5.5)],c1,cap=(1,0))+(f'<path d="M{m[0]-(e[1]-sh[1])/l1*(aw+5)/2:.1f},{m[1]+(e[0]-sh[0])/l1*(aw+5)/2:.1f} L{m[0]+(e[1]-sh[1])/l1*(aw+5)/2:.1f},{m[1]-(e[0]-sh[0])/l1*(aw+5)/2:.1f}" stroke="#e8b948" stroke-width="2.6"/>' if W['top']=='saree' else '')
    return s+tail
def namaste(x,y,sk,shd): return f'<g transform="translate({x:.1f},{y:.1f})"><path d="M-6.4,8 Q-7.4,-6 -2.6,-18 Q0,-22.5 2.6,-18 Q7.4,-6 6.4,8z" fill="{sk}"/>'+line([(0,-19),(.3,-6),(0,8)],1.4,shd,.9)+line([(-3.4,-13),(-4.2,-4)],1.,shd,.5)+line([(3.4,-13),(4.2,-4)],1.,shd,.5)+'</g>'
# ---------------------------------------------------------------- the clothes on a torso (neck, shoulders, waist)
def torso(W,kind,c1,c2,sk,shd,ny,sy,wy,by,sw,ww,hw,lean,br,ident):
    """ny neck y, sy shoulder y, wy waist y, by bottom y; half widths"""
    L=lambda y: lean*cl((by-y)/(by-ny),0,1)*1.0
    p=[(-9+L(ny),ny-2),(-sw*.72+L(sy),sy-5-br),(-sw+L(sy),sy+6-br),(-sw*.93+L(sy),sy+24),(-ww+L(wy),wy),(-hw,by),(0,by+5),(hw,by),(ww+L(wy),wy),(sw*.93+L(sy),sy+24),(sw+L(sy),sy+6-br),(sw*.72+L(sy),sy-5-br),(9+L(ny),ny-2),(0+L(ny),ny+5)]
    d=spl(p,1); N=L(ny); s=f'<path d="{d}" fill="{c1}"/>'
    if W['pat'] and W['top']!='saree': s+=f'<path d="{d}" fill="url(#{W["pat"]})"/>'
    s+=f'<path d="{d}" fill="url(#ssd)"/>'
    if W['top']=='saree':
        s+=f'<path d="{spl([(-11+N,ny),(0+N,ny+17),(11+N,ny)])}z" fill="{sk}"/>'+f'<path d="{spl([(-11.5+N,ny-1),(0+N,ny+10),(11.5+N,ny-1)])}" stroke="#e8b83e" stroke-width="2.2" fill="none"/>'
        q=[(-sw*.55+L(sy),sy-9-br),(-sw-2+L(sy),sy+3-br),(-sw*1.0+L(sy),sy+20),(-ww*1.0+L(wy),wy-6),(-hw-1,by+3),(hw*.3,by+7),(hw+2,by+1),(ww*1.02+L(wy),wy-3),(sw*.35+L(sy),sy+30),(-sw*.05+L(sy),sy+8-br)]
        pd=spl(q,1); s+=f'<path d="{pd}" fill="{c2}"/>'
        if W['pat']: s+=f'<path d="{pd}" fill="url(#{W["pat"]})"/>'
        s+=f'<path d="{pd}" fill="url(#ssd)"/>'+f'<path d="{spl([(-sw*.55+L(sy),sy-9-br),(-sw*.05+L(sy),sy+8-br),(sw*.35+L(sy),sy+30),(ww*1.02+L(wy),wy-3)])}" stroke="{"#e8b948" if not W.get("wr") else "#8a7f9a"}" stroke-width="4.6" fill="none" stroke-linecap="round"/>'
        s+=line([(-sw*.62+L(sy),sy+2-br),(-sw*.2+L(sy),sy+26),(ww*.45+L(wy),wy)],1.5,dark(c2,.6),.6)+line([(-sw*.84+L(sy),sy+10-br),(-sw*.5+L(sy),sy+34),(ww*.05+L(wy),wy+6)],1.5,dark(c2,.6),.6)
        if not W.get('wr'): s+=f'<path d="{spl([(-7+N,ny+1),(1+N,ny+21),(9+N,ny+1)])}" stroke="#2a1712" stroke-width="1.6" fill="none"/>'+el(1+N,ny+22,2.6,3,'#f0c04a')
    elif W['top'] in('shirt','kurta'):
        s+=f'<path d="M{-9+N:.1f},{ny-1:.1f} L{0+N:.1f},{ny+13:.1f} L{9+N:.1f},{ny-1:.1f}z" fill="{sk}"/><path d="M{-10+N:.1f},{ny-3:.1f} L{-15+N:.1f},{ny+7:.1f} L{-6+N:.1f},{ny+14:.1f} L{0+N:.1f},{ny+11:.1f}z M{10+N:.1f},{ny-3:.1f} L{15+N:.1f},{ny+7:.1f} L{6+N:.1f},{ny+14:.1f} L{0+N:.1f},{ny+11:.1f}z" fill="{light(c1,.3)}"/>'
        e=by if W['top']=='shirt' else lr(ny,wy,.62); s+=line([(0+N,ny+12),(L((ny+e)/2),(ny+e)/2),(L(e),e)],1.7,dark(c1,.5),.7)+Fx(''.join(el(L(yy)+2.6,yy,1.7,1.7,dark(c1,.55)) for yy in [lr(ny+20,e-6,i/3) for i in range(4)]))
        if W['top']=='shirt': s+=Fx(f'<path d="M{sw*.30+L(sy+18):.1f},{sy+17:.1f} h13 v12 q-6.5,4 -13,0z" fill="none" stroke="{dark(c1,.55)}" stroke-opacity=".8" stroke-width="1.6"/>')
        if W.get('pen'): s+=f'<path d="M{sw*.30+L(sy)+9:.1f},{sy+22:.1f} v-10" stroke="#23406e" stroke-width="2.6" stroke-linecap="round"/>'
        s+=line([(-sw*.80+L(sy),sy+24),(-sw*.45+L(sy),sy+32)],1.5,dark(c1,.55),.55)+line([(ww*.95+L(wy),wy-9),(ww*.45+L(wy),wy-2)],1.5,dark(c1,.55),.55)+line([(-ww*.95+L(wy),wy-4),(-ww*.5+L(wy),wy+3)],1.5,dark(c1,.55),.55)
    elif W['top']=='tee': s+=f'<path d="{spl([(-10+N,ny-1),(0+N,ny+9),(10+N,ny-1)])}" stroke="{dark(c1,.7)}" stroke-width="4" fill="none"/>'
    elif W['top']=='frock': s+=f'<path d="{spl([(-9+N,ny-2),(-15+N,ny+6),(-9+N,ny+13),(0+N,ny+7)],1)} {spl([(9+N,ny-2),(15+N,ny+6),(9+N,ny+13),(0+N,ny+7)],1)}" fill="#fff6e6"/>'+el(N,ny+9,3,2.6,'#d23b34')+f'<path d="{spl([(-ww+L(wy),wy),(0+L(wy),wy+4),(ww+L(wy),wy)])}" stroke="{c2}" stroke-width="5" fill="none"/>'
    return s
def neck(W,sk,shd,x0,y0,x1,y1): 
    w=15 if W['r']<30 else 12.5; return tube([(x0,y0+4,w+3),(lr(x0,x1,.5),lr(y0,y1,.5),w),(x1,y1,w)],sk)+tube([(lr(x0,x1,.55),lr(y0,y1,.55),w),(x1,y1+3,w)],shd)
def foot(x,y,sk,shd,sx,z=1.): return f'<g transform="translate({x:.1f},{y:.1f}) scale({z*sx:.2f},{z:.2f})"><path d="M-11,1 Q-12,-8 0,-8.5 Q13,-9 18,-2 Q20,5 10,6 Q-6,7 -11,1z" fill="{sk}"/>'+line([(12,-4),(13,1)],1.1,shd,.7)+line([(8,-5.4),(9,0)],1.1,shd,.6)+'</g>'
def build(W,kind):
    b=W['build']; return (dict(man=41,woman=34.5,boy=32,girl=30)[kind]*b, dict(man=32,woman=26,boy=26,girl=24)[kind]*b, dict(man=33,woman=33,boy=28,girl=27)[kind]*b)
HAIR='#241812'; GREY='#d3cdc4'
def common(kind,c1,skin,grey): W=who(c1,kind); return W,SKIN[skin],SHADE[skin],(GREY if grey else HAIR),(h_(c1)%89)/8.9
def lapsk(W,c2,sk,shd,kind,knee):
    """crossed legs or a spread skirt, on the floor"""
    b=W['build']; K=66*b**.5
    if kind=='woman':
        d=spl([(-34*b,-36),(-K,-24),(-K-9,-5),(-K+10,5),(0,8),(K-10,5),(K+9,-5),(K,-24),(34*b,-36),(0,-30)],1); s=foot(-20,5,sk,shd,-1,.8)+f'<path d="{d}" fill="{c2}"/>'
        if W['pat']: s+=f'<path d="{d}" fill="url(#{W["pat"]})"/>'
        s+=f'<path d="{d}" fill="url(#sdn)"/>'+f'<path d="{spl([(-K-6,-2),(-K+12,2.4),(0,5),(K-12,2.4),(K+6,-2)])}" stroke="{"#e8b948" if not W.get("wr") else "#8a7f9a"}" stroke-width="4.4" fill="none"/>'
        return s+''.join(line(q,1.6,dark(c2,.58),.6) for q in([(-28,-30),(-46,-18),(-56,-6)],[(-8,-26),(-20,-12),(-26,1)],[(12,-26),(20,-12),(24,1)],[(30,-30),(47,-18),(56,-6)]))
    if kind=='girl':
        s=skt([(-22,-14,17),(-46,-8,16),(-14,0,12)],sk,shd)+skt([(22,-14,17),(46,-8,16),(14,0,12)],sk,shd)+foot(-22,3,sk,shd,-1,.72)+foot(22,3,sk,shd,1,.72)
        d=spl([(-25,-38),(-54,-26),(-60,-12),(-34,-7),(0,-10),(34,-7),(60,-12),(54,-26),(25,-38)],1); return s+f'<path d="{d}" fill="{W["c1"]}"/><path d="{d}" fill="url(#dot)"/><path d="{d}" fill="url(#sdn)"/><path d="{spl([(-59,-12),(-34,-7.5),(0,-10.5),(34,-7.5),(59,-12)])}" stroke="{c2}" stroke-width="4.5" fill="none"/>'+line([(-14,-34),(-24,-22),(-30,-10)],1.5,c2,.7)+line([(12,-34),(22,-22),(28,-10)],1.5,c2,.7)
    sh=W.get('shorts'); s=el(0,-16,34*b,15,dark(c2,.62)); ku=knee if kind in('boy','man') else 0
    # far shin, near shin, thighs over
    for sx in((1,-1) if ku>=0 else (-1,1)):
        if ku==sx: continue
        q=[(sx*K,-15,21*b**.5),(sx*20,-4,17*b**.5),(-sx*22,-1,13)]; s+=(skt(q,sk,shd) if sh else tube(q,c2,f'stroke="{dark(c2,.55)}" stroke-width="1.3"'))+foot(-sx*24,1.5,sk,shd,-sx,.86)
        if sh: s+=''
        else: s+=line([(sx*44,-6),(sx*18,0)],1.4,dark(c2,.55),.6)
        s+=tube([(sx*14,-28,32*b**.5),(sx*44*b**.5,-24,29*b**.5),(sx*(K-(12 if sh else 2)),-17,24*b**.5)],c2)+line([(sx*26,-30),(sx*48,-26),(sx*60,-20)],1.5,dark(c2,.55),.55)
    return s
def kneeleg(W,c2,sk,shd,sx):
    b=W['build']; kn=(sx*47,-66); sh=W.get('shorts')
    return foot(sx*41,2,sk,shd,sx,.92)+(skt([(kn[0],kn[1],24),(sx*45,-34,21),(sx*41,-7,14)],sk,shd) if sh else tube([(kn[0],kn[1],28),(sx*45,-34,25),(sx*41,-7,20)],dark(c2,.86),f'stroke="{dark(c2,.5)}" stroke-width="1.2"'))+tube([(sx*17,-24,32*b**.5),(sx*34,-46,31*b**.5),(kn[0],kn[1],28*b**.5)],c2,f'stroke="{dark(c2,.6)}" stroke-width="1.2"')+line([(sx*24,-40),(sx*38,-58)],1.5,dark(c2,.5),.5)
def cotlegs(W,c2,sk,shd,kind,sd=1):
    b=W['build']; U=UP
    if kind=='woman':
        d=spl([(-37*b,-50),(-41*b,-30),(-33*b,4),(-29*b,25),(0+sd*3,29),(29*b,25),(33*b,4),(41*b,-30),(37*b,-50)],1); lo=dark(c2,.84); bd="#e8b948" if not W.get("wr") else "#8a7f9a"
        s=foot(-13+sd*3,30,sk,shd,-1,.72)+foot(13+sd*3,30,sk,shd,1,.72)+f'<path d="{d}" fill="{lo}"/>'+(f'<path d="{d}" fill="url(#{W["pat"]})"/>' if W['pat'] else '')+f'<path d="{d}" fill="url(#sdn)"/><path d="{spl([(-28*b,23),(sd*3,27),(28*b,23)])}" stroke="{bd}" stroke-width="4.4" fill="none"/>'
        s+=''.join(line([(q*.8,-36),(q*.95+sd*2,-6),(q+sd*3,22)],1.6,dark(c2,.52),.6) for q in(-20,-8,5,17))
        q=spl([(-32*b,-70),(-43*b,-56),(-39*b,-39),(-16*b,-33),(4*b,-35),(24*b,-32),(41*b,-40),(43*b,-57),(32*b,-70)],1); s+=f'<path d="{q}" fill="{c2}"/>'+(f'<path d="{q}" fill="url(#{W["pat"]})"/>' if W['pat'] else '')+line([(-30*b,-58),(-20*b,-44),(-17*b,-35)],1.6,dark(c2,.55),.6)+line([(26*b,-60),(24*b,-46),(25*b,-34)],1.6,dark(c2,.55),.6)
        return s
    s=''; lo=dark(c2,.80)
    for sx in(-1,1):
        kx=sx*(24+3*(sx==sd)); ax=sx*21+(sd*5 if sx==sd else 0)
        s+=foot(ax,30,sk,shd,sx,.86)+tube([(kx,-44,28*b),(lr(kx,ax,.5),-10,24*b),(ax,23,20*b)],lo,cap=(1,0))+line([(kx+sx*2,-30),(ax+sx*2,18)],1.5,dark(c2,.45),.5)
    for sx in(-1,1):
        kx=sx*(24+3*(sx==sd)); s+=tube([(sx*12,-64,30*b),(kx*.8,-55,31*b),(kx,-47,30*b)],light(c2,.07),f'stroke="{dark(c2,.6)}" stroke-width="1.2"')+line([(kx-11,-41),(kx,-36),(kx+11,-41)],1.5,dark(c2,.5),.6)+line([(sx*10,-62),(kx*.7,-52)],1.4,dark(c2,.5),.45)
    return s
UP=24
STY={}                                                                 # (scene, shirt) -> a chosen way of sitting
def style_(c1,kind,floor):
    q=STY.get((SC,c1)) or STY.get(c1)
    h=h_(c1)
    if q: return q
    L=(['lap','side','chin','lap'] if kind=='woman' else ['side','lap','chin'] if kind=='girl' else ['knees','chin','back','kneeup','lap']) if floor else (['lap','edge','lap'] if kind=='woman' else ['thigh','fold','edge'])
    return L[(h//7+SC*2)%len(L)]
SEAT=486                                                              # the cot in places.room()
def sit(x,y,k,kind,c1,c2,skin=0,grey=False,smile=0,look=0,glass=False,tash=False,floor=True,up=0,hug=False,arms=0.,tilt=0.,dy=0.,talk=0.,blink=0,hands=None,cot=True):
    oncot=cot and not floor and 555<=y<=565
    if oncot:                                                     # the elders sit up on the cot, legs folded
        floor=True; q_=SEAT-y; y=SEAT; hands=[(a_,b_+q_) for a_,b_ in hands] if hands else hands
    W,sk,shd,hair,ph=common(kind,c1,skin,grey); W['c1']=c1; key=(SC,kind,c1,skin); sw,ww,hw=build(W,kind); kid=kind in('boy','girl')
    d=sm(key,'dy',dy/k,6.5,.5); tl=sm(key,'tl',tilt,2.6,.42); A=sm(key,'ar',arms,4.4,.45); ln=sm(key,'ln',tilt*.55+look*1.1,1.5,.6); b=1.5*math.sin(CLK*1.55+ph*3); wt=1.6*math.sin(CLK*.42+ph*5)
    lift=d*.35 if d<0 else d*.15; td=d-lift; lean=ln*1.2+wt
    sty=style_(c1,kind,floor) if not hug else 'hug'; sd=1 if (h_(c1)//3+SC)%2 else -1; U=0 if floor else UP; free=1-cl(A*3,0,1) if not hands else 0.; free=sm(key,'free',free,4.,.8)
    L0,T0,SL={'chin':(sd*7,-sd*3,6),'back':(-sd*4,sd*2,2),'side':(sd*10,-sd*4,2),'kneeup':(-sd*5,sd*3,3),'edge':(sd*5,-sd*2,1),'fold':(0,sd*2,0),'thigh':(sd*2,-sd*1.5,2)}.get(sty,(sd*1.5,-sd*1.5,0)); lean+=L0*free; tl+=T0*free; td+=SL*free
    ny,sy,wy,by=-110+td-b*.7-U,-100+td-b*.6-U,-52+td*.6-U,-28-U
    if hug: ny,sy,wy=ny+7,sy+7,wy+3
    r=W['r']; hx=lean*1.15+tl*.35; hyy=(-148 if kid else -147)+td-b*.8+(7 if hug else 0)-U
    s=f'<g transform="translate({x:.2f},{y:.2f}) scale({k:.4f})"><ellipse cx="0" cy="{4 if floor else 33}" rx="{92 if floor else 54}" ry="{15 if floor else 9}" fill="url(#grd)"/><g transform="translate(0,{lift:.2f})">'
    if hs_back(W): pass
    T=torso(W,kind,c1,c2,sk,shd,ny,sy,wy,by,sw,ww,hw,lean,b*.5,key)
    N=neck(W,sk,shd,lean,ny,hx,hyy+r*.80)
    legs=(lapsk(W,c2,sk,shd,kind,sd if sty=='kneeup' else 0) if floor else cotlegs(W,c2,sk,shd,kind,sd)) if not hug else ''
    SH=[(-(sw-6)+lean,sy+5),((sw-6)+lean,sy+5)]; bang=kind=='woman'
    # where the hands are
    I=0 if sd<0 else 1; other=1-I; elb=[None,None]; behind_=[0,0]; hps=[None,None]; bh=[(-(sw+16),-5),(sw+16,-5)]
    rest=[(-14,-33-U),(12,-37-U)]
    if sty=='knees': rest=[(-60,-27),(59,-27)]
    elif sty=='chin':
        rest[I]=(hx+sd*9,hyy+r*1.02+5); elb[I]=(lean*.4+sd*(sw+2),-46-U,free); hps[I]='fist'; rest[other]=(sd*20,-40-U)
    elif sty=='back': rest=bh; behind_=[1,1]
    elif sty=='kneeup': rest[I]=(sd*63,-44); elb[I]=(sd*51,-78,free); rest[other]=bh[other]; behind_[other]=1
    elif sty=='side': rest[I]=(sd*(sw+27),-3); behind_[I]=1; rest[other]=(sd*8,-34)
    elif sty=='thigh': rest=[(-25,-58),(26,-60)]
    elif sty=='edge': rest[I]=(sd*(sw+13),-51); rest[other]=(-sd*14,-59)
    elif sty=='fold': rest=[(20,-88+td),(-19,-80+td)]; elb=[(-(sw+4)+lean,-79+td,free),((sw+4)+lean,-74+td,free)]; hps=['fist','fist']
    mode='rest'; hp=[]
    for i,sx in enumerate((-1,1)):
        if hands: tx,ty=(hands[i][0]-x)/k,(hands[i][1]-y)/k+td-lift-U
        else:
            tx,ty=rest[i]; fid=1.2*math.sin(CLK*1.1+ph*2+i*2)
            u=cl(A,-.05,1.15); 
            if u>.01: u=u if u<.3 else .3+.7*((u-.3)/.7)**.55; tx,ty=lr(tx,sx*(58+6*math.sin(CLK*8.2+ph+i)),u),lr(ty,-194+td+6*math.sin(CLK*8.2+ph+i*1.2),u)+-28*math.sin(math.pi*cl(u,0,1))*0
            ty+=fid*.6
        tx=sm(key,f'hx{i}',tx,5.2,.55); ty=sm(key,f'hy{i}',ty,5.2,.55); hp.append((tx,ty))
    together=hands is not None and abs(hp[0][0]-hp[1][0])<16 and abs(hp[0][1]-hp[1][1])<7 and hp[0][1]+U<-66 and hp[0][1]+U>-92
    if hug:
        s+=T; kb=.6*math.sin(CLK*1.3+ph)
        for sx in(-1,1):
            shn=[(sx*15,-78+kb,30),(sx*15,-44,24),(sx*14,-8,17)]
            s+=foot(sx*17,0,sk,shd,sx,.86)+tube([(sx*31,-20,34),(sx*27,-52,33),(sx*16,-79+kb,31)],c2 if kind!='girl' else c1)+(skt(shn,sk,shd) if (W.get('shorts') or kind=='girl') else tube(shn,c2))
            if W.get('shorts'): s+=tube([(sx*17,-81+kb,31),(sx*16,-60+kb*.6,30)],c2,cap=(1,0))
        if kind=='girl': dd=spl([(-33,-20),(-36,-66),(-19,-95+kb),(0,-90+kb),(19,-95+kb),(36,-66),(33,-20),(0,-28)],1); s+=f'<path d="{dd}" fill="{c1}"/><path d="{dd}" fill="url(#dot)"/><path d="{dd}" fill="url(#sdn)"/><path d="{spl([(-32,-21),(0,-28),(32,-21)])}" stroke="{c2}" stroke-width="5" fill="none"/>'
        else: s+=line([(0,-88),(0,-50)],1.6,dark(c2,.5),.6)
        s+=arm(SH[0],(12,-50+kb),-1,W,c1,sk,shd,'rest',l1=46,l2=50,hang_=8)+arm(SH[1],(-10,-55+kb),1,W,c1,sk,shd,'rest',l1=46,l2=50,hang_=172)
    else:
        s+='<!--rear-->'+(legs+T)+(kneeleg(W,c2,sk,shd,sd) if sty=='kneeup' and kind in('boy','man') else '')
        if together: s+=arm(SH[0],(hp[0][0]-1,hp[0][1]+8),-1,W,c1,sk,shd,'fist',bang=bang)+arm(SH[1],(hp[1][0]+1,hp[1][1]+8),1,W,c1,sk,shd,'fist',bang=bang)+namaste((hp[0][0]+hp[1][0])/2,hp[0][1],sk,shd)
    s+=N
    back=[]; front=[]; rear=''
    if not hug and not together:
        order=(0,1) if sty!='fold' else (1,0)
        for i in order:
            sx=(-1,1)[i]; ps='fist' if hands and abs(hp[i][0])<34 and hp[i][1]+U<-60 else (hps[i] if free>.5 and hps[i]!='hang' else None)
            a=arm(SH[i],hp[i],sx,W,c1,sk,shd,ps,bang=bang,elb=elb[i],hang_=(-90 if ps=='fist' and sty=='chin' else 90 if hps[i]=='hang' and free>.5 else None))
            if behind_[i] and free>.35: rear+=a
            elif hp[i][1]<sy-40: back.append(a)
            else: front.append(a)
        if rear: s=s.replace('<!--rear-->',rear,1)
        s+=''.join(front)
    s+=''.join(back)
    s+=f'<g transform="translate({hx:.2f},{hyy:.2f}) rotate({tl:.2f} 0 {r}) scale({r/34:.4f})">'+face(key,W,ph,skin,hair,kind,look,talk if talk else smile,glass,tash,up,blink,k,tilt)+'</g>'
    return s+'</g></g>'
def hs_back(W): return False
def stand(x,y,k,kind,c1,c2,skin=0,smile=0,look=0,arm_=None,grey=False,tash=False,bag=False,arm=None,blink=0,up=0,tilt=0,glass=False,rh=None,lh=None):
    pose=arm if arm is not None else arm_
    W,sk,shd,hair,ph=common(kind,c1,skin,grey); W['c1']=c1; key=(SC,kind,c1,skin,'s'); sw,ww,hw=build(W,kind); kid=kind in('boy','girl')
    q=ST.setdefault(key,{}); lx_=q.get('_x'); 
    if lx_ is None or CLK<lx_[1]-1e-6 or CLK-lx_[1]>.3: q['_x']=[x,CLK,0.,0.]
    elif CLK-lx_[1]>1e-6: v=(x-lx_[0])/(CLK-lx_[1])/k; q['_x']=[x,CLK,lx_[2]+abs(v)*(CLK-lx_[1]),v]
    trav,v=q['_x'][2],q['_x'][3]; run=sm(key,'run',cl((abs(v)-45)/90,0,1),4.,.8); dirn=1 if v>=0 else -1; fz=trav/ (150 if run>.5 else 110)*math.pi+(h_(c1)%7)*.9*run
    b=1.5*math.sin(CLK*1.5+ph*3); wt=2.4*math.sin(CLK*.5+ph*5)*(1-run); tl=sm(key,'tl',tilt,2.6,.45); ln=sm(key,'ln',look*1.4,1.5,.6)
    bob=-abs(math.sin(fz))*11*run; lean=ln+wt*.6+dirn*13*run
    ny,sy,wy,by=-246-b*.6+bob,-235-b*.5+bob,-176+bob,-140+bob; r=W['r']; hx=lean*1.1+tl*.4; hyy=-284-b*.7+bob+(3 if kid else 0)
    s=f'<g transform="translate({x:.2f},{y:.2f}) scale({k:.4f})"><ellipse cx="0" cy="2" rx="50" ry="10" fill="url(#grd)"/>'
    hip=by+4; sh=W.get('shorts')
    legs=[]
    for i,sx in enumerate((-1,1)):
        f=fz+(math.pi if i else 0); stx=sx*17+wt*0; ax=lr(stx,-dirn*48*math.cos(f)+dirn*4,run); ay=lr(-9,-9-42*max(0,math.sin(f)),run); hpx=sx*15*(1-.4*run)+lean*.1
        kn=ik((hpx,hip),(ax,ay),68,66,-dirn if run>.3 else -sx) ; kn=(lr(sx*18,kn[0],run),lr(-74,kn[1],run))
        if kind=='girl': L=tube([(kn[0],kn[1]-14,16),(kn[0],kn[1],15),(ax,ay,11)],sk)
        elif sh: L=tube([(kn[0],kn[1]-8,18),(lr(kn[0],ax,.4),lr(kn[1],ay,.4),17),(ax,ay,12)],sk)+tube([(hpx,hip-6,33*W['build']**.5),(lr(hpx,kn[0],.55),lr(hip,kn[1],.55),30*W['build']**.5),(lr(hpx,kn[0],.92),lr(hip,kn[1],.92),28*W['build']**.5)],c2,cap=(1,0))
        else: L=tube([(hpx,hip-6,34*W['build']**.5),(kn[0],kn[1],26),(ax,ay-1,22)],c2,cap=(1,0))+line([(lr(hpx,kn[0],.3)+sx*4,lr(hip,kn[1],.3)),(kn[0]+sx*2,kn[1]),(ax,ay-8)],1.5,dark(c2,.55),.5)
        legs.append((L,ax,ay,sx))
    if kind=='woman':
        sg=6*run*math.sin(fz); sd=sm(key,'hem',wt*1.2,1.2,.3); d=spl([(-hw*.92,by-26),(-hw*1.08,by+10),(-34+sd*.4,-60),(-37+sd-sg,-8),(0+sd,0),(37+sd+sg,-8),(34+sd*.4,-60),(hw*1.08,by+10),(hw*.92,by-26)],1); s+=foot(-15+sg,-1,sk,shd,-1,.8)+foot(15-sg,-1,sk,shd,1,.8)+f'<path d="{d}" fill="{c2}"/>'
        if W['pat']: s+=f'<path d="{d}" fill="url(#{W["pat"]})"/>'
        s+=f'<path d="{d}" fill="url(#ssd)"/><path d="{spl([(-36+sd-sg,-9),(0+sd,-2),(36+sd+sg,-9)])}" stroke="#e8b948" stroke-width="4.6" fill="none"/>'+''.join(line([(q_*.35,by),(q_*.7+sd*.4,-66),(q_+sd,-10)],1.7,dark(c2,.58),.6) for q_ in(-24,-13,-3,8,20))
    else:
        for L,ax,ay,sx in legs: s+=foot(ax+(4*dirn*run),ay+6,('#5a3a28' if not kid else sk),shd,(dirn if run>.3 else sx),.9)+L
    if kind=='girl': fl=8*run*math.sin(fz*2)+sm(key,'hem',wt,1.4,.3); d=spl([(-ww,wy+4),(-41-fl*.5,by+34),(-44-fl,by+48),(0,by+54),(44-fl,by+48),(41-fl*.5,by+34),(ww,wy+4)],1); s+=f'<path d="{d}" fill="{c1}"/><path d="{d}" fill="url(#dot)"/><path d="{d}" fill="url(#ssd)"/><path d="{spl([(-43-fl,by+47),(0,by+53),(43-fl,by+47)])}" stroke="{c2}" stroke-width="5" fill="none"/>'+line([(-9,wy+10),(-18,by+44)],1.6,c2,.7)+line([(9,wy+10),(16,by+44)],1.6,c2,.7)
    bt=by+(46 if W['top']=='kurta' else 10 if kind!='woman' else 0)
    T=torso(W,kind,c1,c2,sk,shd,ny,sy,wy,bt if kind!='girl' else by-24,sw,ww,hw*(1.02 if W['top']!='kurta' else 1.12),lean,b*.4,key); s+=T+neck(W,sk,shd,lean,ny,hx,hyy+r*.8)
    SH=[(-(sw-6)+lean,sy+6),((sw-6)+lean,sy+6)]; hp=[]; ps=[None,None]
    for i,sx in enumerate((-1,1)):
        tx,ty=sx*(sw+11)+wt*.4,-139+1.3*math.sin(CLK*1.2+ph+i)
        if run>.02: f=fz+(0 if i else math.pi); tx,ty=lr(tx,lean-dirn*42*math.cos(f)+sx*6,run),lr(ty,-182+bob+(16*math.cos(f) if math.cos(f)<0 else -4*math.cos(f)),run)
        if sx>0 and pose=='wave': tx,ty=78+9*math.sin(CLK*8.6+ph),-304+4*math.sin(CLK*8.6+ph+1)
        if sx>0 and pose=='point': tx,ty=108,-214+2*math.sin(CLK*2); ps[1]='point'
        if sx>0 and pose=='watch': tx,ty=22,-226
        if sx>0 and rh: tx,ty=rh
        if sx<0 and lh: tx,ty=lh
        tx=sm(key,f'hx{i}',tx,4.6,.55) if run<.5 else tx; ty=sm(key,f'hy{i}',ty,4.6,.55) if run<.5 else ty; hp.append((tx,ty))
    for i,sx in enumerate((-1,1)): s+=globals()['arm'](SH[i],hp[i],sx,W,c1,sk,shd,ps[i] or ('fist' if run>.5 else None),bang=kind=='woman',l1=52,l2=50,full=W['top']=='kurta')
    s+=f'<g transform="translate({hx:.2f},{hyy:.2f}) rotate({tl+dirn*4*run:.2f} 0 {r}) scale({r/34:.4f})">'+face(key,W,ph,skin,hair,kind,look,smile,glass,tash,up,blink,k,tilt+dirn*6*run*math.sin(fz*2))+'</g>'
    return s+'</g>'

# ---------------------------------------------------------------- from behind
def headB(W,sk,shd,hair,sw=0.):
    hs=W['hs']; f=W['face']; hl=light(hair,.22); s=''
    for sx in(-1,1): s+=el(sx*33.5*f,3,6*W['ear'],9*W['ear'],sk,sx*8)+(el(sx*34*f,14*W['ear'],2.4,3,'#f0c04a') if W['lash'] else '')
    s+=f'<path d="{spl([(-30*f,-14),(-32*f,6),(-22*f,30),(0,37),(22*f,30),(32*f,6),(30*f,-14),(0,-38)],1)}" fill="{sk}"/>'
    if hs=='bald':
        s+=f'<path d="{spl([(-34*f,10),(-34.5*f,-4),(-29*f,-7),(-20*f,7),(0,11),(20*f,7),(29*f,-7),(34.5*f,-4),(34*f,10),(23*f,24),(0,28),(-23*f,24)],1)}" fill="{hair}"/>'; return s+line([(-10,-32),(0,-35),(11,-32)],2.2,'#fff',.35)
    lo=20 if W['r']<30 and not W['lash'] else 24
    s+=f'<path d="{spl([(-35*f,2),(-37*f,-16),(-26*f,-40),(0,-48),(26*f,-40),(37*f,-16),(35*f,2),(26*f,lo),(0,lo+5),(-26*f,lo)],1)}" fill="{hair}"/>'
    if hs=='mop': s+=f'<path d="M2,-46 q{2+sw*.6:.1f},-15 {14+sw:.1f},-13 q-7,4 -6,14z" fill="{hair}"/>'+line([(-16,-34),(-6,-41),(6,-40)],1.9,hl,.7)+line([(-24,8),(-14,18),(-6,14)],1.7,hl,.5)
    elif hs=='curly': s+=''.join(el(34*math.cos(a),-14+33*math.sin(a),8.8,8.4,hair) for a in [i*math.pi/8 for i in range(16)])+''.join(f'<path d="M{x},{y} q4,-5 8,0 q-1,5 -5,3" stroke="{hl}" stroke-opacity=".7" stroke-width="1.5" fill="none"/>' for x,y in((-22,-30),(-6,-38),(10,-34),(-14,-16),(6,-18),(20,-14),(-24,0),(-4,4),(14,4)))
    elif hs in('bun','bunlow','granbun'):
        by={'bun':2,'bunlow':16,'granbun':-6}[hs]; s+=line([(-26,-18),(-12,-6),(-4,by-8)],1.6,hl,.6)+line([(26,-18),(12,-6),(4,by-8)],1.6,hl,.6)+line([(0,-46),(0,-20)],1.7,sk,.8)
        if W.get('gajra'): s+=''.join(el(19*math.cos(a)+sw*.3,by+16*math.sin(a),4.8,4.4,'#fff8e6') for a in [i*.42 for i in range(15)])
        s+=f'<ellipse cx="{sw*.3:.1f}" cy="{by}" rx="17" ry="14.5" fill="{hair}" stroke="{dark(hair,.5) if hair!=GREY else "#a39c92"}" stroke-width="1.6"/>'+line([(-10+sw*.3,by-3),(0+sw*.3,by-9),(10+sw*.3,by-2)],1.6,hl,.8)+line([(-7+sw*.3,by+6),(2+sw*.3,by+1),(9+sw*.3,by+6)],1.6,hl,.7)
    elif hs=='plaits':
        s+=line([(0,-46),(0,-10),(0,22)],2.0,sk,.9)
        for sx in(-1,1):
            q=[(sx*17,14,16),(sx*22+sw*.5,40,15),(sx*20+sw*1.1,66,13.5),(sx*17+sw*1.8,88,10)]; s+=tube(q,hair,f'stroke="{dark(hair,.5)}" stroke-width="1.2"')
            for i in range(6): u=.1+i*.15; xx=lr(sx*18,sx*18,u)+sw*1.8*u*u; yy=lr(16,86,u); s+=line([(xx-6,yy-3),(xx,yy+3),(xx+6,yy-3)],1.5,hl,.75)
            x,y=q[-1][0],91; s+=f'<path d="M{x:.1f},{y} q-13,-9 -14,2 q1,10 14,-1 q13,-9 14,2 q-1,10 -14,-1z M{x-2:.1f},{y+1} l-5,13 l5,-3z M{x+2:.1f},{y+1} l6,12 l-6,-2z" fill="#d23b34"/>'
    else: s+=line([(-14,-36),(-3,-42),(10,-39)],1.7,hl,.7)+line([(-20,-6),(-8,4),(4,2)],1.6,hl,.5)
    return s
def behind(x,y,k,kind,c1,c2,skin=0,grey=False,tilt=0,floor=True,lookx=0.):
    W,sk,shd,hair,ph=common(kind,c1,skin,grey); W['c1']=c1; key=(SC,'b',c1,skin); sw,ww,hw=build(W,kind); kid=kind in('boy','girl'); r=W['r']
    b=1.5*math.sin(CLK*1.5+ph*3); wt=2.2*math.sin(CLK*.45+ph*5); tl=sm(key,'tl',tilt+1.6*math.sin(CLK*.6+ph*2),2.,.5); lean=wt+tl*.5+(h_(c1)%7-3)*1.3; ny,sy,wy,by=-110-b*.7,-100-b*.6,-52,-22; L=lambda q: lean*cl((by-q)/(by-ny),0,1); hx,hyy=lean*1.1,(-148 if kid else -147)-b*.8
    s=f'<g transform="translate({x:.2f},{y-(0 if floor else 118*k):.2f}) scale({k:.4f})"><ellipse cx="0" cy="{4 if floor else 120}" rx="{92 if floor else 56}" ry="{15 if floor else 11}" fill="url(#grd)"/>'
    if not floor:
        if kind=='woman': d=spl([(-hw*.9,-46),(-hw*1.06,-14),(-35,60),(-38+wt*.5,112),(0,119),(38+wt*.5,112),(35,60),(hw*1.06,-14),(hw*.9,-46)],1); s+=f'<path d="{d}" fill="{c2}"/>'+(f'<path d="{d}" fill="url(#{W["pat"]})"/>' if W['pat'] else '')+f'<path d="{d}" fill="url(#ssd)"/><path d="{spl([(-37+wt*.5,109),(0,116),(37+wt*.5,109)])}" stroke="#e8b948" stroke-width="4.4" fill="none"/>'
        else:
            for sx in(-1,1):
                a_=(sx*16,-24); m_=(sx*18+wt*.3,46); f_=(sx*18,108); s+=f'<ellipse cx="{f_[0]}" cy="113" rx="12" ry="7" fill="{sk if kid else "#5a3a28"}"/>'
                if kid: s+=tube([(m_[0],m_[1]-10,18),(lr(m_[0],f_[0],.5),78,17),(f_[0],f_[1],12)],sk)+tube([(a_[0],a_[1],33),(m_[0],m_[1]-6,29)],c2 if kind=='boy' else c1,cap=(1,0))
                else: s+=tube([(a_[0],a_[1],35),(m_[0],m_[1],27),(f_[0],f_[1],22)],c2,cap=(1,0))
            if kind=='girl': d=spl([(-ww,wy),(-44,24),(-46,34),(0,40),(46,34),(44,24),(ww,wy)],1); s+=f'<path d="{d}" fill="{c1}"/><path d="{d}" fill="url(#dot)"/><path d="{d}" fill="url(#ssd)"/>'
    lp=spl([(-34,-34),(-62,-22),(-70,-4),(-40,5),(0,7),(40,5),(70,-4),(62,-22),(34,-34)],1); lc=c1 if kind=='girl' else c2; s+=(f'<path d="{lp}" fill="{lc}"/>'+(f'<path d="{lp}" fill="url(#{W["pat"]})"/>' if W['pat'] and kind in('woman','girl') else '')+f'<path d="{lp}" fill="url(#sdn)"/>') if floor else ''
    for sx in(-1,1):
        a=(sx*(sw-6)+L(sy),sy+6); e=(sx*(sw+11),-58); s+=tube([(e[0],e[1],14),(sx*(sw+2),-34,12)],sk)+tube([(a[0],a[1],22),(lr(a[0],e[0],.5),lr(a[1],e[1],.5),20.5),(e[0],e[1]+1,19)],c1,f'stroke="{dark(c1,.6)}" stroke-width="1.2"')
    p=[(-10+L(ny),ny),(-sw*.72+L(sy),sy-5-b*.5),(-sw+L(sy),sy+6),(-sw*.94+L(sy),sy+26),(-ww+L(wy),wy),(-hw,by),(0,by+6),(hw,by),(ww+L(wy),wy),(sw*.94+L(sy),sy+26),(sw+L(sy),sy+6),(sw*.72+L(sy),sy-5-b*.5),(10+L(ny),ny)]
    d=spl(p,1); s+=f'<path d="{d}" fill="{c1}"/>'+(f'<path d="{d}" fill="url(#{W["pat"]})"/>' if W['pat'] and kind!='woman' else '')+f'<path d="{d}" fill="url(#ssd)"/>'
    if kind=='woman':
        s+=f'<path d="{spl([(-15+L(ny),ny),(0+L(ny),ny+16),(15+L(ny),ny)])}z" fill="{sk}"/>'
        q=spl([(-sw*.86+L(sy),sy-5),(-sw*.2+L(sy),sy-6),(sw*.10+L(-70),-66),(ww*.6+L(wy),wy),(hw*.9,by+4),(-hw,by+4),(-ww-1+L(wy),wy),(-sw*.9+L(sy),sy+26)],1); s+=f'<path d="{q}" fill="{c2}"/>'+(f'<path d="{q}" fill="url(#{W["pat"]})"/>' if W['pat'] else '')+f'<path d="{spl([(-sw*.2+L(sy),sy-6),(sw*.10+L(-70),-66),(ww*.6+L(wy),wy),(hw*.9,by+4)])}" stroke="{"#e8b948" if not W.get("wr") else "#8a7f9a"}" stroke-width="4.4" fill="none"/>'+line([(-sw*.6+L(sy),sy+4),(-sw*.4+L(-60),-60),(-sw*.3,by)],1.5,dark(c2,.55),.6)
    elif kind=='girl': s+=line([(0+L(ny),ny+6),(0+L(-60),-60)],1.6,dark(c1,.5),.7)+f'<path d="{spl([(-13+L(ny),ny-1),(0+L(ny),ny+9),(13+L(ny),ny-1)])}z" fill="#fff6e6"/><path d="M0,{wy+2} q-22,-14 -22,2 q4,13 22,0 q22,-14 22,2 q-4,13 -22,0" fill="{c2}"/>'
    else: s+=f'<path d="{spl([(-sw*.86+L(sy),sy+13),(0+L(sy),sy+19),(sw*.86+L(sy),sy+13)])}" stroke="{dark(c1,.55)}" stroke-width="1.5" stroke-opacity=".6" fill="none"/>'+line([(0+L(sy),sy+20),(L(-50),-50)],1.4,dark(c1,.55),.4)+f'<path d="{spl([(-12+L(ny),ny+1),(0+L(ny),ny-5),(12+L(ny),ny+1),(0+L(ny),ny+7)],1)}" fill="{light(c1,.3)}"/>'
    s+=tube([(L(ny),ny+2,17 if not kid else 14),(hx,hyy+r*.8,16 if not kid else 13)],sk)
    return s+f'<g transform="translate({hx:.2f},{hyy:.2f}) rotate({tl:.2f} 0 {r}) scale({r/34:.4f})">'+headB(W,sk,shd,hair,-vel(key,'tl')*.8)+'</g></g>'
# ---------------------------------------------------------------- particular poses
def hanging(x,y,k,c1,c2,skin,a,look,smile,ph):
    """a child upside down off the edge of the cot"""
    W,sk,shd,hair,_=common('boy',c1,skin,False); W['c1']=c1; key=(SC,'hang',c1); sw,ww,hw=build(W,'boy'); sg=sm(key,'sg',a,1.5,.3)
    ny,sy,wy,by=-108,-98,-46,2; s=f'<g transform="translate({x:.1f},{y:.1f}) rotate({180+a:.2f}) scale({k})">'
    for sx in(-1,1): s+=tube([(sx*14,2,32),(sx*15,20,30),(sx*15,34,28)],c2,cap=(1,1))
    T=torso(W,'boy',c1,c2,sk,shd,ny,sy,wy,by,sw,ww,hw,0,0,0); 
    s+=T+neck(W,sk,shd,0,ny,0,-124)
    for i,sx in enumerate((-1,1)): s+=arm((sx*(sw-6),sy+5),(sx*52-sg*1.4+4*math.sin(CLK*2.3+ph+i),-178+3*math.sin(CLK*1.7+ph+i)),sx,W,c1,sk,shd,'open')
    return s+f'<g transform="translate(0,-147) rotate({-sg*.8:.2f} 0 32) scale({W["r"]/34:.3f})">'+face(key,W,ph,skin,hair,'boy',-look,smile,False,False,-.1,0,k,sg*2)+'</g></g>'
def climbing(x,y,a,z=1.):
    """seen from behind, going up the ladder"""
    sk,shd=SKIN[1],SHADE[1]; c1,c2='#e6dcc4','#5a5866'; W=who(c1,'man'); s=f'<g transform="translate({x},{y:.1f}) scale({.62*z})">'
    for sx in(-1,1): s+=tube([(sx*14,-6,32),(sx*24,36+13*a*sx,28),(sx*20,82+22*a*sx,21)],c2)+el(sx*20,92+22*a*sx,14,9,'#5a3a28')
    s+=f'<path d="{spl([(-10,-128),(-40,-116),(-44,-84),(-34,-40),(-40,14),(0,20),(40,14),(34,-40),(44,-84),(40,-116),(10,-128)],1)}" fill="{c1}"/><path d="{spl([(-10,-128),(-40,-116),(-44,-84),(-34,-40),(-40,14),(0,20),(40,14),(34,-40),(44,-84),(40,-116),(10,-128)],1)}" fill="url(#ssd)"/>'+line([(0,-108),(2,-60),(0,6)],1.8,dark(c1,.5),.5)+line([(-26,-70),(-10,-58)],1.6,dark(c1,.5),.5)+line([(26,-60),(10,-48)],1.6,dark(c1,.5),.5)
    for sx in(-1,1): h=(sx*40,-196+20*a*sx); e=(sx*56,-142+8*a*sx); s+=tube([(sx*36,-104,26),(e[0],e[1],22),(lr(e[0],h[0],.7),lr(e[1],h[1],.7),18)],c1,cap=(1,0))+tube([(lr(e[0],h[0],.6),lr(e[1],h[1],.6),13),(h[0],h[1],11)],sk)+hand(h[0],h[1]-2,-90,sk,shd,'fist',-sx,.95)
    return s+tube([(0,-126,18),(0,-140,17)],sk)+f'<g transform="translate(0,-168) rotate({4*a:.1f}) scale(.9)">'+headL(W,sk,shd,HAIR,0,.6,0,0,0,1,0,0,0,0,back=True)+'</g></g>'
# ---------------------------------------------------------------- the family, by name
#            kind    top/shirt  lower half  skin tone 0..3 (light, mid, lightest, deep)
PEOPLE={'boy':('boy','#e0a02e','#37506e',0),'girl':('girl','#4f9a94','#2f6b67',2),'cousin':('boy','#c8d2d6','#6a4c3a',3),'little':('boy','#9c4f7d','#444444',1),
 'father':('man','#e8e2d2','#4a5568',1),'mother':('woman','#7d2f4b','#b8405e',0),'grandmother':('woman','#e9e4da','#d5cdbd',2),'grandfather':('man','#efe3c2','#f1ead8',0),
 'uncle':('man','#6f8a4c','#43382e',3),'aunt':('woman','#355a86','#5d86b5',1),'neighbour':('man','#8c5140','#3d3a44',1),'oldneighbour':('man','#a9b8c4','#53483d',0),'neighbourwoman':('woman','#9a5a1e','#cf8a35',3),'visitor':('man','#8f8458','#4a4438',1)}
def add_person(name,kind,shirt,lower,skin=0,**look):
    """a new person. shirt must be a colour nobody else wears: it is their identity.
    look: hs (hair: mop curly side oiled wavy receding bald sidegrey plaits bun bunlow granbun), top (shirt tee kurta saree frock),
    pat (chk str dot btt pin), tash (brush thick thin), glass=1, shorts=1, gajra=1, build .85-1.2, jaw 18-27, face .92-1.08, eye 1-1.25, wr 0-1 (wrinkles)"""
    assert shirt not in [p[1] for n,p in PEOPLE.items() if n!=name],'that shirt colour is taken'; WHO[shirt]=look; PEOPLE[name]=(kind,shirt,lower,skin)
def _q(name,q):
    w=WHO.get(PEOPLE[name][1],{}); q.setdefault('grey',w.get('hs') in('bald','sidegrey','granbun')); q.setdefault('tash',bool(w.get('tash'))); q.setdefault('glass',bool(w.get('glass'))); return q
def pose(name,style): STY[(SC,PEOPLE[name][1])]=style; return ''       # knees lap chin back kneeup side | on a cot: thigh fold edge lap
def sitting(name,x,y,k=.92,style=None,**q):
    """on the floor at x,y (y is the floor under them). floor=False,y=560 sits them on the cot. q: smile look up tilt arms(0..1 raised) hands=[(x,y),(x,y)] talk blink hug"""
    if style: pose(name,style)
    a=PEOPLE[name]; return sit(x,y,k,*a,**_q(name,q))
def standing(name,x,y,k=1.,**q):
    """feet at x,y. Move x over time and they walk or run by themselves. q: smile look up tilt arm='wave'|'point' rh=(dx,dy) lh=(dx,dy) from the feet, before scaling"""
    a=PEOPLE[name]; return stand(x,y,k,*a,**_q(name,q))
def fromback(name,x,y,k=1.,**q): a=PEOPLE[name]; return behind(x,y,k,*a,grey=WHO.get(a[1],{}).get('hs') in('bald','sidegrey','granbun'),**q)
def asleep(name,x,y,k=1.,sheet='#d9c9a8',flip=1,smile=.3,restless=0.,up=0.):
    """lying on a mat, head at x,y on a pillow, the body running to the right (flip=-1: to the left), under a sheet that breathes"""
    kind,c1,c2,skin=PEOPLE[name]; W,sk,shd,hair,ph=common(kind,c1,skin,WHO.get(c1,{}).get('hs') in('bald','sidegrey','granbun')); W['c1']=c1; key=(SC,'z',c1); kid=kind in('boy','girl'); n=.72 if kid else 1.
    b=2.6*math.sin(CLK*1.25+ph*5); r_=sm(key,'re',restless,1.2,.5); X=lambda q: 40+q*n
    s=f'<g transform="translate({x:.1f},{y:.1f}) scale({k*flip:.4f},{k:.4f})"><ellipse cx="{X(140):.0f}" cy="26" rx="{190*n:.0f}" ry="16" fill="url(#grd)"/><path d="{spl([(-46,20),(-52,-4),(-30,-16),(22,-16),(44,-4),(40,20),(0,27)],1)}" fill="#efe6d2"/>'+line([(-38,14),(-20,8),(-8,16)],1.6,'#8a7a5c',.5)
    s+=f'<g transform="translate(0,{-20-b*.25:.1f}) rotate({-64+4*r_:.1f}) scale({W["r"]/36:.3f})">'+face(key,W,ph,skin,hair,kind,.5,smile,False,bool(W.get('tash')),up,1,k)+'</g>'
    top=[(X(-8),14),(X(-2),-20-b),(X(34),-44-b),(X(84),-40-b*.8),(X(132),-46-14*r_-b*.4),(X(176),-34-10*r_),(X(226),-26),(X(262),-38),(X(280),-30),(X(284),8),(X(270),24),(X(140),30),(X(20),28)]
    d=spl(top,1); s+=f'<path d="{d}" fill="{sheet}"/><path d="{d}" fill="url(#sdn)"/>'+line([(X(20),-34-b),(X(46),-10),(X(52),20)],2,dark(sheet,.55),.55)+line([(X(120),-40),(X(138),-8),(X(134),22)],2,dark(sheet,.55),.5)+line([(X(214),-24),(X(200),4)],2,dark(sheet,.55),.5)
    s+=f'<path d="{spl([(X(-6),-14-b),(X(20),-30-b),(X(44),-38-b)])}" stroke="{light(sheet,.5)}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    return s+'</g>'
