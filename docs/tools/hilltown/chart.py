import runpy, math
ns = runpy.run_path('gen.py')          # shared geometry and terrain model
elev = ns['elev']

def rot(x, y, ang=-5, ox=320, oy=140):
    t = math.radians(ang); dx, dy = x-ox, y-oy
    return (ox+dx*math.cos(t)-dy*math.sin(t), oy+dx*math.sin(t)+dy*math.cos(t))

NM = 1.852*115                      # map units per nautical mile
FT = 3.28084
VAR = -0.3                          # magnetic variation, degrees west (negative = east)
T11 = rot(70, 107); T29 = rot(570, 107); ARP = rot(320, 107)
U = (math.sin(math.radians(85)), -math.cos(math.radians(85)))   # unit vector along 085 T (map coords, y down)
def along(p, d): return (p[0]+U[0]*d*NM, p[1]+U[1]*d*NM)
def brg(p, b, d): t = math.radians(b); return (p[0]+math.sin(t)*d*NM, p[1]-math.cos(t)*d*NM)

E11 = round(elev(*T11)*FT); E29 = round(elev(*T29)*FT); ELEV = max(E11, E29)
CHOCO = along(T29, 5); NESTS = along(T29, 9); DUCKS = brg(NESTS, 30, 5)
CLOCK = along(T11, -5); SPIRE = along(T11, -9); FALLS = brg(SPIRE, 330, 5)
WINDY = (ARP[0], ARP[1]-6*NM)
CASTLE = (520, 774)
GS = 318.4                           # ft per NM on a 3 degree path
LAT0, LON0 = 52.47, -2.66            # ARP, Shropshire plain, England (fictional aerodrome)
def latlon(p):
    lat = LAT0-(p[1]-ARP[1])/115/111.32; lon = LON0+(p[0]-ARP[0])/115/(111.32*math.cos(math.radians(LAT0)))
    return lat, lon
def fmt(p):
    lat, lon = latlon(p)
    return f"{'N' if lat>=0 else 'S'}{int(abs(lat)):02d} {abs(lat)%1*60:04.1f} {'E' if lon>=0 else 'W'}{int(abs(lon)):03d} {abs(lon)%1*60:04.1f}"


# ---------- page and plan-view transforms ----------
W, H = 1000, 1414
S = 32                               # px per NM in plan view
PX0, PY0 = 476, 316+9.6*S         # ARP position on page
f = S/NM
def P(p): return (PX0+(p[0]-ARP[0])*f, PY0+(p[1]-ARP[1])*f)

o = []; a = o.append
def text(x, y, t, s=12, w="normal", anchor="start", col="#111", it=False, rotate=0, fam="Arial, Helvetica, sans-serif", halo=False):
    h = ' stroke="#fff" stroke-width="3" paint-order="stroke"' if halo else ''
    a(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{s}" font-weight="{w}" text-anchor="{anchor}" fill="{col}" font-family="{fam}"'
      f'{" font-style=\"italic\"" if it else ""}{h} transform="rotate({rotate} {x:.1f} {y:.1f})">{t}</text>')
def line(p, q, col="#111", w=1.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w}"{d}/>')
def arrowhead(p, q, col="#111", s=9):
    ang = math.atan2(q[1]-p[1], q[0]-p[0])
    pts = [q, (q[0]-s*math.cos(ang-0.4), q[1]-s*math.sin(ang-0.4)), (q[0]-s*math.cos(ang+0.4), q[1]-s*math.sin(ang+0.4))]
    a(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="{col}"/>')
def box(x, y, w, h, fill="none", sw=1.2):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#111" stroke-width="{sw}"/>')

MAG = "#a3197a"   # magenta for restricted areas and RNAV fixes, as on real charts
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="210mm" height="297mm" font-family="Arial, Helvetica, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a('<defs><clipPath id="plan"><rect x="40" y="316" width="920" height="560"/></clipPath>'
  '<clipPath id="ad"><rect x="41" y="1191" width="458" height="198"/></clipPath>'
  f'<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="8" stroke="{MAG}" stroke-width="1.2"/></pattern></defs>')

# ---------- header ----------
box(40, 30, 920, 278, sw=2)
text(52, 62, "HILL TOWN INTL (HTIA)", 26, "bold")
text(52, 84, "HILLTOWN", 14, "bold", col="#444")
text(948, 58, "ILS or LOC RWY 26", 20, "bold", "end")
text(948, 80, "RNAV (GNSS) RWY 08 · DEPARTURES · GO-AROUND", 12.5, "bold", "end")
text(948, 98, "AIRAC 2613 · eff 24 DEC 2026 · Amdt 2 · Chart 10-1", 11, anchor="end", col="#444")
text(948, 115, f"ARP {fmt(ARP)} · Shropshire, England", 10.5, anchor="end", col="#444")
text(360, 108.5, "Page 1 of 2", 10, col="#444")
a(f'<rect x="52" y="94" width="300" height="20" fill="#111"/>')
text(202, 108.5, "FICTIONAL CHART · NOT FOR NAVIGATION", 11.5, "bold", "middle", "#fff")
line((40, 122), (960, 122), w=1.2)
# comms row
cols = [("ATIS", "127.250"), ("APPROACH", "124.500"), ("TOWER", "118.300"), ("GROUND", "121.900")]
for i, (n, fq) in enumerate(cols):
    x = 40+i*155
    if i: line((x, 122), (x, 160), w=1)
    text(x+10, 138, n, 10, col="#444"); text(x+10, 155, fq, 15, "bold")
line((660, 122), (660, 308), w=1.2)
text(670, 137, "ILS CAT I  IHTI  109.50", 12.5, "bold"); text(670, 152, "GP 332.6 · DME CH 32X · CRS 265°", 10.5)
line((40, 160), (660, 160), w=1)
# briefing strip
brief = [("Elev", f"{ELEV} ft"), ("TDZE 26", f"{E29} ft"), ("GS / TCH", "3.00° / 50 ft"), ("FAF CHOCO", "2200 ft"), ("DA (ILS)", f"{E29+200} ft"), ("Var", "0.3° E")]
for i, (n, v) in enumerate(brief):
    x = 40+i*103.3
    if i: line((x, 160), (x, 196), w=1)
    text(x+8, 175, n, 9.5, col="#444"); text(x+8, 191, v, 13, "bold")
line((40, 196), (660, 196), w=1)
text(50, 213, "MISSED APPROACH (go-around)", 10.5, "bold")
for i, t in enumerate(["RWY 26: climb on 265° to 1500 ft, then turn RIGHT direct WINDY,",
                       "climb to 3000 ft and hold. RWY 08: climb on 085° to 1500 ft, then turn",
                       "LEFT direct WINDY, climb to 3000 ft and hold. Never turn south below",
                       "3000 ft: Hilltown 2106 ft and prohibited area P1 lie 3.3 NM south."]):
    text(50, 230+i*15.5, t, 11.5)
line((40, 292), (660, 292), w=1)
text(50, 304, "Hold WINDY 180° inbound, right, 1 min, 230 kt · TA 3000 · TL by ATC · CTR class D SFC–3500 · QNH hPa", 10.2, col="#333")
# MSA inset
mx, my, mr = 810, 222, 62
text(670, 176, "MSA 25 NM HTI", 11, "bold")
a(f'<circle cx="{mx}" cy="{my}" r="{mr}" fill="none" stroke="#111" stroke-width="1.4"/>')
for b in (90, 270):                       # sector boundaries are magnetic
    t = math.radians(b-VAR)
    line((mx, my), (mx+mr*math.sin(t), my-mr*math.cos(t)), w=1.2)
text(mx-6, my-22, "2100", 15, "bold", "middle"); text(mx+6, my+34, "3200", 15, "bold", "middle")
text(mx+mr+4, my-mr*0.35, "090°", 9.5); text(mx-mr-4, my+mr*0.45, "270°", 9.5, anchor="end")
a(f'<text x="{mx}" y="{my+4}" font-size="9" text-anchor="middle">HTI</text>')

# ---------- plan view ----------
box(40, 316, 920, 560, sw=2)
a('<g clip-path="url(#plan)">')
# map sheet footprint, terrain and towns (from the Hilltown sheet)
a(f'<g transform="translate({PX0:.2f} {PY0:.2f}) scale({f:.5f}) translate({-ARP[0]:.2f} {-ARP[1]:.2f})">')
a('<rect x="40" y="40" width="920" height="1320" fill="#f6f1e6" stroke="#9c8466" stroke-width="5" stroke-dasharray="25 15"/>')
for lv, seg in ns['CONTOURS']:
    if lv % 100: continue
    a(f'<polyline points="{" ".join(f"{x:.0f},{y:.0f}" for x,y in seg[::3])}" fill="none" stroke="#c9a77c" stroke-width="5"/>')
a('<path d="M560 1012 C540 1050,470 1060,440 1100 S400 1180,410 1240 S390 1320,395 1365" fill="none" stroke="#5aa0d8" stroke-width="12"/>')
a('<path d="M395 1110 Q400 1100 425 1102 Q462 1108 466 1140 Q468 1172 450 1190 L398 1190 Q380 1160 395 1110 Z" fill="#9fcdf5"/>')
a('<ellipse cx="340" cy="1102" rx="42" ry="17" fill="#9fcdf5" transform="rotate(-25 335 1102)"/>')
for d in ["M590 40 L590 330 Q590 400 560 430 L540 600", "M40 1010 L960 1010", "M40 430 L960 430", "M110 430 Q85 520 110 620 L110 1010 L120 1110"]:
    a(f'<path d="{d}" fill="none" stroke="#b0a89a" stroke-width="10"/>')
for pts in (ns['RAIL'], ns['PRAIL']):
    a(f'<polyline points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="none" stroke="#555" stroke-width="8"/>')
a('<circle cx="520" cy="780" r="175" fill="#f3d65b" stroke="#a88a12" stroke-width="8"/>')
a('<circle cx="170" cy="1190" r="125" fill="#f3d65b" stroke="#a88a12" stroke-width="8"/>')
a('<rect x="70" y="290" width="198" height="126" fill="#bbb"/>')
a('<g transform="rotate(-5 320 140)"><rect x="70" y="85" width="500" height="44" fill="#111"/></g>')
a('</g>')
text(P((40, 1360))[0]+4, P((40, 1360))[1]-5, "HILLTOWN SHEET 1 (survey limit)", 9, col="#7a6448", it=True)
# grid of lat-long style ticks: range rings from HTI
for r in (5, 10):
    a(f'<circle cx="{PX0}" cy="{PY0}" r="{r*S}" fill="none" stroke="#999" stroke-width="0.8" stroke-dasharray="3 5"/>')
    text(PX0+r*S*0.71+3, PY0-r*S*0.71-3, f"D{r}", 9, col="#777")
# prohibited area P1 around Hilltown
cpx, cpy = P(CASTLE)
a(f'<circle cx="{cpx:.1f}" cy="{cpy:.1f}" r="{S:.1f}" fill="url(#hatch)" opacity="0.35"/>')
a(f'<circle cx="{cpx:.1f}" cy="{cpy:.1f}" r="{S:.1f}" fill="none" stroke="{MAG}" stroke-width="2"/>')
text(cpx+S+6, cpy+4, "P1 HILLTOWN", 10.5, "bold", col=MAG, halo=True)
text(cpx+S+6, cpy+17, "SFC – 4000 FT", 9.5, col=MAG, halo=True)
# go-around areas: shaded wedge beyond each departure end
for end, sgn, lab in ((T11, -1, "GO-AROUND AREA RWY 26"), (T29, 1, "GO-AROUND AREA RWY 08")):
    p0 = P(end); nx, ny = -U[1], U[0]
    w0, w1, L = 0.25, 1.1, 2.6
    q = [(end[0]+sgn*U[0]*0+nx*w0*NM, end[1]+ny*w0*NM), (end[0]-nx*w0*NM, end[1]-ny*w0*NM),
         (end[0]+sgn*U[0]*L*NM-nx*w1*NM, end[1]+sgn*U[1]*L*NM-ny*w1*NM), (end[0]+sgn*U[0]*L*NM+nx*w1*NM, end[1]+sgn*U[1]*L*NM+ny*w1*NM)]
    a(f'<polygon points="{" ".join(f"{P(p)[0]:.1f},{P(p)[1]:.1f}" for p in q)}" fill="#2f7d3a" opacity="0.12" stroke="#2f7d3a" stroke-width="1" stroke-dasharray="4 3"/>')
    c = P(along(end, sgn*2.2))
    text(c[0], c[1]-w1*S-6, lab, 8.5, "bold", "middle", "#2f7d3a", halo=True)
# extended centreline and ILS feather (approach from the east)
line(P(along(T11, -10.5)), P(along(T29, 11.5)), "#666", 0.8, "6 4")
fe = [P(along(T29, 2)), P(along(T29, 10))]
nx, ny = -U[1], U[0]
feather = [P(T29), (P(along(T29, 10))[0]+nx*0.6*S, P(along(T29, 10))[1]+ny*0.6*S), P(along(T29, 10)), (P(along(T29, 10))[0]-nx*0.6*S, P(along(T29, 10))[1]-ny*0.6*S)]
a(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in feather)}" fill="#111" opacity="0.08" stroke="#111" stroke-width="1"/>')
# approach tracks
def track(p, q, label=None, col="#111", w=2.2, dash=None, off=-10):
    A, B = P(p), P(q); line(A, B, col, w, dash); arrowhead(A, ((A[0]+B[0])/2, (A[1]+B[1])/2), col)
    if label:
        mid = ((A[0]+B[0])/2, (A[1]+B[1])/2); ang = math.degrees(math.atan2(B[1]-A[1], B[0]-A[0]))
        if ang > 90: ang -= 180
        if ang < -90: ang += 180
        text(mid[0], mid[1]+off, label, 10.5, "bold", "middle", col, rotate=ang, halo=True)
track(DUCKS, NESTS, "210° · 4500", MAG)
track(NESTS, CHOCO, "265° · 3500", "#111")
track(CHOCO, T29, None, "#111", 2.6)
track(FALLS, SPIRE, "150° · 4500", MAG)
track(SPIRE, CLOCK, "085° · 3500", MAG)
track(CLOCK, T11, None, MAG, 2.6)
# missed approaches (dashed): turn north towards WINDY
def missed(end, sgn, side):
    p1 = along(end, sgn*1.6); c = along(end, sgn*3.4)
    A, B, C = P(end), P(p1), P(WINDY); K = P(c)
    a(f'<path d="M{A[0]:.1f} {A[1]:.1f} L{B[0]:.1f} {B[1]:.1f} Q{K[0]:.1f} {K[1]-S*2.5:.1f} {C[0]:.1f} {C[1]:.1f}" fill="none" stroke="#111" stroke-width="1.8" stroke-dasharray="7 5"/>')
    arrowhead((C[0]+(K[0]-C[0])*0.15, C[1]+(K[1]-S*2.5-C[1])*0.15), C)
missed(T11, -1, "R"); missed(T29, 1, "L")
# hold at WINDY: inbound 207 M = 180 T, right turns, racetrack to the north-west
wx, wy = P(WINDY); L = 1.6*S; r = 0.55*S
a(f'<path d="M{wx:.1f} {wy-L:.1f} L{wx:.1f} {wy:.1f} A{r:.1f} {r:.1f} 0 0 1 {wx-2*r:.1f} {wy:.1f} L{wx-2*r:.1f} {wy-L:.1f} A{r:.1f} {r:.1f} 0 0 1 {wx:.1f} {wy-L:.1f}" fill="none" stroke="#111" stroke-width="2"/>')
arrowhead((wx, wy-L*0.6), (wx, wy-L*0.4))
text(wx+8, wy-L*0.5, "180°", 10.5, "bold", halo=True)
text(wx-2*r-6, wy-L*0.5, "360°", 10.5, "bold", "end", halo=True)
text(wx-r, wy-L-r-6, "MAX 230 KT · 3000", 9.5, "bold", "middle", halo=True)
# SIDs onward from WINDY
line(P(WINDY), P(brg(WINDY, 20, 3.4)), "#111", 1.2, "2 3")
text(*(lambda q:(q[0]+6,q[1]))(P(brg(WINDY, 20, 2.6))), "SIDs WINDY 1A / 1B: continue climb 4000", 9, "bold", halo=True)
# fixes
def fix(p, name, alt, kind="rnav", dx=8, dy=-8, anchor="start"):
    x, y = P(p)
    if kind == "faf":
        a(f'<path d="M{x-7} {y-7} L{x+7} {y+7} M{x+7} {y-7} L{x-7} {y+7}" stroke="#111" stroke-width="3"/><circle cx="{x}" cy="{y}" r="3.5" fill="#fff" stroke="#111" stroke-width="1.5"/>')
    else:
        a(f'<polygon points="{x},{y-8} {x+7},{y+5} {x-7},{y+5}" fill="#fff" stroke="{MAG}" stroke-width="2"/>')
    text(x+dx, y+dy, name, 12, "bold", anchor, halo=True)
    if alt: text(x+dx, y+dy+13, alt, 9.5, anchor=anchor, col="#333", halo=True)
fix(DUCKS, "DUCKS", "IAF · 4500", dx=10)
fix(NESTS, "NESTS", "IF · D10.1 HTI", dy=-14)
fix(CHOCO, "CHOCO", "FAF · 2200", "faf", dy=22, anchor="middle", dx=0)
fix(FALLS, "FALLS", "IAF · 4500", dx=10)
fix(SPIRE, "SPIRE", "IF", dy=22, dx=0, anchor="middle")
fix(CLOCK, "CLOCK", "FAF · 2200", dy=22, dx=0, anchor="middle")
fix(WINDY, "WINDY", "MAHF · 3000", dx=10, dy=18)
# VOR/DME at ARP
x, y = P(ARP)
a(f'<polygon points="{x-6},{y-10} {x+6},{y-10} {x+12},{y} {x+6},{y+10} {x-6},{y+10} {x-12},{y}" fill="none" stroke="#1d4f8a" stroke-width="1.8"/><circle cx="{x}" cy="{y}" r="2" fill="#1d4f8a"/>')
text(x-14, y-14, "HTI 113.10", 10, "bold", "end", col="#1d4f8a", halo=True)
# runway labels
text(*(P(T11)[0]-6, P(T11)[1]+16), "08", 11, "bold", "end", halo=True)
text(*(P(T29)[0]+6, P(T29)[1]-8), "26", 11, "bold", halo=True)
# obstacles (heights AMSL in feet)
def obst(p, h, lab=None, big=False):
    x, y = P(p); s = 7 if big else 5
    a(f'<path d="M{x-s} {y+s} L{x} {y-s*1.6} L{x+s} {y+s}" fill="none" stroke="#111" stroke-width="1.6"/><circle cx="{x}" cy="{y}" r="1.4" fill="#111"/>')
    text(x+s+2, y+3, f"{h}", 9.5, "bold", halo=True)
    if lab: text(x+s+2, y+14, lab, 8.5, col="#444", halo=True)
TB=ns['TURBINES']; tmax=max(round((elev(*t)+150)*FT) for t in TB)
hull=[(630,150),(925,150),(930,345),(630,360)]
a(f'<polygon points="{" ".join(f"{P(p)[0]:.1f},{P(p)[1]:.1f}" for p in hull)}" fill="none" stroke="#111" stroke-width="1.2" stroke-dasharray="3 2"/>')
for t in TB:
    x_,y_=P(t); a(f'<path d="M{x_} {y_-3} v6 M{x_-3} {y_+2} l3 -2 l3 2" stroke="#111" stroke-width="1"/>')
obst(CASTLE, round((612+30)*FT), "Castle", big=True)
obst((392, 812), round((elev(392, 812)+55)*FT))
obst((216, 395), round((elev(216, 395)+60)*FT), "Chys")
q_=P((930,345)); text(q_[0]+6, q_[1]+14, f"WIND FARM 8 × 150 m AGL · max {tmax}", 9, "bold", col="#333", halo=True)
# bird hazard along the duck flight line
bp = [(955, 610), (700, 560), (420, 560), (60, 545)]
a(f'<polyline points="{" ".join(f"{P(p)[0]:.1f},{P(p)[1]:.1f}" for p in bp)}" fill="none" stroke="#2f6b5a" stroke-width="1.6" stroke-dasharray="1 5" stroke-linecap="round"/>')
bx, by = P((990, 616))
a(f'<path d="M{bx-7} {by-12} q3.5 -4 7 0 q3.5 -4 7 0" fill="none" stroke="#2f6b5a" stroke-width="1.8"/>')
text(bx+12, by-4, "BIRDS: duck flight line", 9, "bold", col="#2f6b5a", halo=True)
# towns
text(*(lambda q: (q[0], q[1]-S*0.95))(P((520, 780))), "HILLTOWN", 10, "bold", "middle", halo=True)
text(*(lambda q: (q[0]+S*0.75, q[1]+4))(P((170, 1190))), "MOLETOWN (quarry)", 9.5, "bold", "start", halo=True)
a('</g>')
# north arrow, scale and variation
nxp, nyp = 925, 345
a(f'<path d="M{nxp} {nyp-14} l6 18 l-6 -5 l-6 5 z" fill="#111"/>'); text(nxp, nyp+18, "N", 10, "bold", "middle")
text(950, 866, "VAR 0.3°E", 10, "bold", "end")
for i in range(3):
    a(f'<rect x="{52+i*S}" y="858" width="{S}" height="6" fill="{"#111" if i%2==0 else "#fff"}" stroke="#111" stroke-width="0.8"/>')
text(52, 852, "0", 9); text(52+3*S, 852, "3 NM", 9, anchor="middle")
text(52+3*S+30, 864, "Plan view: tracks magnetic, north up (true). Obstacle heights in ft AMSL.", 9, col="#444")

# ---------- profile view ----------
Y0, Y1 = 886, 1086
box(40, Y0, 920, Y1-Y0, sw=2)
gx0 = 140; pxnm = 62; fty = (Y1-26-(Y0+24))/5000
def PP(d, ft): return (gx0+d*pxnm, Y1-26-ft*fty)
# ground
a(f'<rect x="41" y="{Y1-26-560*fty:.1f}" width="918" height="{560*fty+25:.1f}" fill="#efe6d4"/>')
line((41, Y1-26-E29*fty), (959, Y1-26-E29*fty), "#9c8466", 1.2)
text(46, Y1-8, f"TDZE {E29}", 9.5, "bold", col="#7a6448")
# runway
a(f'<rect x="{gx0-60}" y="{PP(0,E29)[1]-3:.1f}" width="60" height="5" fill="#111"/>')
text(gx0-30, PP(0, E29)[1]-8, "RWY 26", 9.5, "bold", "middle")
# glide path from NESTS
line(PP(9, 3500), PP(9.18, 3500), "#111", 2.2)
pts = [PP(10.9, 3500), PP(9.18, 3500), PP(5, E29+50+5*GS), PP(0, E29+50)]
a(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="none" stroke="#111" stroke-width="2.6"/>')
arrowhead(pts[1], (pts[1][0]+(pts[2][0]-pts[1][0])*0.5, pts[1][1]+(pts[2][1]-pts[1][1])*0.5))
for d, ft, nm, lab in ((9, 3500, "NESTS", "3500"), (5, 2200, "CHOCO", "2200")):
    x, y = PP(d, ft)
    if nm == "CHOCO":
        a(f'<path d="M{x-7} {y-7} L{x+7} {y+7} M{x+7} {y-7} L{x-7} {y+7}" stroke="#111" stroke-width="3"/>')
    else:
        a(f'<polygon points="{x},{y-8} {x+7},{y+5} {x-7},{y+5}" fill="#fff" stroke="{MAG}" stroke-width="2"/>')
    line((x, y+10), (x, Y1-26), "#888", 0.8, "3 3")
    text(x, y-14, nm, 11, "bold", "middle"); text(x, y-27, lab, 10.5, "bold", "middle")
    text(x, Y1-12, f"{d:.1f} NM", 9.5, anchor="middle", col="#444")
x, y = PP(5, 2200)
text(x+12, y+26, f"GS {E29+50+round(5*GS)}", 9.5, col="#333")
text((PP(5, 0)[0]+PP(0, 0)[0])/2, PP(2.4, 1700)[1], "265°", 13, "bold", "middle")
text((PP(5, 0)[0]+PP(0, 0)[0])/2+20, PP(2.4, 1700)[1]+60, "3.00° · TCH 50", 9.5, anchor="middle", col="#333")
# DA marker and go-around
dd = (E29+200-(E29+50))/GS
x, y = PP(dd, E29+200)
line((x-10, y), (x+30, y), "#c0392b", 2); text(x+34, y+4, f"DA {E29+200} (200)", 10, "bold", col="#c0392b")
ga = [(x, y), (gx0-70, PP(0, 1500)[1]), (60, PP(0, 3000)[1])]
a(f'<polyline points="{" ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in ga)}" fill="none" stroke="#111" stroke-width="1.8" stroke-dasharray="7 5"/>')
arrowhead(ga[1], ga[2])
text(66, PP(0, 3000)[1]-8, "GO-AROUND: 265° to 1500, RIGHT", 9.5, "bold")
text(66, PP(0, 3000)[1]+5, "direct WINDY, climb 3000", 9.5, "bold")
# altitude scale
for ftv in (1000, 2000, 3000, 4000):
    yv = PP(0, ftv)[1]; line((952, yv), (959, yv), "#111", 1); text(948, yv+3, str(ftv), 8.5, anchor="end", col="#555")
text(948, Y0+16, "ft AMSL", 9, anchor="end", col="#555")
text(50, Y0+18, "PROFILE · ILS RWY 26", 11, "bold")

# ---------- minima ----------
Y2 = 1096
box(40, Y2, 920, 100, sw=2)
heads = ["", "CAT A", "CAT B", "CAT C", "CAT D"]
colx = [40, 300, 465, 630, 795]
for i, h in enumerate(heads):
    if i: line((colx[i], Y2), (colx[i], Y2+100), w=1)
    text(colx[i]+8, Y2+15, h, 10.5, "bold")
line((40, Y2+21), (960, Y2+21), w=1)
rows = [("ILS 26  DA", [f"{E29+200} (200)  RVR 550 m"]*4),
        ("LOC 26  MDA", [f"950 ({950-E29})  1200 m"]*4),
        ("RNAV 08  LNAV/VNAV DA", [f"{E11+250} (250)  1000 m"]*4),
        ("RNAV 08  LNAV MDA", [f"980 ({980-E11})  1500 m"]*4),
        ("CIRCLING  north of RWY only", [f"1400 ({1400-ELEV})  1600 m"]*2+[f"1500 ({1500-ELEV})  2400 m"]*2)]
for r, (n, vals) in enumerate(rows):
    y = Y2+35+r*15.5
    text(48, y, n, 10, "bold")
    for i, v in enumerate(vals): text(colx[i+1]+8, y, v, 10)

# ---------- check altitudes, timing, lighting ----------
Y3 = 1206
box(40, Y3, 455, 184, sw=2)
text(50, Y3+18, "ILS 26 CHECK ALTITUDES (GS)", 11, "bold")
cx0 = [50, 170, 235, 300, 365, 430]
for i, d in enumerate([None, 1, 2, 3, 4, 5]):
    t = "Dist THR 26" if d is None else f"{d}.0 NM"
    text(cx0[i], Y3+42, t, 10.5, "bold" if d is None else "normal")
    t2 = "Altitude ft" if d is None else f"{round((E29+50+d*GS)/10)*10}"
    text(cx0[i], Y3+60, t2, 12 if d else 10.5, "bold")
line((40, Y3+70), (495, Y3+70), w=1)
text(50, Y3+88, "LOC 26 TIMING  CHOCO to MAP (THR 26) 5.0 NM", 10.5, "bold")
gss = [70, 90, 100, 120, 140, 160]
text(50, Y3+108, "GS kt", 10); text(50, Y3+124, "Time", 10); text(50, Y3+140, "ROD ft/min", 10)
for i, gsk in enumerate(gss):
    x = 140+i*58; t = 5/gsk*3600
    text(x, Y3+108, str(gsk), 10.5, "bold"); text(x, Y3+124, f"{int(t//60)}:{int(t%60):02d}", 10.5); text(x, Y3+140, str(round(gsk*101.27*math.tan(math.radians(3))/10)*10), 10.5)
text(50, Y3+162, "LOC: do not descend below MDA before CHOCO. MAP at THR 26.", 9.5, col="#333")
text(50, Y3+176, "Temperature: below 0°C apply cold-temperature correction.", 9.5, col="#333")
box(505, Y3, 455, 184, sw=2)
text(515, Y3+18, "LIGHTING AND NOTES", 11, "bold")
for i, t in enumerate(["RWY 26: ALS CAT I 900 m, PAPI 3.0° (left), TDZ,",
                       "   HIRL, centreline lights. RWY 08: SALS 420 m,",
                       "   PAPI 3.0° (left), HIRL.",
                       "RNAV 08: RNP APCH. LNAV/VNAV with baro-VNAV;",
                       "   NA below 0°C. LPV not available (no EGNOS SoL in UK).",
                       "Circling: north of runway only (Hilltown, P1).",
                       "Wind farm 2 NM E: 8 turbines 150 m AGL, lit.",
                       "Birds: ducks cross 2 NM S of the field.",
                       "Lost comms and SIDs: see page 2 (10-9)."]):
    text(515, Y3+38+i*16, t, 10.5)
a('</svg>')
svg = "\n".join(o)
open('chart_p1.svg', 'w').write(svg)
print("ok", E11, E29, ELEV)
