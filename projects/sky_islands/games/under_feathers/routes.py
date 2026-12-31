"""Projection of the combined map's new approaches, north up and east right."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from build_under_feathers import descent, offset

dark='#102634'
ivory='#fbefd2'
gold='#ffc36f'
green='#68daca'
slate='#355366'
im=Image.new('RGB',(1850,1240),dark)
d=ImageDraw.Draw(im)
def xy(x,y,z=64):return (140+.271*(x-1320),483-.155*(y-800)+.245*(64-z))
def label(x,y,s,n=26,col=ivory,anchor='mm'):
    d.text((x,y),s,font=ImageFont.truetype('arialbd.ttf',n),fill=col,anchor=anchor)
def poly(q,col,outline=None,z=64):
    d.polygon([xy(x,y,z) for x,y in q],col,outline,width=2)
def pad(x,y,X,Y,z=64,c=slate):
    poly([(x,y),(X,y),(X,Y),(x,Y)],c,'#89a4ad',z)
def dot(p,r,c):
    x,y=xy(*p)
    d.ellipse((x-r,y-r,x+r,y+r),c)
def route(points,c):
    pts=[xy(*v) for v in points]
    d.line(pts,dark,13,'curve')
    d.line(pts,c,7,'curve')
    for p in [points[0],points[-1]]:
        dot(p,13,c)
        dot(p,6,dark)
label(92,78,'From Lasers to the Deep',55,anchor='lm')
label(1756,82,'DISTRICTS   01    /    02',23,green,'rm')
d.line((90,145,1760,145),slate,2)
# Arrival square at the actual datum below the chapel.
pad(5650,200,7250,1720,offset[2])
label(1490,887,'FOUNDER SQUARE',22)
for x,y in [(6992,1669),(6468,800)]:
    d.line([xy(x,y),xy(x,y,offset[2])],'#517183',2)
for a,b,n in reversed(descent.runs):
    for i in range(n-1):
        def interp(t):return [u+(v-u)*t/(n-1) for u,v in zip(a,b)]
        x,y,_=interp(i)
        X,Y,_=interp(i+1)
        w,h=(126,0) if x==X else (0,126)
        pad(x-w,y-h,X+w,Y+h,a[2]-16*(i+1),'#704e36')
for x,z in [(4640,-576),(5900,-1280)]:pad(x,-620,x+280,-340,z)
pad(1150,160,3170,1480)
pad(1774,350,2964,1500,64,'#162f3e')
label(*xy(2369,866),'LASERS',25)
for x,y,X,Y in [(3170,660,4490,940),(4490,540,5070,1060),(5070,660,6050,940),
                 (6050,660,6364,1180),(6364,695,6582,1180),(6582,695,6836,1420),(6580,1420,7350,1960)]:
    pad(x,y,X,Y)
route([(1250,760),(1620,760),(1620,250),(3040,250),(3040,800),(4780,800)],ivory)
route([(4780,800),(6200,800),(6200,1060),(6710,1060),(6710,1669),(6992,1669)],green)
route([(4780,800),descent.runs[0][0],(4780,-480,-576),(6040,-480,-1280),
       descent.runs[-1][1],(6040,620,-1936)],gold)
dot((6468,800),13,ivory)
for i in range(0,2000,65):
    d.line([xy(6992,1669,64-i),xy(6992,1669,64-i-31)],green,5)
dot((6992,1669,-1936),12,green)
label(191,323,'East court',25)
label(442,626,'Follow the south wall',23)
label(863,423,'Chapel bridge',24)
label(1074,366,'Turn right',26,gold)
d.line((1074,391,1074,448),gold,3)
label(915,715,'City Stairs',26,gold)
label(1580,252,'Well drop',26,green)
label(1520,546,'Hoist',23)
label(1750,1042,'2,000 units below the bridge',22,'#a6c7cd','rm')
d.line((90,1100,1760,1100),slate,2)
label(90,1160,'GROUP   /   Walk both ways',25,gold,'lm')
label(665,1160,'FAST   /   Drop through the well',25,green,'lm')
label(1760,1160,'HOIST   /   Press E to ride',25,ivory,'rm')
im.save(Path(__file__).with_name('routes.png'))
