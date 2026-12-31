"""Draw the lower city's circulation plan from the same polygons as the map."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from streets import *
from yards import sites

paper='#10232c'
floor='#cba17d'
roof='#f3e8ce'
bridge='#26847d'
court='#b6d388'
field='#833c33'
im=Image.new('RGB',(1800,1650),paper)
d=ImageDraw.Draw(im)
def pt(x,y):return round(895+.221*x),round(820-.221*y)
def shape(p,color,inside=paper):
    for q in getattr(p,'geoms',[p]):
        d.polygon([pt(*a) for a in q.exterior.coords],color)
        for r in q.interiors:d.polygon([pt(*a) for a in r.coords],inside)
def label(x,y,text,size,color=roof,anchor='mm'):
    d.text((x,y),text,font=ImageFont.truetype('arialbd.ttf',size),fill=color,anchor=anchor)
label(110,75,'UNDER FEATHERS',55,anchor='lm')
label(1690,75,'DISTRICT  02     /     N  ↑',26,anchor='rm')
d.line((110,137,1690,137),'#52747b',2)
shape(boundary,roof)
shape(lane,floor,roof)
for q in courts:shape(q,court)
for n,(at,cut,*_) in sites.items():
    x,y,z=at
    l,b,r,t=cut
    shape(Point(x,y).buffer(440) if n=='roulette' else rect(x+l,y+b,x+r,y+t),field)
shape(walk,bridge,floor)
for q in slots:shape(q,paper)
for c in climbs:
    shape(c.part(0,c.end),bridge)
    for i in range(1,c.steps):
        d.line([pt(*c.at(c.first+i*c.run,s)) for s in (-56,56)],floor,2)
    x,y=pt(*c.at(c.door))
    d.ellipse((x-9,y-9,x+9,y+9),roof,paper,3)
shape(Point(-50,407).buffer(206),paper)
shape(Point(792,869).buffer(176),paper)
for n,(at,*_) in sites.items():
    x,y,z=at
    if n=='maze':y-=260
    l,t=pt(x,y)
    label(l,t-13,n.upper(),26)
    label(l,t+18,f'Z  {z:+}',19,'#efc494')
for i,(x,y) in enumerate(stops,1):label(*pt(x,y),f'0{i}',28,paper)
label(*pt(-50,407),'F',27)
label(*pt(792,869),'W',25)
for i,(name,color) in enumerate([('Street',floor),('Regroup',court),('Drift',roof),('Guard walk',bridge),('Game',field)]):
    x=116+i*320
    d.rectangle((x,1500,x+31,1531),color)
    label(x+48,1516,name,27,anchor='lm')
label(115,1595,'F    Founder stairs        W    Well landing        Z    Height        Ring on a green stair    Door for guards',25,'#a5c5c9','lm')
im.save(Path(__file__).with_name('plan.png'))
