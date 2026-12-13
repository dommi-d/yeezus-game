import mapvar
from mapvar import *
from scipy import ndimage as ndi
import numpy as np
src0=Image.open('/mnt/user-data/uploads/f7a51b85-image.png').convert('RGB');a0=np.array(src0)
SH,SW0=a0.shape[:2];a1=np.zeros((SH,SW0+80,3),np.uint8);a1[:,:SW0]=a0
for c in range(237,SW0+80):
    sc=236-(c-236)
    if 0<=sc<SW0: a1[:,c]=a0[:,sc]
src=Image.fromarray(a1);a=a1.astype(int);SW=SW0+80
m=((a[...,0]-a[...,2])>4)&(np.arange(SH)[:,None]>36)
m=ndi.binary_closing(m,iterations=2);m=ndi.binary_opening(m,iterations=1);m=ndi.binary_fill_holes(m)
lab,n=ndi.label(m);sz=ndi.sum(m,lab,range(1,n+1));m=lab==(1+int(np.argmax(sz)))
yy,xx=np.mgrid[0:SH,0:SW]
apx=int(xx[m][np.argmin(yy[m])]);apy=int(yy[m].min())
m&=(yy<=186)&(xx<=236)&(xx>=147-(yy-apy)*1.03-1)     # flat base, no right-hand chunk, clean left edge
XR=lambda y:int(204+(y-97)*.82) if y>=108 else 236
for y in range(108,187):
    xl=int(147-(y-apy)*1.03);xl=max(xl,0)
    if m[y].any(): m[y,XR(y)+1:]=False;m[y,xl:XR(y)+1]=True      # solid base, right side slopes down to the floor like the left
lab,n=ndi.label(m);sz=ndi.sum(m,lab,range(1,n+1));m=lab==(1+int(np.argmax(sz)))
ys,xs=np.nonzero(m);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
crop=src.crop((x0,y0,x1,y1));mk=Image.fromarray((m[y0:y1,x0:x1]*255).astype(np.uint8))
K=.7;sw,sh=int(crop.width*K),int(crop.height*K)
crop=crop.resize((sw,sh),Image.LANCZOS);mk=mk.resize((sw,sh),Image.BILINEAR).point(lambda v:255 if v>140 else 0)
lum=np.array(crop.convert('L')).astype(float);inm=np.array(mk)>0
lo,hi=np.percentile(lum[inm],2),np.percentile(lum[inm],99.5);l=np.clip((lum-lo)/(hi-lo),0,1)**1.9
RAMP=[hexc(c) for c in ['#101a33','#1c2b48','#27395c','#3a5886','#5a7eae','#86a8d4','#b4d0ee','#e6f2ff']]
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.
out=np.zeros((sh,sw,4),np.uint8)
for y in range(sh):
    for x in range(sw):
        if inm[y,x]:
            v=l[y,x]*(len(RAMP)-1);i=int(v);f=v-i
            if f>B[y%4,x%4]*.9:i=min(len(RAMP)-1,i+1)
            out[y,x]=(*RAMP[i],255)
edge=ndi.binary_dilation(inm)&~inm;out[edge]=(*hexc('#060a16'),255)
sp=Image.fromarray(out,'RGBA').resize((sw*2,sh*2),Image.NEAREST)
AXs=int((apx-x0)*K*2);print('sprite',sp.size,'apex x in sprite',AXs)
def scene(name,ax,N,door,seed,tag):
    img,d,glow,g=sky(seed,(ax,20))
    oy=238-sp.height+1;ox=ax-AXs
    msk=Image.new('L',(W,H),0);msk.paste(sp.split()[3],(ox,oy))
    glow=Image.composite(Image.new('RGB',(W,H),(0,0,0)),glow,msk.filter(ImageFilter.MaxFilter(3)))  # rays don't wash the mountain
    g=ImageDraw.Draw(glow)
    img=haze(img,225);img.paste(sp.convert('RGB'),(ox,oy),sp.split()[3]);d=ImageDraw.Draw(img);floor(d)
    mapvar.AX=ax;path_and_nodes(d,g,N,door=door);finish(img,glow,name)
def zig(ax,amp,door_x,jit=0,mode=0):
    r=random.Random(ax+mode);N=[(ax-64,46),(ax,52)]
    ys=[92,120,148,174,196,214,228]
    for i,y in enumerate(ys):
        sgn=(1 if i%2==0 else -1) if mode!=1 else (1 if (i//2)%2==0 else -1)
        N.append((max(34,min(446,ax+sgn*(amp*(.35+i/9*.9))+r.randint(-jit,jit))),y))
    N.append((door_x,238));return N
ax=250;scene('map_FINAL.png',ax,zig(ax,120,30,10,0),(30,238),ord('C'),'C')
