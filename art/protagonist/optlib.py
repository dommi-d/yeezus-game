import dollengine as E
from PIL import Image,ImageDraw
def setc(**k):
    for a,b in k.items(): setattr(E,a,b)
def pal(jack,pant,shoe,trim,skin='#7a4630'):
    def tri(h):
        c=[int(h[i:i+2],16) for i in (1,3,5)];f=lambda c,m:'#%02x%02x%02x'%tuple(min(255,int(v*m)) for v in c)
        return (h,f(c,1.3),f(c,.6))
    E.JACK=tri(jack);E.PANT=tri(pant);E.SHOE=tri(shoe);E.RED=tri(trim);E.SKIN=(skin,'#b0704c','#3e2218')
