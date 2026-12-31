from pathlib import Path
"""Draw the two orthographic District 1 maps from the local generated VMAP.
Run with Python after building the district. North is Hammer +Y.
The game fields and landed jails use plan symbols instead of moving models.
"""
import sys,ast,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from shapely.geometry import Polygon,box,Point,LineString
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,'..')
import plaza_ground as p, arena_ground as a,hall
S=.25
W,H=3520,2225
def pt(x,y):return (round((x+10360)*S),round((5570-y)*S))
bg=Image.new("RGB",(W,H),"#102237")
d=ImageDraw.Draw(bg)
for i in range(-10500,4000,500):
 x,y=pt(i,0);d.line((x,0,x,H),fill="#182e44")
for j in range(-3000,5600,500):
 x,y=pt(0,j);d.line((0,y,W,y),fill="#182e44")
im=Image.new("RGBA",bg.size)
d=ImageDraw.Draw(im)
def poly(ps,c,o=None,w=2):
 ps=[pt(x,y) for x,y in ps]
 d.polygon(ps,fill=c)
 if o:d.line(ps+[ps[0]],fill=o,width=w,joint="curve")
def shape(q,*args):
 for v in getattr(q,"geoms",[q]):
  if hasattr(v,"exterior"):poly(v.exterior.coords,*args)
def circ(x,y,r,c,o=None,w=2):
 X,Y=pt(x,y);r*=S
 d.ellipse((X-r,Y-r,X+r,Y+r),c,o,w)
def line(ps,c,w):
 d.line([pt(*q) for q in ps],fill=c,width=w,joint="curve")
def rect(x,y,X,Y,*args):shape(box(x,y,X,Y),*args)
def txt(x,y,s,size=30,f="segoeuib",color="#f9f3df",stroke=0):
 d.text(pt(x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',size),fill=color,anchor="mm",stroke_width=stroke,stroke_fill="#11273b")
cream="#e5d8b9";ink="#14283c";gold="#f7c779";edge="#96876a";jade="#479787"
from common import OUT
import vmap

def geometry():
 E=vmap.load(str(Path(OUT)/'maps/district1.vmap'))["E"]
 rest=set(vmap.world(E)["a"]["children"][1])
 for i,_,material,vertices in vmap.faces(E):
  if i not in rest or '/tools/' in material:continue
  z=sum(q[2] for q in vertices)/len(vertices)
  if z < -240 or z>950:continue
  normal=vmap.normal(vertices)
  if normal[2]<.02:continue
  yield z,normal,material.split('/')[-1].split('.')[0],[(x,y) for x,y,_ in vertices]

table=list(geometry())
colors=dict(h_marble="dbd8c7",d1_travertine="d7c8a9",d1_bronze="486171",h_gold="d6a24c",h_ivy="658c78",h_plaza="f0c579",h_shine="ffe28a",h_ivory="ece5cf",grass="7a9e79",lagoon="4fa9b8",d1_limestone="cec6ab",h_pave="e2d7bd",d1_basalt="596578",dark="39445a",d1_carpet="43567b",h_feather="f9f4dd")
for z,(nx,ny,nz),m,pts in sorted(table,key=lambda t:t[0]):
 if (650<pts[0][0]<1400 and -760<pts[0][1]<-485) or (-830<pts[0][0]<-65 and pts[0][1]<-2160):continue
 if m in ['h_soft','h_desk'] or z< -175:continue
 if z>185 and (-2400<pts[0][0]<-1340 and -40<pts[0][1]<1540 or 1739<pts[0][0]<3004 and 320<pts[0][1]<1610):continue
 if m=="h_feather" and z>300:continue
 tint=.74+.22*nz+.17*(ny-nx)+.00013*z
 c=bytes.fromhex(colors.get(m,'b3b1a2'))
 poly(pts,tuple(max(0,min(255,round(v*tint))) for v in c))
for n in p.ORDER:
 q=p.plan.jail(n)
 angle,r,z=p.DOCK[n]
 shape(LineString([p.spot(angle,r-155),q.centroid.coords[0]]).buffer(92,cap_style=2),cream,edge)
 shape(q.buffer(9,join_style=3),"#b58846",gold,3)
 shape(q.buffer(-30,join_style=3),"#58493e","#e3b361",2)
 shape(q.buffer(-53,join_style=3),None,"#a78961",2)
 cx,cy=q.centroid.coords[0]
 circ(cx,cy,129,"#493733","#aa8654",3)
for k in range(10,0,-1):shape(a.PIT.buffer(k*36).difference(a.BROKEN),"#cdc1a4","#9d947f",2)
shape(a.PIT,"#e5d6b4",edge)
rect(-5800,2780,-3600,4060,jade,ink,4)
rect(-5770,2810,-3630,4030,None,"#b5dfbd",3)
line([(-4700,2810),(-4700,4030)],"#b5dfbd",3)
circ(-4700,3420,182,None,"#b5dfbd",3)
for i in [-1,1]:
 rect(-4700+i*1070,3120,-4700+i*812,3720,None,"#b5dfbd",3)
for v in a.plan.JUMP.values():shape(v,jade,"#b5dfbd",3)
line(a.FEATHER,cream,26)
shape(a.GALLERY,"#9c8672",edge)
for path in (a.plan.WEST,a.plan.EAST):line(path,"#ab8053",32);line(path,cream,24)
circ(*a.Q,674,jade,ink,4)
for r in (627,546):circ(*a.Q,r,None,"#78ba9d",3)
rect(-816,-216,116,716,ink)
for i in range(6):
 for j in range(6):
  x,y=-800+150*i,-200+150*j
  rect(x,y,x+144,y+144,["#60a598","#d69669","#778fb8","#c4a468"][(i+3*j)%4])
rect(1928,554,2780,1406,jade,ink,4)
for j in range(7):line([(1959,590+j*117),(2749,590+j*117)],"#83bca6",4)
rect(-710,-2050,-190,-1650,jade,cream,5)
line([(-450,-1650),(-450,-1440)],cream,56)
rect(520,-1020,1480,-880,jade,cream,3)
shape(Polygon(hall.ISLE),"#6c86ac",cream,4)
rect(-2316,24,-1428,1476,None,"#9cbae1",3)
rect(-1990,24,-1750,1476,"#435e82")
for y in range(150,1500,250):
 for x in (-2270,-1625):rect(x,y-61,x+176,y+61,"#b1c9dc")
circ(*p.E,330,ink,gold,7)
circ(*p.E,268,"#243e53","#967a51",3)
circ(-4340,440,174,"#5eacbc",cream,6)
rect(2180,-922,2780,-456,"#96765d",cream,4)
line([(2470,-922),(2470,-456)],cream,4)
for i in ast.parse(Path('build_district1.py').read_text(encoding='utf8')).body:
 if isinstance(i,ast.Assign) and getattr(i.targets[0],'id',None)=='SECRET':stones=ast.literal_eval(i.value)
for x,y,z in stones:circ(x,y,46,cream,edge)
mask=im.getchannel('A')
for offset,color in [(15,"#060f20"),(9,"#655a50"),(4,"#b5a07e")]:
 bg.paste(color,(0,offset,W,H+offset),mask)
bg.paste(im,mask=mask)
d=ImageDraw.Draw(bg)
out=Path('../..')/'design'
bg.save(out/'meridian_clean.png')
def label(x,y,s,sz=30,c=ink,t="#fff9e9"):
 f=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',sz)
 X,Y=pt(x,y);r=f.getlength(s)/2+16
 d.rounded_rectangle((X-r,Y-sz*.8,X+r,Y+sz*.85),radius=8,fill=c)
 txt(x,y,s,sz,color=t)
for n,roman in zip(p.ORDER,p.ROMAN):
 x,y=p.plan.jail(n).centroid.coords[0]
 txt(x,y,roman,27,color=gold)
for x,y,s in [(*a.Q,"Slither"),(-4700,3420,"Stadium"),(*a.J,"Longjump"),(-350,250,"Colors"),(2354,980,"Lasers"),(1000,-950,"Rope"),(-450,-1870,"Dodge")]:
 label(x,y,s,35,"#103d40")
for x,y,s in [(-1870,775,"Armory"),(-5214,-767,"Well"),(-4910,50,"Jail plaza"),(-2290,-509,"West gate"),(1830,-625,"Garden"),(2480,-700,"XIII"),(-1330,2010,"Feather ring"),(-4700,2440,"Gallery"),(-4130,536,"Fountain")]:label(x,y,s,25)
for x,y in [(-4090,-770),(-1760,-490),(-4800,1790),(-35,-963),(990,182),(-7220,3470),(-2150,2980),(1190,960)]:
 circ(x,y,75,"#b94442","white",3);circ(x,y,21,"white")
# Name the three new open floors so the warden can call them out.
for x,y,title in [(-7220,3470,"Hill court"),(-2150,2980,"Bank court"),(1190,960,"East court")]:
 txt(x,y-165,title,24,color=ink)
txt(1810,4840,"DISTRICT  01     /     JAILBREAK",32,color=gold)
txt(1810,4430,"Meridian",98,'georgiab')
txt(1810,4050,"S K Y    I S L A N D S",28,color="#adc4d8")
line([(220,3780),(3400,3780)],"#496179",2)
for j,(s,c) in enumerate([("Minigame",jade),("Jail dock",gold),("Regroup","#b94442")]):
 x=665+j*1090;circ(x-350,3480,55,c)
 txt(x,3480,s,28)
for j,n in enumerate(p.ORDER):
 x=675+(j//4)*1110;y=3090-j%4*205
 txt(x-328,y,p.ROMAN[j],26,color=gold)
 txt(x+38,y,n.title(),26)
txt(1800,2190,"XIII    /    Garden observatory",25,color=gold)
txt(-8000,-660,"N",36,'georgiab',gold)
poly([(-8000,-820),(-8110,-1170),(-8000,-1090),(-7890,-1170)],gold)
line([(-8500,-1520),(-7500,-1520)],cream,5)
for x in [-8500,-8000,-7500]:line([(x,-1480),(x,-1560)],cream,4)
txt(-8000,-1700,"1,000 units",26)
bg.save(out/'meridian_overhead.png')
