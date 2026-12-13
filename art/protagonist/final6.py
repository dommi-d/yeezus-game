import dollengine as E
from optlib import pal,setc
from PIL import Image,ImageDraw
setc(TW=7,HR=8.5,AW=4.5,LW=8,TK=1.0,TKX=1.0)
def bg_tile(tw,th):
    bg=Image.new('RGB',(tw,th),(110,36,40));d=ImageDraw.Draw(bg)
    for y in range(0,th-60,14):
        for x in range(-(y//14%2)*18,tw,36): d.rectangle([x,y,x+33,y+11],fill=(142,52,50),outline=(96,28,34))
    d.rectangle([0,th-52,tw,th],fill=(46,28,50));d.line([(0,th-52),(tw,th-52)],fill=(24,14,30),width=3);return bg,d
if __name__=='__main__':
    OUTF=[('A  Red track jacket','#c9473a','#6b707c','#e8e0d0','#f0e8d8'),
    ('B  White tee, black pants','#e8e2d4','#23202c','#e8e0d0','#c9473a'),
    ('C  Olive jacket, tan pants','#5f6b3e','#a8895a','#ece6da','#e8d8a8'),
    ('D  Orange hoodie-less, grey','#d9822b','#3a3f4c','#ece6da','#2a1c26'),
    ('E  Teal jacket, cream pants','#2f7f86','#d8cfb8','#ece6da','#f0e8d8'),
    ('F  All black, red trim','#26232e','#17151c','#ece6da','#e0403a')]
    S=5;tw,th=E.CW*S+20,E.CH*S+60
    sh=Image.new('RGB',(tw*3,th*2),(20,10,28))
    for i,(n,j,p,s_,t) in enumerate(OUTF):
        pal(j,p,s_,t);bg,d=bg_tile(tw,th);sp=E.draw(E.POSES['idle']).resize((E.CW*S,E.CH*S),Image.NEAREST)
        bg.paste(sp,(10,th-52-70*S),sp);d.text((8,6),n.upper(),fill=(255,240,200));sh.paste(bg,((i%3)*tw,(i//3)*th))
    sh.save('protagonist_outfits2.png')
    # full pose sheet in outfit A
    pal(*OUTF[0][1:]);S=6;tw,th=E.CW*S+30,E.CH*S+30
    sheet=Image.new('RGB',(tw*4,th*2),(20,10,28))
    for i,(k,Pz) in enumerate(E.POSES.items()):
        bg,d=bg_tile(tw,th);sp=E.draw(Pz).resize((E.CW*S,E.CH*S),Image.NEAREST);bg.paste(sp,(15,th-52-70*S),sp)
        d.text((8,6),k.upper(),fill=(255,240,200));sheet.paste(bg,((i%4)*tw,(i//4)*th))
    sheet.save('protagonist_v6.png')