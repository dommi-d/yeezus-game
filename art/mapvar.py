from lib import *
import math
names=['ON SIGHT','BLACK SKINHEAD','I AM A GOD','NEW SLAVES','HOLD MY LIQUOR',"I'M IN IT",'BLOOD ON THE LEAVES','GUILT TRIP','SEND IT UP','BOUND 2']
font=ImageFont.load_default()
SHADES=['#8fb0d8','#6f8fb8','#4a678f','#35507a','#27395c','#1c2b48','#142038']
def sky(seed,disc):
    img=gradient(['#03040c','#070b1c','#0e1a3a','#1a3560','#2c5a8a'],0,190);d=ImageDraw.Draw(img);glow=Image.new('RGB',(W,H),(0,0,0));g=ImageDraw.Draw(glow)
    r=random.Random(seed)
    for _ in range(90): img.putpixel((r.randint(0,W-1),r.randint(0,110)),(210,220,255) if r.random()>.5 else (120,140,200))
    cx,cy=disc
    for k in range(-6,7): g.polygon([(cx,cy),(cx+k*60-10,H),(cx+k*60+10,H)],fill=(10,20,32))
    g.ellipse([cx-100,cy-24,cx+100,cy+28],fill=(60,100,130));d.ellipse([cx-62,cy-14,cx+62,cy+16],fill=(190,215,240));d.ellipse([cx-40,cy-8,cx+40,cy+10],fill=(240,250,255))
    return img,d,glow,g
def mountain(d,g,apex,sil,ridge_n=5,seed=1):
    """sil: silhouette points left->right along the base/outline (excluding apex). Faceted fan from apex, lit from left."""
    r=random.Random(seed);n=len(sil)
    for i in range(n-1):
        t=i/(n-2) if n>2 else 0;col=SHADES[min(len(SHADES)-1,int(t*(len(SHADES)-1)+r.random()*.8))]
        mid=((apex[0]+sil[i][0]+sil[i+1][0])/3,(apex[1]+sil[i][1]+sil[i+1][1])/3)
        d.polygon([apex,sil[i],sil[i+1]],fill=hexc(col))
        # sub-facet for angular planes
        m=((sil[i][0]+sil[i+1][0])/2+r.randint(-6,6),(sil[i][1]+sil[i+1][1])/2-r.randint(8,26))
        d.polygon([apex,sil[i],m],fill=hexc(SHADES[min(len(SHADES)-1,int(t*(len(SHADES)-1))+(1 if r.random()>.5 else 0))]))
    d.line([apex]+[sil[0]],fill=hexc('#e6f2ff'));g.line([apex,sil[0]],fill=(30,50,70),width=3)
    for p in sil[1:-1]: d.line([apex,p],fill=hexc('#0a1226'))
def catmull(pts,steps=14):
    out=[];P=[pts[0]]+pts+[pts[-1]]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for s in range(steps):
            t=s/steps;t2=t*t;t3=t2*t
            out.append(tuple(.5*((2*p1[k])+(-p0[k]+p2[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t2+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t3) for k in (0,1)))
    out.append(pts[-1]);return out
AX=None
def path_and_nodes(d,g,N,cur=1,done=(0,),door=None):
    pts=catmull(N);n=len(pts);seg=n/(len(N)-1)
    for j,(x,y) in enumerate(pts):
        i=min(len(N)-2,int(j/seg))
        col=(255,216,138) if i<cur else ((200,220,255) if i==cur else (120,150,200))
        if j%2==0 or True:
            d.rectangle([x-1,y-1,x+1,y+1],fill=col)
            if i<cur: g.rectangle([x-1,y-1,x+1,y],fill=(70,50,10))
    for i,(x,y) in enumerate(N):
        if i==len(N)-1 and door: continue
        if i in done: rr=8;col=(255,216,138);rim=(255,250,220)
        elif i==cur: rr=10;col=(240,250,255);rim=(255,255,255);d.ellipse([x-14,y-14,x+14,y+14],fill=(8,14,30))
        else: rr=7;col=(38,52,82);rim=(80,100,140)
        d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=col,outline=rim)
        if i in done: d.line([(x-4,y),(x-1,y+3),(x+4,y-3)],fill=(120,70,10),width=2);g.ellipse([x-14,y-14,x+14,y+14],fill=(90,60,10))
        elif i==cur: g.ellipse([x-20,y-20,x+20,y+20],fill=(60,90,120));d.ellipse([x-15,y-15,x+15,y+15],outline=(200,230,255));d.polygon([(x-3,y-4),(x+4,y),(x-3,y+4)],fill=(20,30,60))
        else: d.rectangle([x-2,y-1,x+2,y+3],fill=(90,106,140));d.arc([x-2,y-5,x+2,y-1],180,360,fill=(90,106,140))
        lab=str(i+1)+' '+(names[i] if i<=2 else '???')
        side=1 if x<W/2 else -1   # label toward the screen centre... flip so it stays on-screen
        tx=x+14 if x<W-110 else x-14-len(lab)*5
        if x<W/2 and x<110: tx=x+14
        if AX is not None and i>0: tx=(x+14) if x>=AX else (x-14-len(lab)*5)
        if i==0: tx=x-16-len(lab)*5
        tx=max(3,min(tx,W-len(lab)*5-6))
        d.rectangle([tx-2,y-6,tx+len(lab)*5+1,y+5],fill=(2,4,10));d.text((tx,y-5),lab,fill=(255,230,170) if i in done else ((255,255,255) if i==cur else (110,126,160)),font=font)
    if door:
        x,y=door;d.polygon([(x-14,y+8),(x+14,y+8),(x+14,y-4),(x+8,y-12),(x-8,y-12),(x-14,y-4)],fill=(2,2,6),outline=hexc('#6e8cc0'));d.text((x-6,y-5),'10',fill=(120,140,180),font=font)
def hud(out,hudy=True):
    d=ImageDraw.Draw(out)
    d.rectangle([0,0,W,12],fill=(2,4,10));d.text((6,2),'YEEZUS',fill=(190,215,245),font=font);d.rectangle([60,4,200,8],outline=(90,120,170));d.rectangle([61,5,75,7],fill=(255,216,138));d.text((206,2),'1 / 10',fill=(255,216,138),font=font)
    d.rectangle([300,2,414,10],outline=(120,150,200));d.text((304,2),'UPLOAD SONGS  2/10',fill=(190,215,245),font=font);d.rectangle([422,2,474,10],outline=(120,150,200));d.text((430,2),'KEYS',fill=(190,215,245),font=font)
    d.rectangle([6,252,170,266],fill=(2,4,10),outline=(120,150,200));d.text((10,255),'NEXT: 2 BLACK SKINHEAD   PLAY',fill=(255,255,255),font=font)
def floor(d,y=238): d.polygon([(0,y),(W,y),(W,H),(0,H)],fill=(4,5,10));d.line([(0,y),(W,y)],fill=hexc('#bcd8ff'));d.line([(0,y+2),(W,y+2)],fill=hexc('#1a2c4a'))
def haze(img,y0=205):
    hz=Image.new('RGB',(W,H),(0,0,0));hd=ImageDraw.Draw(hz)
    for i in range(8): hd.ellipse([-50+i*70,y0-(i%2)*8,110+i*70,y0+50],fill=(26,52,82))
    return ImageChops.add(img,hz.filter(ImageFilter.GaussianBlur(10)))
def finish(img,glow,name):
    out=glowadd(img,glow,2,8,.8,.8);hud(out);save(crt(out,.08,.4),name)

# A: mountain pushed to the right, leaning summit, path zig-zags up from the lower left across the face
def A():
    img,d,glow,g=sky(4,(120,22));
    mountain(d,g,(340,40),[(170,238),(220,200),(262,238),(318,176),(360,238),(420,190),(480,238)],seed=3)
    img=haze(img);d=ImageDraw.Draw(img);floor(d)
    N=[(300,66),(392,100),(262,126),(410,160),(228,182),(372,208),(150,214),(300,230),(70,226),(56,246)]
    path_and_nodes(d,g,N,door=(56,246));finish(img,glow,'map_A_offset.png')
# B: tall jagged left-leaning peak, path spirals around it like a helix, ends in a cave at the base on the right
def B():
    img,d,glow,g=sky(6,(330,26))
    mountain(d,g,(150,22),[(30,238),(70,180),(96,238),(118,150),(150,238),(196,170),(232,238),(300,200),(350,238)],seed=9)
    img=haze(img);d=ImageDraw.Draw(img);floor(d)
    N=[(150,46),(214,78),(96,106),(224,138),(84,168),(232,196),(112,214),(262,224),(330,240),(400,236)]
    path_and_nodes(d,g,N,door=(400,236));finish(img,glow,'map_B_helix.png')
# C: diagonal ridge, summit top-right, mountain sweeps down to bottom-left; path runs along the ridge as a long S
def C():
    img,d,glow,g=sky(8,(400,18))
    mountain(d,g,(420,30),[(0,200),(60,150),(110,238),(190,160),(250,238),(330,190),(400,238),(480,238)],seed=5)
    img=haze(img);d=ImageDraw.Draw(img);floor(d)
    N=[(408,52),(330,86),(380,128),(270,146),(330,190),(200,184),(250,222),(130,214),(80,236),(24,240)]
    path_and_nodes(d,g,N,door=(24,240));finish(img,glow,'map_C_ridge.png')
# D: close-up, mountain huge and cropped off the right edge; path is a long loop in the foreground winding toward the lower right
def D():
    img,d,glow,g=sky(2,(60,20))
    mountain(d,g,(300,-10),[(110,238),(180,150),(250,238),(300,130),(350,238),(420,150),(500,238)],seed=7)
    img=haze(img);d=ImageDraw.Draw(img);floor(d)
    N=[(60,60),(170,84),(96,116),(250,130),(150,164),(330,172),(210,204),(400,210),(300,234),(430,244)]
    path_and_nodes(d,g,N,door=(430,244));finish(img,glow,'map_D_closeup.png')
for f in (A,B,C,D): f()
