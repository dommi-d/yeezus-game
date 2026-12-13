import dollengine as E
from optlib import pal,setc
from final6 import bg_tile
from PIL import Image
setc(TW=6,HR=8.5,AW=5,LW=8,TK=1.0,TKX=1.0,HEM=4,DISCO=True,BARE=True)
pal('#26232e','#121016','#f4f0e6','#2a2732','#7a4630')
E.SHOE=('#f4f0e6','#ffffff','#b8b2a2')
S=6;tw,th=E.CW*S+30,E.CH*S+30
sheet=Image.new('RGB',(tw*4,th*2),(20,10,28))
for i,(k,Pz) in enumerate(E.POSES.items()):
    bg,d=bg_tile(tw,th);sp=E.draw(Pz).resize((E.CW*S,E.CH*S),Image.NEAREST);bg.paste(sp,(15,th-52-70*S),sp)
    d.text((8,6),k.upper(),fill=(255,240,200));sheet.paste(bg,((i%4)*tw,(i//4)*th))
sheet.save('protagonist_v9.png')
