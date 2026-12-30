"""剪錄音：b/*.wav（Qwen3-TTS，aiden）→ games/phonics-rocket/a/*.mp3"""
import wave, array, math, os, subprocess, re, sys
OUT="/Users/hung1029/word game for kids/games/phonics-rocket/a/"; SR=24000; os.makedirs("t",exist_ok=True)
def rd(f): w=wave.open(f); assert w.getframerate()==SR; a=array.array("h",w.readframes(w.getnframes())); return [x/32768 for x in a]
def wr(f,x): w=wave.open(f,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(array.array("h",[int(max(-1,min(1,v))*32767) for v in x]).tobytes()); w.close()
def fade(x,i,o):
    x=x[:]; n=len(x); i,o=int(i*SR),int(o*SR)
    for k in range(min(i,n)): x[k]*=k/i
    for k in range(min(o,n)): x[n-1-k]*=.5-.5*math.cos(math.pi*k/o)
    return x
def loud(x,db,win=.05):
    w=int(win*SR); best=max(math.sqrt(sum(v*v for v in x[i:i+w])/w) for i in range(0,max(1,len(x)-w+1),w//4)); pk=max(map(abs,x)); g=min(10**(db/20)/best,.89/pk); return [v*g for v in x]
def save(n,x): wr("t/x.wav",[0]*int(.05*SR)+x+[0]*int(.09*SR)); subprocess.run(["ffmpeg","-v","error","-y","-i","t/x.wav","-ac","1","-b:a","64k",OUT+n+".mp3"],check=True)
S={k:rd(f"b/{k}.wav") for k in ("A","B","C","D","G","H","H2","I")}
# 字母：(檔, 開始, 完, 拉長幾多倍, 淡出, 大細聲)
PH={ "a":("D",1.822,2.015,1.5,.06,-17),"e":("D",2.612,2.755,1.75,.05,-17),"i":("D",3.45,3.575,1.8,.05,-17),"o":("D",4.05,4.225,1.5,.06,-17),"u":("D",4.748,4.905,1.7,.05,-17),
 "s":("D",5.73,5.89,2,.08,-22),"f":("D",6.425,6.54,2,.08,-23),"m":("D",7.29,7.43,2,.08,-19),"n":("D",8.10,8.27,2,.08,-19),"l":("B",8.585,8.70,1.7,.06,-19),"z":("C",5.025,5.115,2,.05,-20),"v":("C",1.165,1.265,1.9,.06,-20),
 "p":("A",4.42,4.525,1,.03,-19),"t":("A",3.262,3.352,1,.028,-19),"c":("C",7.955,8.055,1,.035,-19),"h":("B",5.915,6.055,1.2,.05,-19),"b":("C",6.925,7.06,1.1,.06,-18),"d":("A",8.55,8.69,1.1,.06,-18),"g":("A",9.565,9.715,1.1,.05,-18),"j":("B",9.65,9.81,1.1,.05,-18),
 "r":("C",8.955,9.085,1.5,.05,-19),"w":("C",2.33,2.465,1.4,.05,-19),"y":("C",4.23,4.355,1.4,.05,-19),"x":("D",4.275,4.51,1,.06,-22) }
PH["k"]=PH["c"]
PH.update({ "sh":("I",2.02,2.285,1.5,.09,-22),"ch":("G",2.268,2.385,1,.03,-19),"th":("I",3.885,4.095,1.6,.09,-25),"qu":("G",4.03,4.195,1.1,.055,-19) })
for n,(b,s,e,st,fo,db) in PH.items():
    x=S[b][int(s*SR):int(e*SR)]
    if st!=1:
        wr("t/a.wav",fade(x,.003,.003)); subprocess.run(["ffmpeg","-v","error","-y","-i","t/a.wav","-af",f"atempo={1/st:.4f}","-ar",str(SR),"t/b.wav"],check=True); x=rd("t/b.wav")
    save("ph-"+n,fade(loud(x,db),.006,fo))
SEG={"A":([(1.4,1.91),(2.44,2.77),(3.28,3.74),(4.43,4.86),(5.46,5.81),(6.49,7.02),(7.6,8.11),(8.56,9.03),(9.58,9.95),(10.55,11.28)],"sun ant tiger pig ink nose moon dog gift octopus"),
 "B":([(1.47,1.69),(2.43,2.65),(3.2,3.55),(4.11,4.61),(5.03,5.45),(5.96,6.17),(6.64,7.05),(7.59,7.95),(8.6,9.13),(9.66,10.16)],"cat kite egg umbrella rabbit hat ball fish lion juice"),
 "C":([(1.18,1.87),(2.34,2.73),(3.33,3.74),(4.24,4.65),(5.02,5.55),(6.06,6.39),(6.94,7.36),(7.97,8.33),(8.97,9.4),(10.09,10.4)],"volcano water fox yellow zebra bed bus cup red bat")}
SEG.update({"G":([(1.38,1.78),(2.28,2.62),(3.15,3.53),(4.05,4.59),(5.14,5.63),(6.16,6.72)],"ship chick thumb queen sheep chair"),"H":([(1.35,1.73),(2.03,2.27),(2.555,2.76),(2.98,3.21)],"thunder shop chip"),"H2":([(1.25,1.59),(2.04,2.41),(2.84,3.36)],"bath moth quiz")})
for b,(sg,ws) in SEG.items():
    for i,((s,e),w) in enumerate(zip(sg,ws.split())):
        end=min(e+.24,(sg[i+1][0]-.09) if i+1<len(sg) else len(S[b])/SR); save("w-"+w,fade(loud(S[b][int((s-.07)*SR):int(end*SR)],-15,.1),.01,.04))
def pieces(f):
    r=subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","silencedetect=noise=-38dB:d=0.18","-f","null","-"],capture_output=True,text=True).stderr; st=[float(x) for x in re.findall(r"silence_start: ([-\d.]+)",r)]; en=[float(x) for x in re.findall(r"silence_end: ([-\d.]+)",r)]; D=len(rd(f))/SR; out=[]; p=0
    for i,s in enumerate(st):
        if s-p>.06: out.append((p,s))
        p=en[i] if i<len(en) else D
    if D-p>.06: out.append((p,D))
    return out,D
for f,ns in (("P1","find first blend spell"),("P2","great well super again off win")):
    if not os.path.exists(f"b/{f}.wav"): print("no",f); continue
    x=rd(f"b/{f}.wav"); pc,D=pieces(f"b/{f}.wav"); ns=ns.split(); print(f,len(pc),"want",len(ns)+1,[(round(a,2),round(b,2)) for a,b in pc])
    if f=="P2" and len(pc)==6: pc[1:2]=[(pc[1][0],2.25-.02),(2.25+.09,pc[1][1])]   # great job / well done 黐埋咗
    if len(pc)==len(ns)+1:
        for i,(n,(s,e)) in enumerate(zip(ns,pc[1:])): save("q-"+n,fade(loud(x[int(max(0,s-.07)*SR):int(min(D,e+.18)*SR)],-15,.1),.01,.04))
fs=sorted(os.listdir(OUT)); print(len(fs),"files",sum(os.path.getsize(OUT+f) for f in fs)//1024,"KB")
