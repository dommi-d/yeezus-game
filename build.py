import json
d=json.load(open('data.json'))
open('index.html','w').write(open('game.html').read().replace('__DATA__',json.dumps(d,separators=(',',':'))))
print('built')
