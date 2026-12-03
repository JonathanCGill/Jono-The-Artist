import math, random
random.seed(4)
W,H=2000,1414
o=[]
a=o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="594mm" height="420mm" font-family="Gelasio, Georgia, serif">')
a('<defs><clipPath id="c"><rect x="40" y="40" width="920" height="1320"/></clipPath>'
  '<clipPath id="band"><rect x="40" y="430" width="920" height="580"/></clipPath><pattern id="hedge" width="10" height="40" patternUnits="userSpaceOnUse"><line x1="5" y1="0" x2="5" y2="40" stroke="#6f8f4e" stroke-width="2"/></pattern></defs>')
a('<rect width="2000" height="1414" fill="#ffffff"/>')
a('<g transform="translate(40,26) scale(0.96)">')
a('<rect x="30" y="30" width="1940" height="1340" fill="#efe8d6"/>')
a('<g clip-path="url(#c)">')
# land
a('<rect x="40" y="40" width="920" height="1320" fill="#f6f1e1"/>')
a('<rect x="40" y="40" width="920" height="390" fill="#eef0d8"/>')
a('<rect x="40" y="1010" width="920" height="350" fill="#eef0d8"/>')
# grid
for x in range(40,961,115): a(f'<line x1="{x}" y1="40" x2="{x}" y2="1360" stroke="#7aa6c9" stroke-width="0.7" opacity="0.6"/>')
for y in range(40,1361,115): a(f'<line x1="40" y1="{y}" x2="960" y2="{y}" stroke="#7aa6c9" stroke-width="0.7" opacity="0.6"/>')
# field boundaries in turbine field
for i in range(5):
    y=120+i*70
    a(f'<path d="M40 {y+30} Q 300 {y-20} 560 {y+10} T 960 {y-10}" fill="none" stroke="#9db27a" stroke-width="1.2" stroke-dasharray="6 4"/>')
# ---- terrain model and contours (50 m interval, index every 100 m)
import numpy as np
from matplotlib import pyplot as _plt
cx,cy=520,780
lx0,ly0=170,1190
RIVER=[(560,1012),(500,1055),(440,1100),(410,1170),(410,1240),(398,1300),(395,1365)]
STREAMS=[RIVER,[(530,905),(545,960),(560,1012)],[(560,1012),(480,1060),(330,1110),(250,1170)]]
def seg_dist(X,Y,pts):
    d=np.full(X.shape,1e9)
    for (x1,y1),(x2,y2) in zip(pts[:-1],pts[1:]):
        vx,vy=x2-x1,y2-y1; L=vx*vx+vy*vy
        t=np.clip(((X-x1)*vx+(Y-y1)*vy)/L,0,1)
        d=np.minimum(d,np.hypot(X-(x1+t*vx),Y-(y1+t*vy)))
    return d
def elev(X,Y):
    X=np.asarray(X,float); Y=np.asarray(Y,float)
    base=100+0.035*(1360-Y)
    roll=16*np.sin((X-600)/85)*np.sin((Y-40)/65)*np.clip((X-600)/80,0,1)*np.clip((430-Y)/60,0,1)
    dx=X-cx; dy=Y-cy; r=np.hypot(dx,dy)
    sx=1+0.45*np.clip((r-150)/200,0,1)
    rr=np.hypot(dx/sx,dy)
    hill=(612-(100+0.035*(1360-cy)))/(1+(rr/150)**2.2)
    d=np.minimum(seg_dist(X,Y,RIVER),1e9)
    ds=min_d=np.minimum(seg_dist(X,Y,STREAMS[1]),seg_dist(X,Y,STREAMS[2]))
    carve=-16*np.exp(-(d/38)**2)-8*np.exp(-(ds/25)**2)*(rr>190)
    qr=np.hypot(X-lx0,Y-ly0)
    e=base+roll+hill+carve
    quarry=-(e-38)/(1+np.exp((qr-118)/5))
    return e+quarry
GX,GY=np.meshgrid(np.arange(36,966,3.0),np.arange(36,1366,3.0))
Z=elev(GX,GY)
levels=list(range(50,651,50))
_cs=_plt.contour(GX,GY,Z,levels=levels)
CONTOURS=[]
for lv,segs in zip(_cs.levels,_cs.allsegs):
    for seg in segs:
        if len(seg)>3: CONTOURS.append((int(lv),seg))
# hill fills first so contours sit on top of them
a(f'<circle cx="{cx}" cy="{cy}" r="175" fill="#e9d2b0"/>')
a(f'<circle cx="{cx}" cy="{cy}" r="120" fill="#e3c69c"/>')
a(f'<circle cx="{cx}" cy="{cy}" r="65" fill="#dbb989"/>')
a(f'<circle cx="{lx0}" cy="{ly0}" r="120" fill="#e6dccb"/>')
for lv,seg in CONTOURS:
    p=" ".join(f"{x:.1f},{y:.1f}" for x,y in seg)
    idx=lv%100==0
    a(f'<polyline points="{p}" fill="none" stroke="#c0773a" stroke-width="{1.6 if idx else 0.8}" opacity="{0.95 if idx else 0.8}"/>')
# hedge band
a('<rect x="40" y="955" width="920" height="40" fill="url(#hedge)" opacity="0.8"/>')
# river
a('<path d="M560 1012 C 540 1050, 470 1060, 440 1100 S 400 1180, 410 1240 S 390 1320, 395 1365" fill="none" stroke="#3d86c6" stroke-width="7" stroke-linecap="round"/>')
# stream (wiggly) from hill to road
pts=[]
for t in range(0,41):
    y=950+t*1.5+ (t/40)*0
    pts.append(f'{530+ (t/40)*30 + 6*math.sin(t*1.3):.1f},{(905+t*2.6):.1f}')
a(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#3d86c6" stroke-width="3"/>')
a('<path d="M560 1012 Q 480 1060 330 1110 Q 280 1130 250 1170" fill="none" stroke="#3d86c6" stroke-width="3"/>')
# 100-year flood (1% annual chance): low ground beside the river and the Moletown stream, plus the quarry basin
from scipy import ndimage as _ndi
def _sample(pts,step=4):
    out=[]
    for (x1,y1),(x2,y2) in zip(pts[:-1],pts[1:]):
        n=max(1,int(np.hypot(x2-x1,y2-y1)//step))
        for k in range(n): out.append((x1+(x2-x1)*k/n,y1+(y2-y1)*k/n))
    out.append(pts[-1]); return np.array(out)
_S=np.vstack([_sample(RIVER),_sample(STREAMS[2]),_sample(STREAMS[1])])
_SE=elev(_S[:,0],_S[:,1])
_gx=GX.ravel(); _gy=GY.ravel(); _best=np.full(_gx.shape,1e9); _wl=np.zeros(_gx.shape)
for (sx_,sy_),se_ in zip(_S,_SE):
    d_=np.hypot(_gx-sx_,_gy-sy_); m_=d_<_best; _best[m_]=d_[m_]; _wl[m_]=se_
_best=_best.reshape(GX.shape); _wl=_wl.reshape(GX.shape)
FLOOD_RISE=6.0
_mask=(Z<_wl+FLOOD_RISE)&(Z>_wl-12)&(_best<140)
_mask&=(GY>1004)|(seg_dist(GX,GY,STREAMS[1])<14)
_mask|=np.hypot(GX-lx0,GY-ly0)<126
_lab,_n=_ndi.label(_mask)
_keep=set(_lab[_best<6].ravel())-{0}
_mask=np.isin(_lab,list(_keep))
_mask=_ndi.binary_closing(_ndi.binary_opening(_mask,iterations=2),iterations=3)
_fc=_plt.contour(GX,GY,_mask.astype(float),levels=[0.5])
FLOODSEGS=[seg for seg in _fc.allsegs[0] if len(seg)>8]
a('<defs><pattern id="floodhatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="9" stroke="#3d86c6" stroke-width="1.3" opacity="0.55"/></pattern></defs>')
_fd=" ".join("M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in seg)+" Z" for seg in FLOODSEGS)
a(f'<path d="{_fd}" fill="#d6e9f8" fill-opacity="0.45" fill-rule="evenodd"/>')
a(f'<path d="{_fd}" fill="url(#floodhatch)" fill-rule="evenodd"/>')
a(f'<path d="{_fd}" fill="none" stroke="#1d5f9c" stroke-width="1.8" stroke-dasharray="9 3 2 3"/>')
FLOOD_Q=float(elev(lx0+118,ly0-10))
# reservoirs and dams
a('<path d="M395 1110 Q 400 1100 425 1102 Q 462 1108 466 1140 Q 468 1172 450 1190 L 398 1190 Q 380 1160 395 1110 Z" fill="#bfe0f5" stroke="#3d86c6" stroke-width="2"/>')
a('<line x1="392" y1="1193" x2="456" y2="1193" stroke="#333" stroke-width="5"/>')
a('<g transform="rotate(-25 335 1102)"><ellipse cx="340" cy="1102" rx="42" ry="17" fill="#bfe0f5" stroke="#3d86c6" stroke-width="2"/><line x1="298" y1="1086" x2="298" y2="1118" stroke="#333" stroke-width="5"/></g>')
# woodland
import random as _r
_r.seed(11)
def wood(path,box,n,conifer=0.4):
    a(f'<path d="{path}" fill="#cfe3b4" stroke="#5f8a45" stroke-width="1.5" stroke-dasharray="2 3"/>')
    x0,y0,x1,y1=box; placed=0; tries=0
    while placed<n and tries<2000:
        tries+=1
        x=_r.uniform(x0,x1); y=_r.uniform(y0,y1)
        o.append(f'<!--t-->')
        o.pop()
        trees.append((x,y,_r.random()<conifer)); placed+=1
def drawtrees(pts):
    for x,y,c in pts:
        if c: a(f'<path d="M{x:.0f} {y-7:.0f} l5 9 h-10 z M{x:.0f} {y+2:.0f} v4" fill="#3f7a3a" stroke="#3f7a3a" stroke-width="1.2"/>')
        else: a(f'<circle cx="{x:.0f}" cy="{y-3:.0f}" r="4.5" fill="none" stroke="#3f7a3a" stroke-width="1.5"/><line x1="{x:.0f}" y1="{y+1:.0f}" x2="{x:.0f}" y2="{y+6:.0f}" stroke="#3f7a3a" stroke-width="1.5"/>')
# roads
def road(d,w=14,col="#f2b544"):
    a(f'<path d="{d}" fill="none" stroke="#333" stroke-width="{w+4}" stroke-linecap="butt"/>')
    a(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="butt"/>')
AROAD="#e2675a"
road('M590 40 L590 330 Q590 400 560 430 L540 600',14,AROAD)
road('M30 430 L970 430')
road('M30 1010 L970 1010',14,AROAD)
road('M110 430 Q 85 520 110 620 L110 1010 L120 1110',10)
# footpath dotted
a('<path d="M445 920 Q 360 1000 300 1050 Q 250 1090 215 1120" fill="none" stroke="#2f7d3a" stroke-width="3" stroke-dasharray="3 8" stroke-linecap="round"/>')
# field boundaries (middle band)
for d in ["M230 446 L232 950","M120 700 L230 700","M820 446 L818 790","M820 600 L958 600","M640 446 L655 560"]:
    a(f'<path d="{d}" fill="none" stroke="#7f9f5f" stroke-width="1.4" stroke-dasharray="5 3"/>')
# railway (mineral line, factory to quarry)
def poly_ticks(pts,step=14,half=5):
    out=[]
    for (x1,y1),(x2,y2) in zip(pts[:-1],pts[1:]):
        L=math.hypot(x2-x1,y2-y1); n=int(L//step)
        ux,uy=(x2-x1)/L,(y2-y1)/L
        for k in range(1,n+1):
            px,py=x1+ux*k*step,y1+uy*k*step
            out.append(f'<line x1="{px-uy*half:.1f}" y1="{py+ux*half:.1f}" x2="{px+uy*half:.1f}" y2="{py-ux*half:.1f}" stroke="#111" stroke-width="1.6"/>')
    return out
RAIL=[(92,416),(74,445),(74,1000),(76,1080),(92,1122),(118,1146)]
a(f'<polyline points="{" ".join(f"{x},{y}" for x,y in RAIL)}" fill="none" stroke="#111" stroke-width="3"/>')
for t in poly_ticks(RAIL): a(t)
# power line with pylons: turbines -> substation -> factory, and substation -> Hilltown
def powerline(pts):
    a(f'<polyline points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="none" stroke="#333" stroke-width="1.1"/>')
    for (x1,y1),(x2,y2) in zip(pts[:-1],pts[1:]):
        L=math.hypot(x2-x1,y2-y1); n=max(1,int(L//48))
        for k in range(n+1):
            px,py=x1+(x2-x1)*k/n,y1+(y2-y1)*k/n
            a(f'<rect x="{px-2.5:.1f}" y="{py-2.5:.1f}" width="5" height="5" fill="#333"/>')
powerline([(880,352),(660,372),(532,384)])
powerline([(498,386),(270,398)])
powerline([(516,396),(560,520),(601,623)])
a('<rect x="498" y="372" width="34" height="24" fill="#5c5c5c" stroke="#222" stroke-width="1.5"/><path d="M503 377 l24 14 M527 377 l-24 14" stroke="#ddd" stroke-width="1"/>')
# passenger railway: Hill Town International Airport to Hilltown
PRAIL=[(462,222),(462,262),(465,300),(465,445),(466,520),(468,584)]
a(f'<polyline points="{" ".join(f"{x},{y}" for x,y in PRAIL)}" fill="none" stroke="#111" stroke-width="3"/>')
for t in poly_ticks(PRAIL): a(t)
def station(x,y,rot=0):
    a(f'<rect x="{x-9}" y="{y-6}" width="18" height="12" fill="#d0342c" stroke="#111" stroke-width="1.5" transform="rotate({rot} {x} {y})"/>')
# flow arrows
def flow(x,y,deg,col="#1d5f9c"):
    a(f'<path d="M-6 -5 L4 0 L-6 5" transform="translate({x},{y}) rotate({deg})" fill="none" stroke="{col}" stroke-width="2.2"/>')
flow(416,1210,95); flow(398,1330,92); flow(452,1072,160); flow(268,1150,135); flow(538,950,75)
# turbines
def turb(x,y,s=1):
    a(f'<g transform="translate({x},{y}) scale({s})" stroke="#1d4f8a" stroke-width="2" fill="none"><line x1="0" y1="0" x2="0" y2="24"/><line x1="0" y1="0" x2="0" y2="-14"/><line x1="0" y1="0" x2="12" y2="7"/><line x1="0" y1="0" x2="-12" y2="7"/><circle cx="0" cy="0" r="2" fill="#1d4f8a"/></g>')
TURBINES=[(690,250),(790,232),(905,165),(720,330),(840,285),(915,330),(640,345),(440,330)]
for x,y in TURBINES: turb(x,y)
# airport
a('<g transform="rotate(-5 320 140)">')
a('<rect x="70" y="85" width="500" height="44" fill="#6b6b6b" stroke="#222" stroke-width="2"/>')
for yy in range(90,125,6):
    a(f'<rect x="72" y="{yy}" width="10" height="3" fill="#fff"/><rect x="558" y="{yy}" width="10" height="3" fill="#fff"/>')
for x in range(118,525,30): a(f'<rect x="{x}" y="105" width="16" height="4" fill="#fff"/>')
a('<text x="0" y="0" font-size="18" fill="#fff" font-family="Arial" font-weight="bold" text-anchor="middle" transform="translate(92,107) rotate(90)">08</text><text x="0" y="0" font-size="18" fill="#fff" font-family="Arial" font-weight="bold" text-anchor="middle" transform="translate(548,107) rotate(-90)">26</text>')
a('<rect x="110" y="160" width="400" height="16" fill="#8d8d8d" stroke="#222" stroke-width="1.5"/>')
a('<rect x="200" y="129" width="12" height="31" fill="#8d8d8d" stroke="#222" stroke-width="1.5"/><rect x="420" y="129" width="12" height="31" fill="#8d8d8d" stroke="#222" stroke-width="1.5"/>')
import math as _m2
a('<clipPath id="nest"><ellipse cx="340" cy="200" rx="80" ry="32"/></clipPath>')
a('<ellipse cx="340" cy="200" rx="80" ry="32" fill="#c9b48a" stroke="#222" stroke-width="2.5"/>')
a('<g clip-path="url(#nest)" stroke="#5b4a30" stroke-width="1.6" fill="none">')
import random as _rn
_rn.seed(7)
for _ in range(46):
    x0=_rn.uniform(250,430); ang=_rn.uniform(-1.1,1.1)
    a(f'<line x1="{x0-60*_m2.sin(ang):.1f}" y1="{200-60*_m2.cos(ang):.1f}" x2="{x0+60*_m2.sin(ang):.1f}" y2="{200+60*_m2.cos(ang):.1f}"/>')
a('</g>')
a('<ellipse cx="340" cy="200" rx="34" ry="12" fill="#efe3c4" stroke="#5b4a30" stroke-width="1.5"/>')
a('<ellipse cx="340" cy="200" rx="80" ry="32" fill="none" stroke="#222" stroke-width="2.5"/>')
a('<rect x="150" y="177" width="108" height="26" fill="#b9b9b9" stroke="#555" stroke-width="1"/>')
for k in range(5): a(f'<path d="M{160+k*20} 179 l6 10 l6 -10" fill="none" stroke="#fff" stroke-width="1.2"/>')
a('<rect x="445" y="176" width="40" height="28" fill="#4a4a4a" stroke="#222" stroke-width="2"/>')
a('<rect x="500" y="182" width="12" height="12" fill="#222"/><circle cx="506" cy="188" r="3" fill="#ffd34d"/>')
a('</g>')
# factory taxiway to the apron
a('<path d="M205 292 L205 212" fill="none" stroke="#222" stroke-width="18"/><path d="M205 292 L205 212" fill="none" stroke="#8d8d8d" stroke-width="15"/><path d="M205 290 L205 214" fill="none" stroke="#f2c94c" stroke-width="1.5" stroke-dasharray="6 4"/>')
# perimeter fence
FENCE=[(48,96),(582,50),(582,252),(214,262),(196,262),(48,266),(48,96)]
def fence(pts):
    a(f'<polyline points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="none" stroke="#3a3a3a" stroke-width="1.2"/>')
    for (x1,y1),(x2,y2) in zip(pts[:-1],pts[1:]):
        L=math.hypot(x2-x1,y2-y1); n=int(L//14)
        for k in range(1,n):
            px,py=x1+(x2-x1)*k/n,y1+(y2-y1)*k/n
            a(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.4" fill="#3a3a3a"/>')
fence(FENCE[:4]); fence(FENCE[4:])
a('<path d="M214 256 v12 M196 256 v12" stroke="#3a3a3a" stroke-width="2"/>')
a('<rect x="312" y="250" width="22" height="10" fill="#eef0d8"/><path d="M312 249 v12 M334 248 v12" stroke="#3a3a3a" stroke-width="2"/>')
# terminal car park
a('<rect x="348" y="266" width="70" height="26" fill="#d9d9d9" stroke="#555" stroke-width="1"/>')
for k in range(6): a(f'<line x1="{354+k*11}" y1="268" x2="{354+k*11}" y2="278" stroke="#fff" stroke-width="1.2"/>')
a('<rect x="404" y="278" width="12" height="12" fill="#1d5f9c"/><text x="410" y="288" font-size="10" font-weight="bold" fill="#fff" text-anchor="middle" font-family="Arial">P</text>')
# crash probability contours around the runway
CRASH=[(1000,300,42),(25000,410,78),(100000,540,125)]
a('<g transform="rotate(-5 320 140)">')
for p,rx,ry in CRASH:
    a(f'<ellipse cx="320" cy="107" rx="{rx}" ry="{ry}" fill="none" stroke="#b02a2a" stroke-width="1.6" stroke-dasharray="2 5" stroke-linecap="round"/>')
a('</g>')
a('<path d="M340 232 L300 280 L300 430" fill="none" stroke="#333" stroke-width="6"/><path d="M340 232 L300 280 L300 430" fill="none" stroke="#f7e6a8" stroke-width="3"/>')
a('<g transform="translate(110,215) rotate(-50)" fill="#1d4f8a"><path d="M0 -14 L2 -4 L12 2 L12 5 L2 2 L1 10 L5 13 L5 15 L0 13 L-5 15 L-5 13 L-1 10 L-2 2 L-12 5 L-12 2 L-2 -4 Z"/></g>')
# factory
a('<path d="M300 352 L268 352" fill="none" stroke="#333" stroke-width="6"/><path d="M300 352 L268 352" fill="none" stroke="#f7e6a8" stroke-width="3"/>')
a('<g transform="translate(70,290) scale(1.2) translate(-70,-295)">')
a('<rect x="70" y="295" width="165" height="105" fill="#4a4a4a" stroke="#222" stroke-width="2"/>')
for i in range(8):
    x=78+i*19
    a(f'<path d="M{x} 315 l13 -12 v12" fill="none" stroke="#9a9a9a" stroke-width="1.6"/>')
a('<rect x="80" y="330" width="70" height="60" fill="#5c5c5c" stroke="#9a9a9a" stroke-width="1"/>')
a('<rect x="160" y="330" width="65" height="28" fill="#5c5c5c" stroke="#9a9a9a" stroke-width="1"/>')
for x,y in [(196,378),(216,378)]:
    a(f'<circle cx="{x}" cy="{y}" r="6" fill="#efe8d6" stroke="#222" stroke-width="1.5"/><circle cx="{x}" cy="{y}" r="2" fill="#222"/>')
a('<rect x="160" y="366" width="20" height="24" fill="#5c5c5c" stroke="#9a9a9a" stroke-width="1"/>')
a('</g>')
# aquifer (underground) on plan
a('<path d="M240 1235 C 420 1240, 640 1120, 650 1000 S 600 880, 560 820" fill="none" stroke="#3d86c6" stroke-width="3" stroke-dasharray="10 7" opacity="0.9"/>')
# pilgrims' way along hedge line, crossing the stream by a footbridge
a('<rect x="110" y="984" width="850" height="12" fill="#f3ead2"/>')
a('<line x1="110" y1="990" x2="960" y2="990" stroke="#8a3b2a" stroke-width="2.2" stroke-dasharray="8 4 2 4"/>')
a('<path d="M538 980 Q550 974 562 980 M538 1000 Q550 1006 562 1000" fill="none" stroke="#222" stroke-width="2"/>')
for i,x in enumerate([466,484,502,520,580,598,616]):
    a(f'<g transform="translate({x},982)"><circle cx="0" cy="-3" r="2.2" fill="#3a2a1a"/><path d="M-2.5 5 L0 -1 L2.5 5 Z" fill="{"#7fae6a" if i%2 else "#e8e2d4"}" stroke="#3a2a1a" stroke-width="0.6"/></g>')
# flower meadows
import random as _rf
_rf.seed(3)
def meadow(x0,y0,x1,y1,n):
    for _ in range(n):
        x=_rf.uniform(x0,x1); y=_rf.uniform(y0,y1); c=_rf.choice(["#d9483b","#d9483b","#e0703a","#9b6bc4","#e6c84a"])
        a(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="2.6" fill="{c}"/>')
meadow(300,1252,382,1350,45)
meadow(735,895,800,950,30)
# main hill spiral (clock)
def spiral(cx,cy,R,turns):
    p=[]
    n=400
    for i in range(n+1):
        t=i/n; ang=-math.pi/2+t*turns*2*math.pi; r=R*t
        p.append(f'{cx+r*math.cos(ang):.1f},{cy+r*math.sin(ang):.1f}')
    return " ".join(p)
a(f'<circle cx="{cx}" cy="{cy}" r="175" fill="none" stroke="#5e4b36" stroke-width="9"/>')
a(f'<circle cx="{cx}" cy="{cy}" r="175" fill="none" stroke="#cdb48f" stroke-width="5" stroke-dasharray="9 3"/>')
a(f'<polyline points="{spiral(cx,cy,160,3)}" fill="none" stroke="#7a4a1e" stroke-width="5"/>')
for r,n in [(142,30),(92,20),(46,10)]:
    for k in range(n):
        ang=2*math.pi*k/n+0.05
        deg=math.degrees(ang)%360
        if abs(deg-90)<14: continue
        if r==142 and 150<deg<190: continue
        if r==46 and (deg>200 or deg<-20 or 230<deg<330): continue
        x=cx+r*math.cos(ang); y=cy+r*math.sin(ang)
        if k%4==2:
            a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#6aa84f" stroke="#2f6b2f" stroke-width="1"/>')
        else:
            rot=deg+90
            a(f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.0f})"><rect x="-4.5" y="-3.5" width="9" height="7" fill="#e9e1d0" stroke="#3a2a1a" stroke-width="1"/><rect x="-4.5" y="-3.5" width="9" height="3" fill="#c0503a"/></g>')
# stairs beside the falls
for yy in range(cy+18,cy+170,7):
    a(f'<line x1="{cx-17}" y1="{yy}" x2="{cx-10}" y2="{yy}" stroke="#5e4b36" stroke-width="1.3"/>')
a(f'<line x1="{cx-17}" y1="{cy+16}" x2="{cx-17}" y2="{cy+170}" stroke="#5e4b36" stroke-width="1"/><line x1="{cx-10}" y1="{cy+16}" x2="{cx-10}" y2="{cy+170}" stroke="#5e4b36" stroke-width="1"/>')
# waterfall cascades from summit
a(f'<rect x="{cx-5}" y="{cy+8}" width="10" height="170" fill="#bfe0f5"/>')
a(f'<line x1="{cx}" y1="{cy+8}" x2="{cx}" y2="{cy+185}" stroke="#3d86c6" stroke-width="4"/>')
for r in (27,80,133):
    a(f'<ellipse cx="{cx}" cy="{cy+r+6}" rx="13" ry="5" fill="#bfe0f5" stroke="#3d86c6" stroke-width="2"/>')
    for k in (-1,0,1):
        a(f'<path d="M{cx+k*6-3} {cy+r-4} l3 6 l3 -6" fill="none" stroke="#1d5f9c" stroke-width="1.5"/>')
# arch outlet in wall
a(f'<path d="M{cx-14} {cy+184} L{cx-14} {cy+172} Q{cx} {cy+158} {cx+14} {cy+172} L{cx+14} {cy+184}" fill="#3d86c6" stroke="#5e4b36" stroke-width="3"/>')
# castle at summit
a(f'<g transform="translate({cx},{cy-6})" fill="#8a7a66" stroke="#222" stroke-width="1.5"><rect x="-14" y="-10" width="28" height="14"/>'
  '<rect x="-17" y="-18" width="8" height="22"/><rect x="9" y="-18" width="8" height="22"/>'
  '<path d="M-17 -18 v-4 h3 v3 h2 v-3 h3 v4" /><path d="M9 -18 v-4 h3 v3 h2 v-3 h3 v4"/>'
  '<path d="M-2 4 v-6 q2 -3 4 0 v6" fill="#222"/>'
  '<line x1="-13" y1="-22" x2="-13" y2="-32" stroke="#222" stroke-width="1"/><path d="M-13 -32 l9 2.5 l-9 2.5 z" fill="#d9483b" stroke="none"/>'
  '<line x1="13" y1="-22" x2="13" y2="-32" stroke="#222" stroke-width="1"/><path d="M13 -32 l9 2.5 l-9 2.5 z" fill="#d9483b" stroke="none"/></g>')
# gate in town wall
for gx,gy,rot in [(529,603,-3),(551,606,6)]:
    a(f'<rect x="{gx-5}" y="{gy-6}" width="10" height="12" fill="#5e4b36" stroke="#222" stroke-width="1" transform="rotate({rot} {gx} {gy})"/>')
a('<path d="M534 610 Q540 600 546 610" fill="none" stroke="#222" stroke-width="2"/>')
# town abbreviations on the terraces
for t,deg in [("PO",332),("Sch",208),("PH",28),("Mkt",262)]:
    an=math.radians(deg); x=cx+117*math.cos(an); y=cy+117*math.sin(an)
    a(f'<text x="{x:.0f}" y="{y+4:.0f}" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#222" stroke="#e9d2b0" stroke-width="3" paint-order="stroke">{t}</text>')
# viewpoint at the castle
def viewpoint(x,y,s=1):
    a(f'<g transform="translate({x},{y}) scale({s})"><circle r="3" fill="#1d5f9c"/>'+"".join(f'<line x1="{4*math.cos(math.radians(d)):.1f}" y1="{4*math.sin(math.radians(d)):.1f}" x2="{11*math.cos(math.radians(d)):.1f}" y2="{11*math.sin(math.radians(d)):.1f}" stroke="#1d5f9c" stroke-width="1.6"/>' for d in range(200,341,35))+'</g>')
viewpoint(cx-40,cy+4)
# clock numerals
for h in range(1,13):
    ang=-math.pi/2+h*math.pi/6
    x=cx+215*math.cos(ang); y=cy+215*math.sin(ang)+9
    a(f'<text x="{x:.0f}" y="{y:.0f}" font-size="28" font-weight="bold" text-anchor="middle" fill="#222">{h}</text>')
a(f'<text x="{cx}" y="{cy-2}" font-size="11" text-anchor="middle" fill="#3a2a1a" dx="-34" dy="-24">▲ 612</text>')
# forests
def forest(pathd,inside,n,con):
    a(f'<path d="{pathd}" fill="#cfe3b4" stroke="#5f8a45" stroke-width="1.5" stroke-dasharray="2 3"/>')
    from matplotlib.path import Path as _P
    import re
    nums=list(map(float,re.findall(r"-?\d+\.?\d*",pathd)))
    poly=list(zip(nums[0::2],nums[1::2]))
    P=_P(poly); xs=[p[0] for p in poly]; ys=[p[1] for p in poly]
    pts=[]; t=0
    while len(pts)<n and t<5000:
        t+=1; x=_r.uniform(min(xs),max(xs)); y=_r.uniform(min(ys),max(ys))
        if P.contains_point((x,y),radius=-10) and all((x-a2)**2+(y-b2)**2>18**2 for a2,b2,_ in pts):
            pts.append((x,y,_r.random()<con))
    drawtrees(pts)
forest("M790 820 L860 800 L940 815 L955 870 L940 940 L870 950 L800 935 L780 880 Z",None,32,0.7)
forest("M462 1235 L520 1230 L575 1240 L582 1300 L565 1350 L500 1352 L470 1320 L458 1270 Z",None,26,0.2)
# cathedral (cruciform, oriented east)
a('<g transform="translate(392,812)">'
  '<rect x="-30" y="-14" width="70" height="28" rx="4" fill="#efe3c4" opacity="0.9"/>'
  '<rect x="-24" y="-5" width="50" height="10" fill="#2e2e2e"/>'
  '<rect x="8" y="-13" width="9" height="26" fill="#2e2e2e"/>'
  '<path d="M26 -5 A5 5 0 0 1 26 5 Z" fill="#2e2e2e"/>'
  '<rect x="-27" y="-7" width="9" height="14" fill="#2e2e2e" stroke="#efe3c4" stroke-width="1"/>'
  '<line x1="-22.5" y1="-6" x2="-22.5" y2="6" stroke="#efe3c4" stroke-width="1.5"/><line x1="-26" y1="0" x2="-19" y2="0" stroke="#efe3c4" stroke-width="1.5"/>'
  '</g>')
# duck flight line
a('<path d="M955 610 Q 700 520 420 560 T 60 545" fill="none" stroke="#2f6b5a" stroke-width="1.6" stroke-dasharray="1 7" stroke-linecap="round"/>')
for x,y,rot in [(880,580,-158),(760,548,-170),(240,553,180),(150,548,178)]:
    a(f'<g transform="translate({x},{y}) rotate({rot})"><path d="M-8 -5 Q0 0 -8 5 M0 0 L8 0" fill="none" stroke="#2f6b5a" stroke-width="2"/><circle cx="8" cy="0" r="2.4" fill="#2e7d4f"/></g>')
# Moletown quarry: rock-face hachures pointing into the pit
for k in range(64):
    ang=2*math.pi*k/64
    if abs(math.degrees(ang)-337)<6: continue
    x1=lx0+124*math.cos(ang); y1=ly0+124*math.sin(ang)
    x2=lx0+108*math.cos(ang); y2=ly0+108*math.sin(ang)
    px=-math.sin(ang)*3.5; py=math.cos(ang)*3.5
    a(f'<polygon points="{x1+px:.1f},{y1+py:.1f} {x1-px:.1f},{y1-py:.1f} {x2:.1f},{y2:.1f}" fill="#4a3a2a"/>')
a(f'<circle cx="{lx0}" cy="{ly0}" r="125" fill="none" stroke="#4a3a2a" stroke-width="1.5"/>')
# underground town beneath the quarry floor (dashed)
a(f'<circle cx="{lx0}" cy="{ly0}" r="70" fill="none" stroke="#7a4a1e" stroke-width="2" stroke-dasharray="8 6"/>')
a(f'<polyline points="{spiral(lx0,ly0,100,2)}" fill="none" stroke="#7a4a1e" stroke-width="3" stroke-dasharray="10 6"/>')
for r,n in [(88,14),(48,9)]:
    for k in range(n):
        ang=2*math.pi*k/n+0.2
        a(f'<rect x="{lx0+r*math.cos(ang)-3:.1f}" y="{ly0+r*math.sin(ang)-3:.1f}" width="6" height="6" fill="none" stroke="#3a2a1a" stroke-width="1.2" stroke-dasharray="2 1.5"/>')
# ramp track down into the quarry
a(f'<path d="M{lx0+20} {ly0-8} L{lx0+128} {ly0-54}" fill="none" stroke="#222" stroke-width="5"/><path d="M{lx0+20} {ly0-8} L{lx0+128} {ly0-54}" fill="none" stroke="#f6f1e1" stroke-width="2.5"/>')
# shafts and adit
for x,y in [(lx0-40,ly0-30),(lx0+30,ly0+45),(lx0-20,ly0+60)]:
    a(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff" stroke="#222" stroke-width="1.5"/><circle cx="{x}" cy="{y}" r="1.6" fill="#222"/>')
a(f'<path d="M{lx0-118} {ly0+40} l10 -4 l0 8 z" fill="#222"/>')
a('</g>')
# section line A-B on plan
SA=(682,590); SB=(74,1300)
a(f'<line x1="{SA[0]}" y1="{SA[1]}" x2="{SB[0]}" y2="{SB[1]}" stroke="#b02a2a" stroke-width="1.6" stroke-dasharray="14 4 3 4"/>')
for (x,y),t in [(SA,"A"),(SB,"B")]:
    a(f'<circle cx="{x}" cy="{y}" r="11" fill="#fbf7ea" stroke="#b02a2a" stroke-width="1.6"/><text x="{x}" y="{y+5}" font-size="14" font-weight="bold" text-anchor="middle" fill="#b02a2a">{t}</text>')
a('<g>')
a('</g>')
# labels
def lab(x,y,t,s=22,c="#222",it=True,rot=0,anchor="start",w="normal"):
    a(f'<text x="{x}" y="{y}" font-size="{s}" fill="{c}" font-style="{"italic" if it else "normal"}" font-weight="{w}" text-anchor="{anchor}" transform="rotate({rot} {x} {y})" letter-spacing="1">{t}</text>')
lab(752,410,"Turbine Fields",22,"#1d4f8a")
lab(cx+18,cy+60,"Falls",15,"#1d5f9c",True)
lab(392,846,"Cathedral",13,"#3a2a1a",True,0,"middle")
lab(cx+26,cy-14,"Castle",13,"#3a2a1a",True)
lab(868,792,"Hill Wood",15,"#2f5f2a",True,0,"middle")
lab(520,1222,"Mole Wood",14,"#2f5f2a",True,0,"middle")
lab(470,1108,"Reservoir",12,"#1d5f9c",True)
lab(464,1200,"Dam",12,"#222",True)
lab(296,1158,"Dam",12,"#222",True,0,"middle")
lab(805,982,"Pilgrims\u2019 Way",14,"#8a3b2a",True)
lab(300,1374-30,"",1)
lab(345,1372-20,"",1)
lab(302,1246,"Meadows",12,"#8a3b2a",True)
lab(560,540,"Flight of ducks",13,"#2f6b5a",True,-3)
a('<text x="640" y="1072" font-size="12.5" font-style="italic" fill="#1d5f9c" stroke="#eef0d8" stroke-width="3" paint-order="stroke" transform="rotate(-28 640 1072)">100-year flood plain</text>')
a(f'<text x="{lx0}" y="{ly0+150}" font-size="12" font-style="italic" font-weight="bold" fill="#1d5f9c" text-anchor="middle" stroke="#eef0d8" stroke-width="3" paint-order="stroke">Floods: 1% chance a year</text>')
lab(760,700,"HILLTOWN",30,"#222",False,0,"start","bold")
lab(90,1020-35,"",14)
lab(196,1045,"Moletown",24,"#5a3a1a",True,-12)
lab(206,1066,"Quarry (town below ground)",12,"#5a3a1a",True,-12)
lab(lx0-34,ly0-38,"Shaft",10,"#222",True)
lab(lx0-112,ly0+30,"Adit",10,"#222",True)
lab(lx0+70,ly0-46,"Track",10,"#222",True,-23)
def roadno(x,y,t,col):
    w=len(t)*8+10
    a(f'<rect x="{x-w/2:.0f}" y="{y-9}" width="{w}" height="18" fill="{col}" stroke="#222" stroke-width="1.2"/>')
    a(f'<text x="{x}" y="{y+5}" font-size="12" font-weight="bold" text-anchor="middle" font-family="Arial" fill="#111">{t}</text>')
roadno(590,300,"A412",AROAD); roadno(370,430,"B3060","#f2b544"); roadno(860,1010,"A49",AROAD); roadno(110,880,"B3061","#f2b544")
lab(522,178,"Control Twr",11,"#222",True,-5)
def crashlab(t,x,y,rot=-5):
    a(f'<text x="{x}" y="{y}" font-size="10.5" fill="#b02a2a" font-style="italic" text-anchor="middle" stroke="#eef0d8" stroke-width="3" paint-order="stroke" transform="rotate({rot} {x} {y})">{t}</text>')
def on_ellipse(rx,ry,th):
    t=math.radians(th); gx,gy=rx*math.cos(t),107-140+ry*math.sin(t)
    r=math.radians(-5)
    x=320+gx*math.cos(r)-gy*math.sin(r); y=140+gx*math.sin(r)+gy*math.cos(r)
    tx,ty=-rx*math.sin(t),ry*math.cos(t)
    ang=math.degrees(math.atan2(tx*math.sin(r)+ty*math.cos(r),tx*math.cos(r)-ty*math.sin(r)))
    if ang>90: ang-=180
    if ang<-90: ang+=180
    return x,y,ang
for (p,rx,ry),th,txt in zip(CRASH,(35,48,62),("1:1 000 per year","1:25 000 per year","1:100 000 per year")):
    x,y,ang=on_ellipse(rx,ry,th)
    crashlab(txt,round(x),round(y)+4,round(ang))
lab(128,238,f"Aerodrome elev {elev(320,140):.0f} m",11,"#1d4f8a",True)
lab(515,412,"Sub Sta",10,"#222",True,0,"middle")
lab(60,700,"Railway",11,"#111",True,-90)
lab(84,452,"LC",9,"#111",False); lab(84,1026,"LC",9,"#111",False)
lab(560,600,"Gate",11,"#3a2a1a",True)
# spot heights
for x,y in [(870,520),(300,880),(700,1080),(250,560),(lx0+52,ly0+18),(880,470)]:
    if x>590 and y>1030: continue
    a(f'<circle cx="{x}" cy="{y}" r="1.8" fill="#222"/>')
    a(f'<text x="{x+4}" y="{y+4}" font-size="10" fill="#222">{elev(x,y):.0f}</text>')
# contour labels on index contours, kept clear of features
EXCL=[(60,55,640,265),(55,270,290,430),(860,45,965,135),(330,590,710,975),(30,410,970,452),(30,950,970,1030),(40,1060,300,1320),
      (280,1070,480,1205),(770,780,965,960),(450,1215,600,1360),(580,1030,960,1360),(740,670,965,720),(680,230,920,265),(290,1240,400,1360)]
placed=[]
for h_ in range(1,13):
    an=-math.pi/2+h_*math.pi/6
    EXCL.append((cx+215*math.cos(an)-30,cy+215*math.sin(an)-30,cx+215*math.cos(an)+30,cy+215*math.sin(an)+30))
EXCL+= [(500,40,680,460),(540,470,680,560)]
for lv,seg in CONTOURS:
    if lv%100: continue
    for k in range(5,len(seg)-5,6):
        x,y=seg[k]
        if not(48<x<950 and 48<y<1350): continue
        if any(x0<=x<=x1 and y0<=y<=y1 for x0,y0,x1,y1 in EXCL): continue
        if any(math.hypot(x-px,y-py)<160 for px,py in placed): continue
        dx,dy=seg[k+3][0]-seg[k-3][0],seg[k+3][1]-seg[k-3][1]
        ang=math.degrees(math.atan2(dy,dx))
        if ang>90: ang-=180
        if ang<-90: ang+=180
        a(f'<text x="{x:.0f}" y="{y+4:.0f}" font-size="11" fill="#a85a26" text-anchor="middle" stroke="#f6f1e1" stroke-width="3" paint-order="stroke" transform="rotate({ang:.0f} {x:.0f} {y:.0f})">{lv}</text>')
        placed.append((x,y))
a('<text x="70" y="93" font-size="18" fill="#1d4f8a" font-style="italic" letter-spacing="1" stroke="#eef0d8" stroke-width="4" paint-order="stroke" transform="rotate(-5 70 93)">Hill Town International Airport (HTIA)</text>')
lab(150,284,"Factory",15,"#222",True,0,"middle")
lab(358,252,"Terminal",12,"#222",True,-5)
lab(392,1330,"River",20,"#2a6aa8",True,-80)
lab(620,1000,"",12)
# bridge
for bx in (545,577):
    a(f'<path d="M{bx-4} 994 L{bx} 1000 L{bx} 1020 L{bx-4} 1026" fill="none" stroke="#222" stroke-width="2.5" transform="{"" if bx==545 else f"translate({2*bx},0) scale(-1,1)"}"/>')
# willow
a('<g transform="translate(588,955) scale(0.8)" stroke="#2f6b2f" stroke-width="1.6" fill="none"><line x1="0" y1="8" x2="0" y2="-8"/>'
  '<path d="M0 -8 q-8 2 -10 12"/><path d="M0 -8 q8 2 10 12"/><path d="M0 -8 q-4 3 -5 13"/><path d="M0 -8 q4 3 5 13"/></g>')
# Hilltown Sta to Moletown Sta walking path with km posts
WALK=[(456,578),(380,566),(300,610),(240,690),(200,790),(170,900),(130,975),(94,1012),(80,1046)]
a(f'<polyline points="{" ".join(f"{x},{y}" for x,y in WALK)}" fill="none" stroke="#f6f1e1" stroke-width="6" stroke-linejoin="round" opacity="0.8"/>')
a(f'<polyline points="{" ".join(f"{x},{y}" for x,y in WALK)}" fill="none" stroke="#2f7d3a" stroke-width="3" stroke-dasharray="3 8" stroke-linecap="round" stroke-linejoin="round"/>')
_acc=0; _next=115; _km=1
for (x1,y1),(x2,y2) in zip(WALK[:-1],WALK[1:]):
    L=math.hypot(x2-x1,y2-y1)
    while _acc+L>=_next:
        t=(_next-_acc)/L; px,py=x1+(x2-x1)*t,y1+(y2-y1)*t
        a(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7" fill="#fff" stroke="#2f7d3a" stroke-width="1.6"/><text x="{px:.1f}" y="{py+3.5:.1f}" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#2f7d3a" font-family="Arial">{_km}</text>')
        _km+=1; _next+=115
    _acc+=L
WALK_KM=_acc/115
a(f'<text x="250" y="652" font-size="12" font-style="italic" fill="#2f7d3a" text-anchor="middle" stroke="#f6f1e1" stroke-width="3" paint-order="stroke" transform="rotate(-53 250 652)">Station Walk, {WALK_KM:.1f} km</text>')
# stations (drawn above roads and labels)
station(462,226,90); station(468,584,90); station(74,1058,90)
lab(476,230,"Airport Sta",11,"#111",True)
lab(468,566,"Hilltown Sta",11,"#111",True,0,"middle")
lab(62,1110,"Moletown Sta",11,"#111",True,-90)
lab(474,452,"LC",9,"#111",False)
# road arrow
a('<polygon points="30,1010 60,996 60,1024" fill="#222"/>')
# frame
a('<rect x="40" y="40" width="920" height="1320" fill="none" stroke="#222" stroke-width="3"/>')
a('<rect x="30" y="30" width="940" height="1340" fill="none" stroke="#222" stroke-width="1"/>')
for k in range(9):
    x=40+115*k
    a(f'<text x="{x}" y="27" font-size="11" text-anchor="middle" fill="#2a5f8a" font-weight="bold">{20+k}</text>')
for j in range(12):
    y=40+115*j
    a(f'<text x="22" y="{y+4}" font-size="11" text-anchor="middle" fill="#2a5f8a" font-weight="bold">{52-j}</text>')
# north diagram: true north up; magnetic north 0.3 deg E (too small to draw apart)
nx,ny=925,118
a(f'<rect x="{nx-42}" y="{ny-66}" width="64" height="74" fill="#fbf7ea" stroke="#222" stroke-width="1"/>')
a(f'<line x1="{nx-10}" y1="{ny-4}" x2="{nx-10}" y2="{ny-46}" stroke="#222" stroke-width="2"/>')
a(f'<polygon points="{nx-10},{ny-54} {nx-13},{ny-45} {nx-7},{ny-45}" fill="#222"/>')
a(f'<text x="{nx-10}" y="{ny-57}" font-size="11" text-anchor="middle" font-weight="bold">N</text>')
a(f'<text x="{nx+2}" y="{ny-26}" font-size="9" font-weight="bold">TN</text><text x="{nx+2}" y="{ny-14}" font-size="9">MN</text><text x="{nx+2}" y="{ny-3}" font-size="9">0.3°E</text>')
# ---- right column: title block
RX=1000
a(f'<rect x="{RX+40}" y="40" width="920" height="290" fill="#fbf7ea" stroke="#222" stroke-width="3"/>')
a(f'<rect x="{RX+30}" y="30" width="940" height="310" fill="none" stroke="#222" stroke-width="1"/>')
lab(RX+500,108,"ORDNANCE MAP",54,"#222",False,0,"middle","bold")
lab(RX+500,156,"HILLTOWN",38,"#222",False,0,"middle")
lab(RX+500,186,"Shropshire, England · with Moletown, Hill Town International Airport and the Turbine Fields",15,"#444",True,0,"middle")
a(f'<line x1="{RX+90}" y1="204" x2="{RX+910}" y2="204" stroke="#222"/>')
lab(RX+90,232,"Sheet 1 \u00b7 First Edition \u00b7 Surveyed 2026",15,"#222",True)
sy=250
for k in range(8):
    a(f'<rect x="{RX+90+k*28.75:.2f}" y="{sy}" width="28.75" height="9" fill="{"#222" if k%2==0 else "#fff"}" stroke="#222" stroke-width="0.8"/>')
for k,t in [(0,"0"),(4,"1"),(8,"2 km")]:
    lab(RX+90+k*28.75,sy+26,t,12,"#222",False,0,"middle")
lab(RX+90,306,"Scale about 1:30 000 on A2",13,"#222",False)
lab(RX+90,324,"The scale bar is exact at any size",11,"#555",True)
for i_,t in enumerate(["Grid lines at 1 km intervals","Contours at 50 m intervals","Heights in metres above sea level","True north is straight up"]):
    lab(RX+490,236+i_*24,t,13,"#222",False)
lab(RX+800,236,"Adjoining sheets",12,"#222",True,0,"middle")
nums=[[4,5,6],[2,1,3],[7,8,9]]
for r_ in range(3):
    for c_ in range(3):
        x=RX+764+c_*24; y=246+r_*24; n=nums[r_][c_]
        a(f'<rect x="{x}" y="{y}" width="24" height="24" fill="{"#e2675a" if n==1 else "#fff"}" stroke="#222" stroke-width="0.8"/>')
        a(f'<text x="{x+12}" y="{y+16}" font-size="11" text-anchor="middle" fill="#222">{n}</text>')
a('<g transform="translate(1000,-1050)">')
# ---- cross-section
Y0=1420
a(f'<rect x="40" y="{Y0}" width="920" height="370" fill="#f6f1e1" stroke="#222" stroke-width="3"/>')
a(f'<rect x="30" y="{Y0-10}" width="940" height="390" fill="none" stroke="#222" stroke-width="1"/>')
lab(940,Y0+32,"SECTION A–B: HILLTOWN TO MOLETOWN",18,"#222",False,0,"end","bold")
lab(940,Y0+52,"Not to scale",12,"#555",True,0,"end")
def steps(x0,y0,x1,y1,n):
    p=[]; dx=(x1-x0)/n; dy=(y1-y0)/n
    x,y=x0,y0
    for i in range(n):
        if dy<0: y+=dy; p.append((x,y)); x+=dx; p.append((x,y))
        else: x+=dx; p.append((x,y)); y+=dy; p.append((x,y))
    return p
B=Y0
prof=[(40,B+290),(90,B+290)]
prof+=steps(90,B+290,290,B+80,7)
prof+=[(300,B+60),(310,B+80)]
prof+=steps(310,B+80,430,B+200,6)
prof+=[(690,B+200)]
prof+=steps(690,B+200,790,B+300,5)
prof+=[(840,B+300)]
prof+=steps(840,B+300,960,B+180,5)
pts=" ".join(f"{x:.0f},{y:.0f}" for x,y in prof)
a(f'<polygon points="{pts} 960,{B+370} 40,{B+370}" fill="#d9c09a"/>')
for yy in range(B+240,B+370,18):
    a(f'<line x1="40" y1="{yy}" x2="960" y2="{yy}" stroke="#c4a679" stroke-width="1" stroke-dasharray="2 6"/>')
# 100-year flood in the Moletown pit
FY=B+246
pit=[(x,y) for x,y in prof if 680<=x<=900]
poly=[]
for (x1,y1),(x2,y2) in zip(pit[:-1],pit[1:]):
    if y1>=FY: poly.append((x1,y1))
    if (y1-FY)*(y2-FY)<0 or (y1==FY)!=(y2==FY):
        t=(FY-y1)/(y2-y1) if y2!=y1 else 0; poly.append((x1+(x2-x1)*t,FY))
if pit[-1][1]>=FY: poly.append(pit[-1])
a(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in poly)}" fill="#bfe0f5" opacity="0.85"/>')
a(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in poly)}" fill="url(#floodhatch)"/>')
xs_=[x for x,y in poly if abs(y-FY)<0.5]
a(f'<line x1="{min(xs_)-30:.1f}" y1="{FY}" x2="{max(xs_)+30:.1f}" y2="{FY}" stroke="#1d5f9c" stroke-width="2" stroke-dasharray="9 3 2 3"/>')
lab(min(xs_)-34,FY+5,"100-year flood level",12,"#1d5f9c",True,0,"end")
# Moletown chamber
a(f'<rect x="770" y="{B+300}" width="90" height="42" rx="14" fill="#efe6d4" stroke="#7a4a1e" stroke-width="3" stroke-dasharray="9 5"/>')
# aquifer return
aq=f"M815 {B+342} L815 {B+356} L215 {B+356} Q195 {B+356} 195 {B+336} L230 {B+200} L292 {B+85}"
a(f'<path d="{aq}" fill="none" stroke="#3d86c6" stroke-width="10" opacity="0.35" stroke-linejoin="round"/>')
a(f'<path d="{aq}" fill="none" stroke="#2a6aa8" stroke-width="2.5" stroke-dasharray="10 6" stroke-linejoin="round"/>')
for x in (650,450):
    a(f'<polygon points="{x},{B+356} {x+14},{B+349} {x+14},{B+363}" fill="#2a6aa8"/>')
a(f'<polygon points="214,{B+268} 207,{B+284} 221,{B+286}" fill="#2a6aa8"/>')
# profile line
a(f'<polyline points="{pts}" fill="none" stroke="#222" stroke-width="6" stroke-linejoin="miter"/>')
# surface water H2O
sw=[(x+6,y-8) for x,y in prof if 300<=x<=800]
a(f'<polyline points="{" ".join(f"{x:.0f},{y:.0f}" for x,y in sw)}" fill="none" stroke="#3d86c6" stroke-width="3"/>')
for x,y in [(560,B+192),(380,B+124)]:
    a(f'<polygon points="{x+12},{y} {x-2},{y-7} {x-2},{y+7}" fill="#3d86c6"/>')
# peak marker
a(f'<polyline points="288,{B+40} 300,{B+60} 312,{B+40}" fill="none" stroke="#222" stroke-width="4"/><line x1="300" y1="{B+60}" x2="300" y2="{B+30}" stroke="#222" stroke-width="4"/>')
lab(335,B+50,"HILLTOWN",20,"#222",False,0,"start","bold")
lab(258,B+42,"612 m",13,"#222",True,0,"end")
lab(815,B+322,"38 m",12,"#5a3a1a",True,0,"middle")
lab(470,B+120,"Falls",16,"#1d5f9c",True)
lab(560,B+180,"H₂O",20,"#2a6aa8",True,0,"middle")
lab(500,B+340,"Underground water",15,"#2a6aa8",True,0,"middle")
lab(110,B+330,"Aquifer",17,"#2a6aa8",True)
lab(815,B+390-20,"",12)
lab(850,B+140,"MOLETOWN",18,"#5a3a1a",False,0,"middle","bold")
lab(850,B+158,"(quarry, town below)",12,"#5a3a1a",True,0,"middle")
a(f'<line x1="840" y1="{B+165}" x2="830" y2="{B+300}" stroke="#5a3a1a" stroke-width="1"/>')
for x,t in [(60,"A"),(940,"B")]:
    a(f'<circle cx="{x}" cy="{B+150}" r="12" fill="#fbf7ea" stroke="#b02a2a" stroke-width="1.6"/><text x="{x}" y="{B+155}" font-size="15" font-weight="bold" text-anchor="middle" fill="#b02a2a">{t}</text>')
a('</g>')
a('<g transform="translate(1000,-1020)">')
# ---- full legend panel
LY=1820
a(f'<rect x="40" y="{LY}" width="920" height="320" fill="#fbf7ea" stroke="#222" stroke-width="3"/>')
a(f'<rect x="30" y="{LY-10}" width="940" height="340" fill="none" stroke="#222" stroke-width="1"/>')
lab(500,LY+32,"KEY",20,"#222",False,0,"middle","bold")
def sym(kind,x,y):
    if kind=="aroad": a(f'<rect x="{x}" y="{y-5}" width="40" height="10" fill="{AROAD}" stroke="#333" stroke-width="2"/>')
    elif kind=="broad": a(f'<rect x="{x}" y="{y-5}" width="40" height="10" fill="#f2b544" stroke="#333" stroke-width="2"/>')
    elif kind=="track": a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#222" stroke-width="5"/><line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#fbf7ea" stroke-width="2.5"/>')
    elif kind=="rail":
        a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#111" stroke-width="3"/>')
        for t in poly_ticks([(x,y),(x+40,y)],12,5): a(t)
        station(x+20,y)
    elif kind=="foot":
        a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#2f7d3a" stroke-width="3" stroke-dasharray="3 8" stroke-linecap="round"/>')
        a(f'<circle cx="{x+33}" cy="{y}" r="7" fill="#fff" stroke="#2f7d3a" stroke-width="1.6"/><text x="{x+33}" y="{y+3.5}" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#2f7d3a" font-family="Arial">1</text>')
    elif kind=="pilgrim": a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#8a3b2a" stroke-width="2.2" stroke-dasharray="8 4 2 4"/>')
    elif kind=="power":
        a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#333" stroke-width="1.1"/>')
        for px in (x,x+20,x+40): a(f'<rect x="{px-2.5}" y="{y-2.5}" width="5" height="5" fill="#333"/>')
    elif kind=="section": a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#b02a2a" stroke-width="1.6" stroke-dasharray="14 4 3 4"/>')
    elif kind=="river":
        a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#3d86c6" stroke-width="5"/>')
        a(f'<path d="M-6 -5 L4 0 L-6 5" transform="translate({x+20},{y-8})" fill="none" stroke="#1d5f9c" stroke-width="2"/>')
    elif kind=="falls":
        a(f'<line x1="{x+20}" y1="{y-9}" x2="{x+20}" y2="{y+9}" stroke="#3d86c6" stroke-width="4"/>')
        for k in (-1,1): a(f'<path d="M{x+20+k*7-3} {y-6} l3 5 l3 -5" fill="none" stroke="#1d5f9c" stroke-width="1.5"/>')
    elif kind=="res": a(f'<rect x="{x}" y="{y-8}" width="40" height="16" rx="7" fill="#bfe0f5" stroke="#3d86c6" stroke-width="2"/>')
    elif kind=="dam": a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#333" stroke-width="5"/>')
    elif kind=="bridge":
        a(f'<rect x="{x}" y="{y-5}" width="40" height="10" fill="#f2b544" stroke="#333" stroke-width="1"/><line x1="{x+20}" y1="{y-12}" x2="{x+20}" y2="{y+12}" stroke="#3d86c6" stroke-width="3"/>')
        a(f'<path d="M{x+12} {y-12} L{x+15} {y-7} L{x+15} {y+7} L{x+12} {y+12} M{x+28} {y-12} L{x+25} {y-7} L{x+25} {y+7} L{x+28} {y+12}" fill="none" stroke="#222" stroke-width="2"/>')
    elif kind=="flood":
        a(f'<rect x="{x}" y="{y-8}" width="40" height="16" fill="#d6e9f8"/><rect x="{x}" y="{y-8}" width="40" height="16" fill="url(#floodhatch)" stroke="#1d5f9c" stroke-width="1.6" stroke-dasharray="9 3 2 3"/>')
    elif kind=="aquifer": a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#3d86c6" stroke-width="3" stroke-dasharray="10 7"/>')
    elif kind=="under": a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#7a4a1e" stroke-width="3" stroke-dasharray="10 6"/>')
    elif kind=="shaft":
        a(f'<circle cx="{x+10}" cy="{y}" r="5" fill="#fff" stroke="#222" stroke-width="1.5"/><circle cx="{x+10}" cy="{y}" r="1.6" fill="#222"/>')
        a(f'<path d="M{x+26} {y} l10 -4 l0 8 z" fill="#222"/>')
    elif kind=="contour": a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#c0773a" stroke-width="0.9"/>')
    elif kind=="index": a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#c0773a" stroke-width="1.8"/><text x="{x+20}" y="{y-3}" font-size="9" text-anchor="middle" fill="#a85a26" stroke="#fbf7ea" stroke-width="3" paint-order="stroke">200</text>')
    elif kind=="spot": a(f'<circle cx="{x+8}" cy="{y}" r="1.8" fill="#222"/><text x="{x+12}" y="{y+4}" font-size="10">143</text>')
    elif kind=="quarry":
        a(f'<line x1="{x}" y1="{y-6}" x2="{x+40}" y2="{y-6}" stroke="#4a3a2a" stroke-width="1.5"/>')
        for px in range(x+3,x+40,8): a(f'<polygon points="{px},{y-6} {px+6},{y-6} {px+3},{y+7}" fill="#4a3a2a"/>')
    elif kind=="wood":
        a(f'<rect x="{x}" y="{y-9}" width="40" height="18" fill="#cfe3b4" stroke="#5f8a45" stroke-dasharray="2 3"/>'); drawtrees([(x+12,y+3,True),(x+28,y+3,False)])
    elif kind=="hedge":
        a(f'<rect x="{x}" y="{y-8}" width="18" height="16" fill="url(#hedge)"/><line x1="{x+22}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#7f9f5f" stroke-width="1.4" stroke-dasharray="5 3"/>')
    elif kind=="meadow":
        for k,(dx,dy,c) in enumerate([(4,-4,"#d9483b"),(14,3,"#9b6bc4"),(24,-3,"#e6c84a"),(34,4,"#d9483b"),(9,6,"#e0703a"),(30,-6,"#d9483b")]):
            a(f'<circle cx="{x+dx}" cy="{y+dy}" r="2.6" fill="{c}"/>')
    elif kind=="ducks":
        a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#2f6b5a" stroke-width="1.6" stroke-dasharray="1 7" stroke-linecap="round"/>')
        a(f'<g transform="translate({x+20},{y}) rotate(180)"><path d="M-8 -5 Q0 0 -8 5 M0 0 L8 0" fill="none" stroke="#2f6b5a" stroke-width="2"/><circle cx="8" cy="0" r="2.4" fill="#2e7d4f"/></g>')
    elif kind=="bldg":
        a(f'<g transform="translate({x+12},{y})"><rect x="-4.5" y="-3.5" width="9" height="7" fill="#e9e1d0" stroke="#3a2a1a" stroke-width="1"/><rect x="-4.5" y="-3.5" width="9" height="3" fill="#c0503a"/></g>')
        a(f'<rect x="{x+22}" y="{y-6}" width="16" height="12" fill="#4a4a4a"/>')
    elif kind=="castle":
        a(f'<g transform="translate({x+20},{y+5}) scale(0.7)" fill="#8a7a66" stroke="#222" stroke-width="1.5"><rect x="-14" y="-10" width="28" height="14"/><rect x="-17" y="-18" width="8" height="22"/><rect x="9" y="-18" width="8" height="22"/></g>')
    elif kind=="cath":
        a(f'<g transform="translate({x+18},{y})"><rect x="-16" y="-4" width="34" height="8" fill="#2e2e2e"/><rect x="5" y="-10" width="7" height="20" fill="#2e2e2e"/><rect x="-18" y="-6" width="7" height="12" fill="#2e2e2e"/></g>')
    elif kind=="wall":
        a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#5e4b36" stroke-width="7"/><line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#cdb48f" stroke-width="3" stroke-dasharray="7 3"/>')
        a(f'<rect x="{x+15}" y="{y-6}" width="10" height="12" fill="#5e4b36" stroke="#222"/>')
    elif kind=="turbine": turb(x+20,y-4,0.7)
    elif kind=="sub": a(f'<rect x="{x+8}" y="{y-8}" width="24" height="16" fill="#5c5c5c" stroke="#222" stroke-width="1.5"/><path d="M{x+11} {y-5} l18 10 M{x+29} {y-5} l-18 10" stroke="#ddd" stroke-width="1"/>')
    elif kind=="runway":
        a(f'<rect x="{x}" y="{y-7}" width="40" height="14" fill="#6b6b6b" stroke="#222" stroke-width="1"/>')
        for px in (x+6,x+22): a(f'<rect x="{px}" y="{y-1}" width="10" height="2.5" fill="#fff"/>')
    elif kind=="park":
        a(f'<rect x="{x+14}" y="{y-7}" width="14" height="14" fill="#1d5f9c"/><text x="{x+21}" y="{y+4}" font-size="11" font-weight="bold" fill="#fff" text-anchor="middle" font-family="Arial">P</text>')
    elif kind=="view": viewpoint(x+20,y+4)
    elif kind=="fence":
        a(f'<line x1="{x}" y1="{y}" x2="{x+40}" y2="{y}" stroke="#3a3a3a" stroke-width="1.2"/>')
        for px in range(x+6,x+40,10): a(f'<circle cx="{px}" cy="{y}" r="1.4" fill="#3a3a3a"/>')
    elif kind=="crash":
        a(f'<ellipse cx="{x+20}" cy="{y}" rx="20" ry="7" fill="none" stroke="#b02a2a" stroke-width="1.6" stroke-dasharray="2 4" stroke-linecap="round"/>')
    elif kind=="clock": a(f'<text x="{x+20}" y="{y+8}" font-size="22" font-weight="bold" text-anchor="middle">12</text>')
COLS=[[("aroad","A road (number in box)"),("broad","B road"),("track","Track"),("rail","Railway and station"),("foot","Footpath, km post"),("pilgrim","Pilgrims’ Way"),("power","Power line with pylons"),("section","Line of section A–B"),("fence","Airport perimeter fence")],
      [("river","River, stream, flow"),("falls","Waterfall"),("res","Reservoir"),("dam","Dam"),("bridge","Bridge"),("flood","100-year flood plain"),("aquifer","Aquifer (underground)"),("under","Underground town"),("shaft","Shaft, adit"),("crash","Crash probability per year")],
      [("contour","Contour, 50 m"),("index","Index contour, 100 m"),("spot","Spot height (m)"),("quarry","Quarry face"),("wood","Woodland"),("hedge","Hedgerow, field boundary"),("meadow","Flower meadow"),("ducks","Flight of ducks"),("park","Car park")],
      [("bldg","Houses, other buildings"),("castle","Castle"),("cath","Cathedral"),("wall","Town wall and gate"),("turbine","Wind turbine"),("sub","Electricity substation"),("runway","Runway"),("clock","Clock hour marks"),("view","Viewpoint")]]
for ci,col in enumerate(COLS):
    x0=60+ci*228
    for ri,(k,t) in enumerate(col):
        y=LY+60+ri*25.6
        sym(k,x0,y)
        lab(x0+50,y+5,t,12.5,"#222",False)
a('</g>')
# notes panel
NY=1160
a(f'<rect x="{RX+40}" y="{NY}" width="920" height="200" fill="#fbf7ea" stroke="#222" stroke-width="3"/>')
a(f'<rect x="{RX+30}" y="{NY-10}" width="940" height="220" fill="none" stroke="#222" stroke-width="1"/>')
lab(RX+70,NY+36,"NOTES",16,"#222",False,0,"start","bold")
notes=["Magnetic north is 0.3\u00b0 east of true north (November 2026, World Magnetic Model 2025, at Hilltown).",
       "It moves about 0.2\u00b0 west each year, so the two will line up around 2028.",
       "Runway 08/26 is numbered by magnetic heading. Crash probability contours show the chance per year.",
       "Abbreviations: PO post office, Sch school, PH public house, Mkt market, LC level crossing, Twr tower.",
       "Water falls from the castle down the terraces of Hilltown, collects in the reservoirs,",
       "and returns underground from the Moletown quarry to Hilltown through the aquifer.",
       "Flood plain: 1% chance of flooding in any year. Moletown quarry fills in such a flood.",
       "Drawn from ink sketches and the painting of Hilltown by Jono, 2026."]
for i_,t in enumerate(notes):
    lab(RX+70,NY+60+i_*18.5,t,12.5,"#333",i_==len(notes)-1)
a('</g>')
a('</svg>')
open('hilltown_map.svg','w').write("\n".join(o))
