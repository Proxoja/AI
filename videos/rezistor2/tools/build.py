import json,re
TL=json.load(open("tl.json")); s=open("scenes/scene.html").read()
s=re.sub(r"/\*TL\*/.*?/\*END\*/",lambda m:"/*TL*/window.TL="+json.dumps(TL,ensure_ascii=False)+";/*END*/",s,flags=re.S)
open("scenes/built.html","w").write(s); print("built")
