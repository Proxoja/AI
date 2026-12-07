import json
# (start,end,text,section) — vaqtlar ASR bo'yicha
R=[(1.8,5.3,"Oppoq-oppoq kichkina Damas,","v1"),(5.3,8.6,"Ertalabdan ishga shoshar.","v1"),(8.6,12.8,"G'ildiraklari g'ir-g'ir aylanar,","v1"),(12.8,15.4,"Ko'chalarda quvnoq yurar!","v1")]
CH=["Bip-bip, Damas, bip-bip!","Kichkina-yu, mehnatkash!","Bip-bip, Damas, bip-bip!","Hammaning do'sti — Damas!"]
def ch(ts,tag): return [(a,b,CH[i],tag) for i,(a,b) in enumerate(ts)]
R+=ch([(15.4,20.0),(20.0,23.3),(23.3,27.7),(27.7,30.0)],"c1")
R+=[(31.0,34.0,"Tandirdan issiq non olib,","v2"),(35.1,37.0,"Do'konlarga eltib berar.","v2"),(37.8,42.1,"Olma, uzum, qovun-tarvuz —","v2"),(42.1,45.0,"Bozorga ham yetkazar!","v2")]
R+=ch([(45.8,49.2),(49.2,52.3),(53.0,56.6),(56.6,59.1)],"c2")
R+=[(60.0,63.0,"Svetofor qizil yondi —","v3"),(63.6,66.0,"To'xta, Damas, shoshmagin!","v3"),(66.7,70.0,"Sariq yondi — tayyorlan,","v3"),(70.7,74.5,"Yashil yondi — yo'lga tush!","v3")]
R+=[(75.0,78.2,"Bir, ikki, uch, to'rt, besh —","v4"),(78.2,81.2,"Besh yo'lovchi o'tirdi.","v4"),(82.0,85.1,"Kamarlarni taqdingizmi?","v4"),(85.1,87.6,"Unda, Damas, haydadik!","v4")]
R+=ch([(88.6,92.5),(92.5,95.5),(95.5,99.6),(99.6,101.6)],"c3")
R+=[(103.1,105.6,"Katta mashinalar kulishdi:","br"),(106.6,109.0,"\"Sen juda kichkinasan!\"","br"),(109.6,113.3,"Damas aytdi: \"Kichkinaman,","br"),(113.3,116.0,"Lekin hammaga yordamchiman!\"","br")]
R+=[(117.0,120.3,"Kech kirdi, oy chiqdi,","v5"),(121.0,123.0,"Charchab qoldi Damasjon.","v5"),(124.8,127.4,"Garajiga kirib oldi —","v5"),(128.0,130.0,"Xayrli tun, do'stginam!","v5")]
R+=ch([(131.1,134.5),(134.5,138.0),(138.0,141.6),(141.6,144.0)],"c4")
asr=json.load(open('audio/asr.json')); AW=[w for s in asr for w in s['w']]
lines=[]
for i,(a,b,txt,sec) in enumerate(R):
    txt=txt.replace(' —',''); ws=txt.split(); 
    # ASR so'zlari shu qatorda bo'lsa va soni teng bo'lsa — ulardan foydalan
    inl=[w for w in AW if w[0]>=a-0.15 and w[0]<b-0.05]
    if len(inl)==len(ws): st=[max(a,w[0]) for w in inl]
    else:
        L=[len(w)+2 for w in ws]; tot=sum(L); acc=0; st=[]
        for l in L: st.append(a+(b-a)*0.92*acc/tot); acc+=l
    words=[{"w":w,"s":round(s,3)} for w,s in zip(ws,st)]
    lines.append({"id":f"{sec}_{i}","sec":sec,"text":txt,"start":a,"end":b,"words":words})
json.dump({"duration":153.19,"bpm":135.25,"phase":0.41,"lines":lines},open('tl.json','w'),ensure_ascii=False,indent=0)
print(len(lines))
