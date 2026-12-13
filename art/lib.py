import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
W,H=480,270
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.0
def clamp(v,a,b): return max(a,min(b,v))
def hexc(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def lerpc(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def gradient(colors,y0,y1,x0=0,x1=W):
    cols=[hexc(c) if isinstance(c,str) else c for c in colors]
    arr=np.zeros((H,W,3),np.uint8); xs=np.arange(W)
    for y in range(H):
        t=clamp((y-y0)/(y1-y0),0,1)*(len(cols)-1); i=int(min(len(cols)-2,t)); f=t-i
        thr=BAY[y%4][xs%4]; use=(thr<f)[:,None]
        arr[y]=np.where(use,np.array(cols[i+1]),np.array(cols[i]))
    return Image.fromarray(arr)
def noise_blocks(seed,bw,bh):
    rs=np.random.RandomState(seed); n=rs.rand(H//bh+2,W//bw+2); return np.kron(n,np.ones((bh,bw)))[:H,:W]
def glowadd(base,glow,r1=2,r2=7,k1=.9,k2=.9):
    a=glow.filter(ImageFilter.GaussianBlur(r1)); b=glow.filter(ImageFilter.GaussianBlur(r2))
    out=ImageChops.add(base,Image.eval(a,lambda v:int(v*k1))); out=ImageChops.add(out,Image.eval(b,lambda v:int(v*k2)))
    return ImageChops.add(out,glow)
def crt(img,scan=.10,vig=.38):
    a=np.asarray(img).astype(np.float32)
    a[1::2]*= (1-scan)
    yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2); a*= (1-vig*np.clip(d-.55,0,1)**1.5)[...,None]
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def save(img,path,s=3): img.resize((W*s,H*s),Image.NEAREST).save(path)
def poly(d,pts,fill=None,outline=None,w=1):
    if fill: d.polygon(pts,fill=fill)
    if outline: d.line(pts+[pts[0]],fill=outline,width=w)
def jag(x0,y0,x1,y1,seed,amp=14,n=9):
    r=random.Random(seed); pts=[(x0,y0)]
    for i in range(1,n):
        t=i/n; pts.append((x0+(x1-x0)*t+r.uniform(-amp,amp), y0+(y1-y0)*t))
    pts.append((x1,y1)); return pts
def bolt(d,pts,col,w=2):
    d.line(pts,fill=col,width=w)
def discE(d,cx,cy,rx,ry,fill): d.ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=fill)
def cloud(d,cx,cy,sz,cols,seed):
    r=random.Random(seed); n=6+int(sz/10)
    parts=[(cx+(i-n/2)*sz*.32+r.uniform(-3,3), cy+r.uniform(-sz*.08,sz*.08), sz*(.22+r.random()*.2)*(1-abs(i-n/2)/n*.7)) for i in range(n)]
    for (x,y,rr) in parts: d.ellipse([x-rr,y-rr*.8+4,x+rr,y+rr*.8+4],fill=cols[0])
    for (x,y,rr) in parts: d.ellipse([x-rr*.9,y-rr*.8,x+rr*.9,y+rr*.65],fill=cols[1])
    for (x,y,rr) in parts: d.ellipse([x-rr*.7-2,y-rr*.85-2,x+rr*.55-2,y+rr*.35-2],fill=cols[2])
def text(d,xy,s,fill,font=None): d.text(xy,s,fill=fill,font=font or ImageFont.load_default())
