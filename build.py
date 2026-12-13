import json,base64
d=json.load(open('data.json'))
m='data:image/png;base64,'+base64.b64encode(open('art/mapbg.png','rb').read()).decode()
F=base64.b64encode(open('art/fonts/silk.woff','rb').read()).decode()
open('index.html','w').write(open('game.html').read().replace('__FONT__',F).replace('__DATA__',json.dumps(d,separators=(',',':'))).replace('__MAPBG__',m))


print('built')
