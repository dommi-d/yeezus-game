import numpy as np,math
from PIL import Image,ImageDraw
CW,CH=72,76
def hexc(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
OUT=hexc('#120a16')
def shift(m,dx,dy):
    o=np.zeros_like(m);h,w=m.shape
    ys=slice(max(0,dy),h+min(0,dy));yd=slice(max(0,-dy),h+min(0,-dy));xs=slice(max(0,dx),w+min(0,dx));xd=slice(max(0,-dx),w+min(0,-dx))
    o[ys,xs]=m[yd,xd];return o
def dil(m):
    o=m.copy()
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)): o|=shift(m,dx,dy)
    return o
class Spr:
    def __init__(s): s.px=np.zeros((CH,CW,4),np.uint8)
    def layer(s,fn,col):
        base,hi,sh=col;im=Image.new('L',(CW,CH),0);fn(ImageDraw.Draw(im));m=np.array(im)>0
        s.px[dil(m)&~m]=(*OUT,255);s.px[m]=(*hexc(base),255)
        s.px[m&~shift(m,1,1)&~shift(m,0,1)]=(*hexc(hi),255)
        s.px[m&~shift(m,-1,-1)&~shift(m,0,-1)]=(*hexc(sh),255)
    def img(s): return Image.fromarray(s.px,'RGBA')
JACK=("#b58a52","#e6c088","#6e4e2a");PANT=("#5a6340","#8e9a64","#2e3420");SHOE=("#ece6da","#ffffff","#a89f8e");SKIN=("#7a4630","#b0704c","#3e2218");RED=("#d8d0c0","#ffffff","#8a8070")
def taper(d,a,b,w0,w1):
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy) or 1;nx,ny=-dy/L,dx/L
    d.polygon([(a[0]+nx*w0/2,a[1]+ny*w0/2),(b[0]+nx*w1/2,b[1]+ny*w1/2),(b[0]-nx*w1/2,b[1]-ny*w1/2),(a[0]-nx*w0/2,a[1]-ny*w0/2)],fill=255)
    for p,w in ((a,w0),(b,w1)): d.ellipse([p[0]-w/2,p[1]-w/2,p[1]*0+p[0]+w/2,p[1]+w/2],fill=255)
def arm(s,sh,el,ha,o,sleeve=None):
    sleeve=sleeve or (SKIN if BARE else JACK)
    S=(sh[0]+o,sh[1]);E=(el[0]+o,el[1]);H=(ha[0]+o,ha[1])
    s.layer(lambda d:taper(d,S,E,AW,AW-1),sleeve)
    s.layer(lambda d:taper(d,E,(E[0]+(H[0]-E[0])*.8,E[1]+(H[1]-E[1])*.8),AW,AW-1),sleeve)
    # red cuff + hand
    cx_,cy_=E[0]+(H[0]-E[0])*.75,E[1]+(H[1]-E[1])*.75
    s.layer(lambda d:d.ellipse([cx_-3,cy_-3,cx_+3,cy_+3],fill=255),RED)
    s.layer(lambda d:d.ellipse([H[0]-3.6,H[1]-3.6,H[0]+3.6,H[1]+3.6],fill=255),SKIN)
def leg(s,hip,kn,ft,o,toe=1):
    Hh=(hip[0]+o,hip[1]);K=(kn[0]+o,kn[1]);F=(ft[0]+o,ft[1])
    s.layer(lambda d:taper(d,Hh,K,LW,LW-2),PANT);s.layer(lambda d:taper(d,K,F,LW-2,LW-4),PANT)
    s.layer(lambda d:d.polygon([(F[0]-4,F[1]-3),(F[0]+4,F[1]-4),(F[0]+4+8*toe,F[1]+1),(F[0]+4+8*toe,F[1]+5),(F[0]-5,F[1]+5)],fill=255),SHOE)
BARE=False;HEM=4;DISCO=False;TW=9;HR=7.5;AW=5.5;LW=10;TK=.9;TKX=1.12
def draw(P):
    s=Spr();o=2;J=P
    sh=J['shoulder'];hp=J['hip'];dx,dy=hp[0]-sh[0],hp[1]-sh[1];L=math.hypot(dx,dy);ux,uy=dx/L,dy/L;nx,ny=-uy,ux
    arm(s,sh,*J['armB'],o);leg(s,hp,*J['legB'],o,J.get('toe',1))
    if HEM>6: leg(s,hp,*J['legF'],o,J.get('toe',1))
    # jacket torso (shoulders wide, tapering to the hem)
    hem=(hp[0]+ux*HEM,hp[1]+uy*HEM)
    q=[(sh[0]+nx*-TW+o,sh[1]+ny*-TW),(sh[0]+nx*TW+o,sh[1]+ny*TW),(hem[0]+nx*(TW-1)+o,hem[1]+ny*(TW-1)),(hem[0]+nx*-(TW-1)+o,hem[1]+ny*-(TW-1))]
    s.layer(lambda d:d.polygon(q,fill=255),JACK)
    if BARE:
        cx_=sh[0]+o+ux*2.5;cy_=sh[1]+uy*2.5
        import math as _m
        def scoop(d):
            pts=[]
            for k in range(0,21):
                t=_m.pi*k/20;lx=_m.cos(t)*(TW-2.8);ly=_m.sin(t)*7.5-3
                pts.append((cx_+nx*lx+ux*ly,cy_+ny*lx+uy*ly))
            d.polygon(pts,fill=255)
        s.layer(scoop,SKIN)
    # red stripe along the front edge + collar
    a=(sh[0]+nx*8.5+o,sh[1]+ny*8.5);b=(hem[0]+nx*7.5+o,hem[1]+ny*7.5)
    s.layer(lambda d:d.line([a,b],fill=255,width=2),RED,) if False else None
    for t in range(0,10):
        px=a[0]+(b[0]-a[0])*t/9;py=a[1]+(b[1]-a[1])*t/9
        if 0<=int(px)<CW and 0<=int(py)<CH: s.px[int(py),int(px)]=(*hexc(RED[0]),255)
    if HEM<=6: leg(s,hp,*J['legF'],o,J.get('toe',1))
    arm(s,sh,*J['armF'],o)
    # neck + faceless head (no features)
    hx,hy=J['head'];hx+=o
    s.layer(lambda d:taper(d,(sh[0]+o,sh[1]-1),(hx,hy+4),6,5.5),SKIN)
    s.layer(lambda d:d.ellipse([hx-HR,hy-HR-1,hx+HR,hy+HR-.5],fill=255),SKIN)
    m=np.array(Image.new('L',(CW,CH),0));hm=np.zeros((CH,CW),bool)
    im=Image.new('L',(CW,CH),0);ImageDraw.Draw(im).ellipse([hx-HR,hy-HR-1,hx+HR,hy+HR-.5],fill=255);hm=np.array(im)>0
    if DISCO:
        base=[(150,156,170),(190,196,210),(222,228,240),(120,126,142)]
        ys,xs=np.nonzero(hm)
        for y,x in zip(ys.tolist(),xs.tolist()):
            cx,cy=int(x-(hx-HR)),int(y-(hy-HR-1))
            tile=((cx//3)+(cy//3))%2;h=((cx//3)*7+(cy//3)*13)%4
            c=base[(h+tile*2)%4]
            if cx%3==0 or cy%3==0: c=tuple(int(v*.72) for v in c)   # grout lines
            # sphere shading: lighter top-left, darker bottom-right
            dd=((x-hx)+(y-hy))/ (HR*2.0);c=tuple(max(0,min(255,int(v*(1-.22*dd)))) for v in c)
            s.px[y,x]=(*c,255)
        for k,(dx,dy) in enumerate(((-3,-4),(2,-5),(-5,0),(3,1))): 
            s.px[int(hy+dy),int(hx+dx)]=(255,255,255,255)
        s.px[int(hy-3),int(hx-2)]=(255,255,255,255)
        outl=dil(hm)&~hm;s.px[outl]=(*hexc('#120a16'),255)
    else:
        cap=Image.new('L',(CW,CH),0);ImageDraw.Draw(cap).pieslice([hx-HR-1,hy-HR-2,hx+HR,hy+HR+1],150,360,fill=255);mm=np.array(cap)>0
        s.px[mm&(s.px[...,3]>0)]=(*hexc('#17101a'),255)
    return s.img()
def _t(p,k=None,kx=None):
    k=k or TK;kx=kx or TKX
    return (34+(p[0]-30)*kx, 70-(70-p[1])*k)
def P(head,shoulder,hip,armF,armB,legF,legB,toe=1):
    T=_t;head=T(head);shoulder=T(shoulder);hip=T(hip)
    armF=tuple(T(p) for p in armF);armB=tuple(T(p) for p in armB);legF=tuple(T(p) for p in legF);legB=tuple(T(p) for p in legB)
    head=(head[0],head[1]+1);return dict(head=head,shoulder=shoulder,hip=hip,armF=armF,armB=armB,legF=legF,legB=legB,toe=toe)
POSES={
'run A':P((31,11),(29,22),(25,45),((22,31),(17,28)),((37,30),(41,22)),((37,55),(39,68)),((19,56),(10,69))),
'run B':P((29,10),(28,21),(26,44),((34,31),(38,24)),((21,31),(17,36)),((28,59),(26,73)),((34,53),(28,62))),
'idle':P((26,10),(26,21),(26,45),((31,32),(33,43)),((21,32),(19,43)),((28,60),(28,73)),((24,60),(23,73))),
'hop':P((27,8),(26,19),(26,42),((32,22),(40,15)),((20,22),(12,15)),((33,52),(31,62)),((22,52),(19,60))),
'dive':P((47,41),(38,36),(24,30),((45,46),(50,54)),((42,48),(46,57)),((16,22),(8,16)),((18,32),(8,28))),
'crouch':P((30,30),(27,39),(22,53),((20,45),(14,49)),((24,47),(18,52)),((33,56),(32,70)),((18,60),(14,72))),
'hit / down':P((30,40),(28,49),(24,61),((33,55),(34,61)),((24,57),(22,66)),((34,61),(34,73)),((18,70),(8,73))),
'strike':P((27,10),(26,21),(26,45),((36,22),(46,22)),((19,27),(16,21)),((34,58),(38,73)),((17,59),(12,73))),
}
