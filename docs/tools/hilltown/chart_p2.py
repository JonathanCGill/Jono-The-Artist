import runpy, math
C = runpy.run_path('chart.py')           # reuse geometry, fixes and helpers from page 1
ns = runpy.run_path('gen.py')
rot, fmt, latlon, along = C['rot'], C['fmt'], C['latlon'], C['along']
ARP, T11, T29, E11, E29, ELEV, VAR, FT = C['ARP'], C['T11'], C['T29'], C['E11'], C['E29'], C['ELEV'], C['VAR'], C['FT']
elev = ns['elev']
W, H = 1000, 1414
o = []; a = o.append
def text(x, y, t, s=12, w="normal", anchor="start", col="#111", it=False, rotate=0, halo=False):
    h = ' stroke="#fff" stroke-width="3" paint-order="stroke"' if halo else ''
    a(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{s}" font-weight="{w}" text-anchor="{anchor}" fill="{col}"'
      f'{" font-style=\"italic\"" if it else ""}{h} transform="rotate({rotate} {x:.1f} {y:.1f})">{t}</text>')
def line(p, q, col="#111", w=1.2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w}"{d}/>')
def box(x, y, w, h, sw=1.2): a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#111" stroke-width="{sw}"/>')

a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="210mm" height="297mm" font-family="Arial, Helvetica, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
# ---------- header ----------
box(40, 30, 920, 130, sw=2)
text(52, 62, "HILL TOWN INTL (HTIA)", 26, "bold"); text(52, 84, "HILLTOWN", 14, "bold", col="#444")
text(948, 58, "AERODROME CHART", 20, "bold", "end")
text(948, 78, "AIRAC 2613 · eff 24 DEC 2026 · Amdt 2 · Chart 10-9", 11, anchor="end", col="#444")
a('<rect x="52" y="94" width="300" height="20" fill="#111"/>')
text(202, 108.5, "FICTIONAL CHART · NOT FOR NAVIGATION", 11.5, "bold", "middle", "#fff")
text(360, 108.5, "Page 2 of 2", 10, col="#444")
line((40, 122), (960, 122))
facts = [("ARP", fmt(ARP)), ("Elev", f"{ELEV} ft"), ("Var", "0.3° E (2026), 0.2° W/yr"), ("TWR", "118.300"), ("GND", "121.900"), ("ATIS", "127.250")]
xs = [40, 220, 310, 520, 640, 760]
for (n, v), x in zip(facts, xs):
    if x > 40: line((x, 122), (x, 160))
    text(x+8, 136, n, 9.5, col="#444"); text(x+8, 153, v, 12.5, "bold")

# ---------- aerodrome diagram ----------
DX0, DY0, DW, DH = 40, 170, 920, 560
box(DX0, DY0, DW, DH, sw=2)
a(f'<defs><clipPath id="adc"><rect x="{DX0}" y="{DY0}" width="{DW}" height="{DH}"/></clipPath></defs>')
g = 1.35; ox, oy = 8, 28           # map-unit window origin shown at the frame corner
def M(p): return (DX0+(p[0]-ox)*g, DY0+(p[1]-oy)*g+18)
a('<g clip-path="url(#adc)">')
a(f'<g transform="translate({DX0-ox*g:.2f} {DY0-oy*g+18:.2f}) scale({g})">')
a('<rect x="-200" y="-200" width="1400" height="1000" fill="#f4f6ef"/>')
fence = " ".join(f"{x},{y}" for x, y in ns['FENCE'])
a(f'<polygon points="{fence}" fill="#fff" stroke="#555" stroke-width="1.2" stroke-dasharray="5 3"/>')
# approach lighting
a('<g transform="rotate(-5 320 140)">')
for k in range(1, 11):                     # RWY 29 ALS 900 m to the east
    x = 570+k*10.35
    a(f'<line x1="{x:.1f}" y1="{107-(6 if k in (3,6,9) else 2)}" x2="{x:.1f}" y2="{107+(6 if k in (3,6,9) else 2)}" stroke="#d29a00" stroke-width="1.6"/>')
a('<line x1="570" y1="107" x2="673.5" y2="107" stroke="#d29a00" stroke-width="0.8"/>')
for k in range(1, 5):                      # RWY 11 SALS 420 m to the west
    x = 70-k*12
    a(f'<line x1="{x}" y1="105" x2="{x}" y2="109" stroke="#d29a00" stroke-width="1.6"/>')
a('<line x1="70" y1="107" x2="22" y2="107" stroke="#d29a00" stroke-width="0.8"/>')
# runway, markings, taxiways, apron, buildings
a('<rect x="70" y="85" width="500" height="44" fill="#3a3a3a"/>')
for yy in range(90, 125, 6):
    a(f'<rect x="72" y="{yy}" width="10" height="3" fill="#fff"/><rect x="558" y="{yy}" width="10" height="3" fill="#fff"/>')
for x in range(118, 525, 30): a(f'<rect x="{x}" y="105" width="16" height="3" fill="#fff"/>')
for x in (125, 515): a(f'<rect x="{x}" y="91" width="10" height="5" fill="#fff"/><rect x="{x}" y="118" width="10" height="5" fill="#fff"/>')
a('<rect x="110" y="160" width="400" height="16" fill="#b5b5b5" stroke="#777" stroke-width="0.6"/>')
a('<rect x="200" y="129" width="12" height="31" fill="#b5b5b5"/><rect x="420" y="129" width="12" height="31" fill="#b5b5b5"/>')
a('<rect x="150" y="177" width="108" height="26" fill="#d3d3d3" stroke="#888" stroke-width="0.6"/>')
for k in range(5): a(f'<text x="{163+k*20}" y="196" font-size="7" text-anchor="middle" fill="#333">{k+1}</text>')
a('<ellipse cx="340" cy="200" rx="80" ry="32" fill="#c9b48a" stroke="#333" stroke-width="1.2"/><ellipse cx="340" cy="200" rx="34" ry="12" fill="#efe3c4"/>')
a('<rect x="445" y="176" width="40" height="28" fill="#888" stroke="#333" stroke-width="0.8"/><rect x="500" y="182" width="12" height="12" fill="#111"/>')
# PAPI on the left of each touchdown zone
for x in (140, 500):
    for k in range(4): a(f'<circle cx="{x+k*4}" cy="{80}" r="1.6" fill="#d29a00" transform="rotate(0)"/>')
a('</g>')
a('<path d="M205 292 L205 212" stroke="#b5b5b5" stroke-width="15"/>')
a('<rect x="70" y="290" width="198" height="126" fill="#999" stroke="#333" stroke-width="0.8"/>')
a('<rect x="348" y="266" width="70" height="26" fill="#e3e3e3" stroke="#888" stroke-width="0.6"/>')
a('<path d="M340 232 L300 280 L300 430" fill="none" stroke="#e2c26a" stroke-width="6"/>')
a('<path d="M590 40 L590 330 Q590 400 560 430" fill="none" stroke="#e2675a" stroke-width="8"/>')
a('<path d="M-10 430 L960 430" fill="none" stroke="#e2c26a" stroke-width="8"/>')
a(f'<polyline points="{" ".join(f"{x},{y}" for x,y in ns["PRAIL"][:4])}" fill="none" stroke="#111" stroke-width="2.5"/>')
a('<rect x="453" y="216" width="18" height="12" fill="#d0342c" stroke="#111" stroke-width="0.8"/>')
for t in ns['TURBINES']:
    x, y = t
    a(f'<g transform="translate({x} {y})" stroke="#555" stroke-width="1.2" fill="none"><line x1="0" y1="0" x2="0" y2="14"/><line x1="0" y1="0" x2="0" y2="-9"/><line x1="0" y1="0" x2="8" y2="5"/><line x1="0" y1="0" x2="-8" y2="5"/></g>')
a('<g transform="rotate(-5 320 140)">' + "".join(f'<ellipse cx="320" cy="107" rx="{rx}" ry="{ry}" fill="none" stroke="#c0392b" stroke-width="1.3" stroke-dasharray="2 4"/>' for _, rx, ry in ns['CRASH']) + '</g>')
a('</g></g>')
# labels in page space
def L(p, t, s=10.5, w="bold", anchor="middle", col="#111", dx=0, dy=0, rotate=0):
    x, y = M(p); text(x+dx, y+dy, t, s, w, anchor, col, rotate=rotate, halo=True)
L(rot(70, 150), "08", 15, dx=-20, dy=6)
L(rot(575, 150), "26", 15, dx=18, dy=8)
L(rot(320, 75), f"RWY 08/26 · 4350 × 60 m · asphalt", 12, rotate=-5)
L(rot(75, 60), f"THR 08  {E11} ft  085° M", 10, anchor="start")
L(rot(470, 150), f"THR 26  {E29} ft  265° M", 10, anchor="start", dy=0, dx=-40)
L(rot(320, 168), "TWY A", 10, rotate=-5)
L(rot(206, 145), "B", 10, dx=-12)
L(rot(426, 145), "C", 10, dx=14)
L((205, 250), "TWY F", 10, dx=-26)
L(rot(204, 190), "Apron · stands 1–5", 9.5, dy=26, anchor="start", dx=-50)
L(rot(340, 200), "Terminal", 10.5, dy=4)
L(rot(465, 190), "Hangar", 9.5, dy=26)
L(rot(506, 188), f"TWR {round((elev(*rot(506,188))+40)*FT)} ft", 9.5, anchor="start", dx=12)
x_,y_=M((169,353)); text(x_, y_, "FACTORY (private)", 11, "bold", "middle", "#fff")
L((462, 226), "Airport Sta", 9.5, anchor="start", dx=14, dy=4)
L((383, 279), "P", 11, col="#1d4f8a")
L(rot(660, 107), "ALS 900 m", 9.5, dy=-14, col="#8a6500")
L(rot(30, 107), "SALS 420 m", 9.5, dy=-12, col="#8a6500")
L(rot(160, 80), "PAPI", 9, dy=4, dx=6, anchor="start", col="#8a6500")
L(rot(506, 80), "PAPI", 9, dy=-8, col="#8a6500")
L((760, 300), "Wind farm (lit)", 10, col="#555")
L((590, 380), "A412", 9.5, rotate=-90, dx=-14)
L((800, 430), "B3060", 9.5, dy=-8)
x, y = M(ARP); a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="none" stroke="#111" stroke-width="1.5"/><line x1="{x-8:.1f}" y1="{y:.1f}" x2="{x+8:.1f}" y2="{y:.1f}" stroke="#111"/><line x1="{x:.1f}" y1="{y-8:.1f}" x2="{x:.1f}" y2="{y+8:.1f}" stroke="#111"/>')
text(x+8, y+16, "ARP", 9.5, "bold", halo=True)
# lat-long ticks on the frame
for k in range(0, 8):
    mx = ox + k*80; px = DX0+(mx-ox)*g
    if px > DX0+DW-10: break
    lat, lon = latlon((mx, ARP[1])); line((px, DY0+DH-6), (px, DY0+DH), w=1)
    text(px+2, DY0+DH-8, f"W{int(abs(lon)):03d} {abs(lon)%1*60:04.1f}", 8.5, col="#555")
for k in range(0, 6):
    my = oy + k*70; py = DY0+(my-oy)*g+18
    if py > DY0+DH-20: break
    lat, lon = latlon((ARP[0], my)); line((DX0, py), (DX0+6, py), w=1)
    text(DX0+9, py+3, f"N{int(abs(lat)):02d} {abs(lat)%1*60:04.1f}", 8.5, col="#555")
a(f'<path d="M935 {DY0+DH-110} l6 18 l-6 -5 l-6 5 z" fill="#111"/>'); text(935, DY0+DH-80, "N", 10, "bold", "middle")
text(320, DY0+DH-24, "Crash probability per year (dotted red): 1:1 000 · 1:25 000 · 1:100 000", 8.5, col="#c0392b", halo=True)
gx = 760
for i in range(3): a(f'<rect x="{gx+i*38.4:.1f}" y="{DY0+DH-34}" width="38.4" height="5" fill="{"#111" if i%2==0 else "#fff"}" stroke="#111" stroke-width="0.6"/>')
text(gx, DY0+DH-38, "0", 8.5); text(gx+115.2, DY0+DH-38, "750 m", 8.5, anchor="middle")

# ---------- runway data ----------
Y = 742
box(40, Y, 920, 94, sw=2)
heads = ["RWY", "Bearing", "THR coordinates", "THR elev", "TORA / TODA", "ASDA / LDA", "Slope", "Lighting"]
cxs = [48, 100, 210, 400, 480, 600, 710, 770]
for x, h in zip(cxs, heads): text(x, Y+18, h, 10, "bold")
line((40, Y+25), (960, Y+25), w=1)
rows = [("08", "085° M / 085° T", fmt(T11), f"{E11} ft", "4350 / 4350 m", "4350 / 4350 m", "+0.06%", "SALS, PAPI 3°, HIRL"),
        ("26", "265° M / 265° T", fmt(T29), f"{E29} ft", "4350 / 4350 m", "4350 / 4350 m", "-0.06%", "ALS CAT I, PAPI 3°, TDZ, HIRL, RCLL")]
for r, row in enumerate(rows):
    for x, v in zip(cxs, row): text(x, Y+44+r*18, v, 10.5, "bold" if x == 48 else "normal")
text(48, Y+86, "PCN 80/F/B/W/T · strength and surface fictional · runway width on the Hilltown sheet is exaggerated, as roads are on most maps", 9.5, col="#444")

# ---------- waypoints ----------
Y = 846
box(40, Y, 920, 186, sw=2)
text(48, Y+18, "WAYPOINTS AND NAVAIDS (WGS-84)", 11, "bold")
cw = [48, 130, 300, 470]
for x, h in zip(cw, ["Name", "Role", "Coordinates", "Notes"]): text(x, Y+38, h, 10, "bold")
line((40, Y+44), (960, Y+44), w=1)
WPT = [("HTI", "VOR/DME 113.10", ARP, "CH 78X, at the ARP"),
       ("DUCKS", "IAF RWY 26", C['DUCKS'], "4500 ft, track 210° to NESTS"),
       ("NESTS", "IF RWY 26", C['NESTS'], "3500 ft, 9.0 NM from THR 26"),
       ("CHOCO", "FAF RWY 26", C['CHOCO'], "2200 ft, GS check 2170"),
       ("FALLS", "IAF RWY 08", C['FALLS'], "4500 ft, track 150° to SPIRE"),
       ("SPIRE", "IF RWY 08", C['SPIRE'], "3500 ft, 9.0 NM from THR 08"),
       ("CLOCK", "FAF RWY 08", C['CLOCK'], "2200 ft"),
       ("WINDY", "MAHF / SID fix", C['WINDY'], "Hold 180° inbound, right, 3000 ft")]
for i, (n, r, p, nt) in enumerate(WPT):
    y = Y+60+i*15.5
    text(cw[0], y, n, 10.5, "bold"); text(cw[1], y, r, 10.5); text(cw[2], y, fmt(p), 10.5); text(cw[3], y, nt, 10.5)

# ---------- departures and lost comms ----------
Y = 1042
box(40, Y, 455, 348, sw=2)
text(50, Y+20, "DEPARTURES (SID)", 11, "bold")
dep = [("WINDY 1A  RWY 26", ["Climb on 265° to 1500 ft, turn RIGHT", "direct WINDY, climb 4000 ft.", "Min climb gradient 5% to 1500 ft."]),
       ("WINDY 1B  RWY 08", ["Climb on 085° to 1500 ft, turn LEFT", "direct WINDY, climb 4000 ft.", "No right turn below 3000 ft (Hilltown, P1)."])]
y = Y+44
for t, ls in dep:
    text(50, y, t, 11, "bold")
    for k, l in enumerate(ls): text(50, y+16+k*15, l, 10.5)
    y += 76
text(50, y, "Engine failure after take-off", 11, "bold")
for k, l in enumerate(["RWY 26: climb straight ahead to 1500 ft,", "then return via WINDY. RWY 08: climb", "straight ahead, then turn LEFT only.", "Never turn towards Hilltown (south)."]):
    text(50, y+16+k*15, l, 10.5)
text(50, Y+332, "Climb gradients assume terrain shown on the Hilltown sheet.", 9, col="#555")
box(505, Y, 455, 348, sw=2)
text(515, Y+20, "COMMUNICATIONS FAILURE", 11, "bold")
cf = ["Squawk 7600.",
      "VMC: continue in VMC, land at the nearest",
      "suitable aerodrome and report to ATC.",
      "IMC, arriving: continue to the IAF of the",
      "expected approach at the last assigned level",
      "or MSA, whichever is higher. Hold at the IAF",
      "until the expected approach time, then fly the",
      "ILS or RNAV approach and land.",
      "IMC, departing: fly the SID to WINDY at 4000 ft,",
      "hold, then return for the ILS 26 via DUCKS.",
      "",
      "Light signals from the tower apply.",
      "Watch for the tower lamp on final.",
      "",
      "Tower: 118.300 · Ground: 121.900",
      "Approach: 124.500 · ATIS: 127.250",
      "Emergency: 121.500"]
for k, l in enumerate(cf): text(515, Y+44+k*17, l, 10.5, "bold" if k in (0, 14, 15, 16) else "normal")
a('</svg>')
open('chart_p2.svg', 'w').write("\n".join(o))
print("ok")
