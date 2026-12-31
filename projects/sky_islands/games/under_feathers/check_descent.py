"""Validate the new stair against the standalone lower-city geometry."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'district2'))
from streets import walk,upper,rect,courts
from build_under_feathers import offset
from descent import runs

def check():
    ox,oy,oz=offset
    (x,y,z),(X,Y,Z),n=runs[-1]
    assert x==X and Z==oz and runs[0][0][2]-Z==2000
    assert sum(k for _,_,k in runs)*16==2000
    clearances=[]
    for i in range(n-1):
        lo=y+(Y-y)*i/(n-1)-oy
        hi=y+(Y-y)*(i+1)/(n-1)-oy
        tread=rect(x-140-ox,lo,x+140-ox,hi)
        assert all(tread.disjoint(c) for c in courts)
        bottom=z-oz-16*(i+1)-28
        for level,h in [(upper,224),(walk,224)]:
            if level.intersects(tread):clearances.append(bottom-h)
    assert min(clearances)>=80,clearances
    print('Minimum headroom above existing decks:',min(clearances))
if __name__=='__main__':check()
