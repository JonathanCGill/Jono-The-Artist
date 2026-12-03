import json, math, base64, io, runpy
import numpy as np
ns=runpy.run_path('gen.py')   # reuses the print map's geometry and terrain model
elev=ns['elev']; CONTOURS=ns['CONTOURS']; cx,cy=ns['cx'],ns['cy']; lx0,ly0=ns['lx0'],ns['ly0']
def rot(x,y,ang=-5,ox=320,oy=140):
    t=math.radians(ang); dx,dy=x-ox,y-oy
    return (ox+dx*math.cos(t)-dy*math.sin(t), oy+dx*math.sin(t)+dy*math.cos(t))
# contours, thinned
cont=[]
for lv,seg in CONTOURS:
    pts=seg[::2].tolist() if len(seg)>20 else seg.tolist()
    cont.append({"lv":lv,"d":"M"+" L".join(f"{x:.0f} {y:.0f}" for x,y in pts)})
# hillshade png
from PIL import Image
xs=np.arange(40,960,2.0); ys=np.arange(40,1360,2.0)
GX,GY=np.meshgrid(xs,ys); Z=elev(GX,GY)
dzdx=np.gradient(Z,axis=1)/2; dzdy=np.gradient(Z,axis=0)/2
az,alt=math.radians(315),math.radians(45)
slope=np.arctan(np.hypot(dzdx,dzdy)*1.6); aspect=np.arctan2(-dzdx,dzdy)
hs=np.sin(alt)*np.cos(slope)+np.cos(alt)*np.sin(slope)*np.cos(az-aspect)
hs=np.clip(hs,0,1)
# hypsometric tint
t=np.clip((Z-30)/600,0,1)
lo=np.array([226,236,214]); mid=np.array([238,228,200]); hi=np.array([222,204,178])
col=np.where(t[...,None]<0.4, lo+(mid-lo)*(t[...,None]/0.4), mid+(hi-mid)*((t[...,None]-0.4)/0.6))
rgb=np.clip(col*(0.55+0.55*hs[...,None]),0,255).astype(np.uint8)
im=Image.fromarray(rgb); buf=io.BytesIO(); im.save(buf,"PNG",optimize=True)
hill="data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode()
# houses on terraces
houses=[];trees=[]
for r,n in [(142,30),(92,20),(46,10)]:
    for k in range(n):
        ang=2*math.pi*k/n+0.05; deg=math.degrees(ang)%360
        if abs(deg-90)<14: continue
        if r==142 and 150<deg<190: continue
        if r==46 and (deg>200 or 230<deg<330): continue
        x=cx+r*math.cos(ang); y=cy+r*math.sin(ang)
        (trees if k%4==2 else houses).append([round(x,1),round(y,1),round(deg+90)])
def spiral(cx,cy,R,turns,n=300):
    return "M"+" L".join(f"{cx+R*i/n*math.cos(-math.pi/2+i/n*turns*2*math.pi):.1f} {cy+R*i/n*math.sin(-math.pi/2+i/n*turns*2*math.pi):.1f}" for i in range(n+1))
pt=lambda L:"M"+" L".join(f"{x} {y}" for x,y in L)
ctl=rot(506,188)
data={
 "contours":cont,"hillshade":hill,"houses":houses,"trees":trees,
 "spiral":spiral(cx,cy,160,3),"moleSpiral":spiral(lx0,ly0,100,2),
 "walk":pt(ns['WALK']),"rail":pt(ns['RAIL']),"prail":pt(ns['PRAIL']),
 "fence":ns['FENCE'],"turbines":ns['TURBINES'],
 "crash":[{"p":p,"rx":rx,"ry":ry} for p,rx,ry in ns['CRASH']],
 "flood":" ".join("M"+" L".join(f"{x:.0f} {y:.0f}" for x,y in seg[::2])+" Z" for seg in ns['FLOODSEGS']),
}
P=[]
def add(id,name,cat,x,y,desc,z=1.0,alias=""):
    P.append({"id":id,"name":name,"cat":cat,"x":round(x,1),"y":round(y,1),"desc":desc,"z":z,"alias":alias})
add("hilltown","Hilltown","town",cx,cy,"Walled hill town built in terraces around a clock-face spiral street. The castle stands at the summit, 612 m.",0,"town")
add("castle","Hilltown Castle","attraction",cx,cy-8,"Castle at the summit of Hilltown, 612 m. The falls begin here.",1.6)
add("falls","Hilltown Falls","attraction",cx,cy+95,"Waterfall that cascades down the terraces through three pools and leaves through an arch in the town wall.",1.8,"waterfall")
add("cathedral","Hilltown Cathedral","attraction",392,812,"Cathedral on the west terrace, facing east, with its tower at the west end.",1.6,"church")
add("viewpoint","Castle Viewpoint","attraction",cx-40,cy+4,"Views over the Turbine Fields, the airport and Moletown.",2.6)
for t,deg,name,cat,desc in [("PO",332,"Hilltown Post Office","civic","Post office on the upper terraces."),("Sch",208,"Hilltown School","school","School on the west terraces."),("PH",28,"The Clock Inn","food","Public house on the east terraces."),("Mkt",262,"Hilltown Market","shop","Market on the north terraces, near the gate.")]:
    an=math.radians(deg); add(t.lower(),name,cat,cx+117*math.cos(an),cy+117*math.sin(an),desc,2.2)
add("gate","Town Gate","civic",540,606,"Main gate in the town wall, where the A412 arrives from the airport.",2.2)
add("sta-hill","Hilltown Station","transit",468,584,"Rail station outside the town wall. Trains to Hill Town International Airport. Start of the Station Walk to Moletown (5.8 km).",1.2,"train rail")
add("sta-air","Airport Station (HTIA)","transit",462,226,"Airport rail station beside the terminal. Trains to Hilltown.",1.2,"airport station train")
add("sta-mole","Moletown Station","transit",74,1058,"Station on the line to the quarry. End of the Station Walk from Hilltown.",1.2,"train rail")
add("airport","Hill Town International Airport (HTIA)","airport",320,128,"International airport, formerly Aeromechanica International. Runway 08/26, aerodrome elevation 161 m (528 ft). The terminal has a woven bird's-nest roof.",0,"airport runway flights htia aeromechanica")
add("terminal","Bird's Nest Terminal","airport",*rot(340,200),"Passenger terminal with a woven bird's-nest roof.",1.8)
add("tower","Control Tower","airport",*ctl,"Air traffic control tower.",2.2)
add("parking","Terminal Car Park","parking",383,279,"Car park outside the airport fence, next to the terminal access road.",2.2)
add("factory","Aeromechanica Aircraft","industry",169,353,"The aircraft factory, where the Chocolatus was built. Large works with a sawtooth roof and two chimneys. Its own taxiway leads to the airport apron.",1.2,"factory works")
add("substation","Electricity Substation","industry",515,384,"Takes power from the Turbine Fields and feeds the factory and Hilltown.",2.0)
add("turbines","Turbine Fields","nature",820,300,"Wind farm, kept clear of the runway approach and its crash probability zones.",0.8,"wind farm")
add("moletown","Moletown","town",lx0,ly0,"Quarry town. The town itself lies below ground, under a quarry floor at 38 m. Inside the 100-year flood plain: the quarry fills in a 1-in-100-year flood.",0,"quarry")
add("shafts","Moletown Shafts","industry",lx0-40,ly0-30,"Three shafts and an adit lead down into the underground town.",2.2,"adit mine")
add("reservoir","Reservoir","water",428,1145,"Reservoir held back by the main dam on the river.",1.2,"lake water")
add("dam1","Main Dam","industry",424,1193,"Dam across the river below the reservoir.",2.0)
add("dam2","Moletown Dam","industry",303,1118,"Dam on the side stream that supplies Moletown.",2.0)
add("hillwood","Hill Wood","nature",868,875,"Mixed woodland east of Hilltown.",1.0,"forest")
add("molewood","Mole Wood","nature",520,1290,"Broadleaf woodland south of the reservoir.",1.0,"forest")
add("meadow1","Flower Meadow","nature",341,1300,"Poppies and lupins south of Moletown.",1.8)
add("meadow2","Flower Meadow","nature",767,922,"Poppies and lupins east of Hilltown.",1.8)
add("pilgrims","Pilgrims' Way","trail",800,990,"Pilgrim route below Hilltown, crossing the falls stream by a footbridge.",1.4,"walk path")
add("walk","Station Walk","trail",250,652,"5.8 km walking path from Hilltown Station to Moletown Station, with numbered km posts. For keeping fit.",1.2,"walk path fitness")
add("bridge","Falls Bridge","civic",561,1010,"Bridge where the A49 crosses the stream from Hilltown Falls.",2.4)
data["places"]=P
html=open('gmap_template.html').read().replace("__DATA__",json.dumps(data,separators=(',',':')))
open('hilltown_maps.html','w').write(html)
print(len(html)//1024,"KB", len(cont),"contours")
