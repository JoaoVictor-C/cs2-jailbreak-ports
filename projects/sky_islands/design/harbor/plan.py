"""District 3 working sketch. Local XY, deck at z=0. Run with Python."""
from pathlib import Path
import sys,math
from shapely.geometry import Point,MultiPoint,LineString,box
from shapely.ops import unary_union
from PIL import Image,ImageDraw,ImageFont
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'games'/'surf'))
import ride

# Preserve the full Surf paths. A through-shaft needs clearance at every depth.
courses,bad=ride.every()
assert not bad
def harbor(x,y,*rest):return x,y+2400
ramps=[MultiPoint([harbor(*v) for v in r.corners()]).convex_hull
       for c in courses.values() for r in c['ramps']]
goals=[Point(harbor(*c['goal'])).buffer(c['goal'][3]) for c in courses.values()]
drop=Point(-2550,0)
clearance=min(drop.distance(q) for q in ramps+goals)-474
assert clearance>500
print(len(ramps),'ramps, shaft margin',round(clearance),'units')

def path(xys,width):return LineString(xys).buffer(width/2,cap_style=2,join_style=2)
def deck(x,y,w,h,cut=90):
    return box(x-w/2+cut,y-h/2+cut,x+w/2-cut,y+h/2-cut).buffer(cut,quad_segs=1)
fields=[drop.buffer(474),deck(2650,0,1850,1880),deck(0,1875,1640,650),deck(0,-3100,1840,2820)]
# Bhop must sit clear of the courses. The highest projected ramp
# beneath Wipeout must leave room for the pool and supporting structure.
assert all(fields[3].disjoint(q) for q in ramps+goals)
beneath=[v[2] for c in courses.values() for r in c['ramps']
         if fields[1].intersects(MultiPoint([harbor(*v) for v in r.corners()]).convex_hull)
         for v in r.corners()]
assert max(beneath,default=-9999)<-500
print("Highest ramp beneath Wipeout",round(max(beneath)) if beneath else "none")
courts=[deck(-1450,-1310,840,640),deck(1340,1340,820,660),deck(0,0,1140,820)]
ring=[(-1450,-1310),(0,-1310),(1310,-1310),(1340,1340),(-1450,1340),(-1450,-1310)]
roads=[path(ring,336),path([(-2100,0),(1830,0)],420),path([(0,1550),(0,-1690)],414),
       path([(-2550,-600),(-2550,-1310),(-1450,-1310)],320),
       path([(2650,900),(2650,1340),(1340,1340)],320),
       path([(-2800,-2510),(-2310,-2510),(-1450,-1310)],390)]
rim=drop.buffer(742)
city=unary_union([*roads,*courts,*fields,rim])
assert city.geom_type=='Polygon'
for c in courts:assert all(c.disjoint(f) for f in fields)
# Each field gets a second access from the perimeter route.
roads.extend([path([(-810,1550),(-810,1340)],250),path([(805,-1310),(805,-1690)],250)])
city=unary_union([*roads,*courts,*fields,rim])
bg='#0d2632'; blue='#163949'; ink='#0c2936'; cream='#ffeac2'; wood='#bf9567'
jade='#77cdb9'; brass='#ffb660'; rust='#a84e3d'; light='#c5dddd'
im=Image.new('RGB',(1900,1450),bg)
d=ImageDraw.Draw(im)
def text(p,s,size,col=cream,anchor='mm',font='arialbd'):
    d.text(p,s,fill=col,font=ImageFont.truetype(font+'.ttf',size),anchor=anchor)
def pt(x,y):return (693+.165*x,613-.165*y)
def label(x,y,s,size=21,col=cream):text(pt(x,y),s,size,col)
def shape(q,color,stroke=None,w=2):
    for part in getattr(q,'geoms',[q]):
        if part.is_empty:continue
        d.polygon([pt(*v) for v in part.exterior.coords],color,stroke,width=w)
        for r in part.interiors:d.polygon([pt(*v) for v in r.coords],bg,stroke,width=w)
def line(points,col,width):d.line([pt(*p) for p in points],col,width,joint='curve')
for x in range(-3500,3900,500):line([(x,2450),(x,-4600)],blue,1)
for y in range(-4500,2500,500):line([(-3500,y),(3900,y)],blue,1)
text((84,55),'J A I L B R E A K      /      0 3       +       C O N C E P T',19,brass,'lm')
text((80,130),'Storm Harbor',83,cream,'lm','georgiab')
text((1340,139),'DECK   /   PLAN',19,light,'rm')
d.line((85,193,1810,193),'#537982',2)
shape(city.buffer(24),ink,brass)
shape(city,wood,cream)
for c in courts:shape(c,jade,cream,3)
shape(fields[0],rust,cream,4)
for r in [340,550,630]:
    d.ellipse([pt(-2550-r,r),pt(-2550+r,-r)],outline=cream,width=2)
for f in fields[1:]:shape(f,blue,cream,4)
for x in (1930,2380,2830,3280):
    line([(x,-820),(x,820)],'#366575',9)
for y in (-550,550):
    shape(Point(2620,y).buffer(165),rust,brass)
    line([(2160,y),(3080,y)],cream,6)
for x in (-600,0,600):
    for sign in (-1,1):
        for i in range(9):
            a=x+sign*129+32*math.sin(i*2)
            shape(deck(a,-2280-i*230,127,120,14),wood if i!=4 else jade)
    shape(deck(x,-4260,462,150,20),cream)
    line([(x-120,1920),(x,2070),(x+120,1920)],jade,7)
for x,y,s in [(-2550,0,'DROPPER'),(2650,0,'WIPEOUT'),(0,1795,'SURF'),(0,-1930,'BHOP')]:
    shape(deck(x,y,858 if x!=-2550 else 740,222,22),rust)
    label(x,y,s,19)
for i,(x,y) in enumerate([(-1450,-1310),(0,0),(1340,1340)],1):
    label(x,y,'0'+str(i),27,ink)
label(-2450,-2510,'IN',21,ink)
line([(-3170,-2510),(-2730,-2510)],brass,4)
line([(-2820,-2440),(-2730,-2510),(-2820,-2580)],brass,4)
# Guard path offset to keep the rally floor unobstructed.
line([(-1500,550),(-820,550),(-570,750),(750,750),(1240,480),(1630,480)],ink,20)
line([(-1500,550),(-820,550),(-570,750),(750,750),(1240,480),(1630,480)],brass,8)
for x,y in [(-1500,550),(1630,480)]:shape(Point(x,y).buffer(104),ink,brass,4)
d.line((1400,238,1400,1360),'#537982',2)
def note(y,s,sz=23,c=light):text((1450,y),s,sz,c,'lm')
note(269,'THE HIGH TIDE',30,brass)
for i,s in enumerate(['A shipyard caught above','a storm. Follow the dry','docks to the games, or','take the outer loop.']):note(330+i*35,s)
for i,(num,title,sub) in enumerate([('01','Arrival quay','Count in before splitting.'),('02','Market square','See all four entrances.'),('03','Signal yard','Reform above the docks.')]):
    y=535+i*120
    note(y,num+'    '+title,25,jade)
    note(y+40,sub,21)
note(958,'BELOW DECK',25,brass)
for i,s in enumerate(['Projected Surf courses','and the Dropper shaft']):note(1003+i*30,s,20)
def inset(x,y):return 1630+x*.019,1220-y*.019
for c,color in zip(courses.values(),[jade,brass,'#cc88ab']):
    d.line([inset(*harbor(*r.r0)) for r in c['ramps']],color,3)
d.ellipse([inset(-3024,474),inset(-2076,-474)],fill=rust,outline=cream,width=2)
note(1350,'Shaft margin   '+str(round(clearance))+' units',19)
text((110,1235),'KEY',19,brass,'lm')
for i,(color,s) in enumerate([(jade,'Regrouping court'),(brass,'Guard walk'),(wood,'Main deck')]):
    y=1275+i*37
    d.rectangle((110,y-9,130,y+9),color)
    text((151,y),s,21,light,'lm')
im.save(here/'plan.png')
