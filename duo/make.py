#!/usr/bin/env python3
"""Ролик «Эльф и Гоблин». usage: make.py N  (номер сценария из scripts.json, с 1)
Голоса ElevenLabs v3 -> диалог -> анимация (рты/моргание по маскам, на свитке эльфа
живое число подписчиков) -> музыка -> out/duo_NN.mp4 + out/duo_NN_caption.txt"""
import json,sys,os,subprocess,urllib.request,math,random,wave
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D)
sys.path.insert(0,D); from subs_fill import fill,count
ARG=sys.argv[1]
if ARG.endswith(".json"):   # свой сценарий: {"name":..,"lines":[["Э","текст"],["Г","текст"]],"id":"news_2026-12-13"}
    J=json.load(open(ARG)); name,lines=J["name"],J["lines"]; TAGID=J["id"]; N=abs(hash(TAGID))%1000
else:
    N=int(ARG); name,lines=json.load(open(f"{D}/scripts.json"))[N-1]; TAGID=f"{N:02d}"
OUT=f"{D}/out/{TAGID}"; os.makedirs(OUT,exist_ok=True)
SUBS=count()
VO={"Э":"cjVigY5qzO86Huf0OWal","Г":"mgZYFBDKPJGhiZEAcf4X"}
TAG={"Э":"","Г":"[sarcastically] "}
import hashlib,shutil
CACHE=f"{D}/cache"; os.makedirs(CACHE,exist_ok=True)
def tts(v,text,out):
    # кеш по (голос, модель, текст, настройки): тот же текст не озвучивается дважды; изменённый текст — всегда заново
    b={"text":text,"model_id":"eleven_v3","voice_settings":{"stability":0.5}}
    key=hashlib.sha1(json.dumps([v,b],ensure_ascii=False,sort_keys=True).encode()).hexdigest()[:16]
    c=f"{CACHE}/{key}.mp3"
    if not os.path.exists(c):
        r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128",
            data=json.dumps(b).encode(),headers={"xi-api-key":"proxy-injected","Content-Type":"application/json"})
        data=urllib.request.urlopen(r,timeout=120).read()
        if len(data)<2000: raise SystemExit(f"TTS: пустой ответ для «{text[:30]}»")
        open(c,"wb").write(data)
        with open(f"{CACHE}/log.csv","a") as lg: lg.write(f"{key},{v},{len(text)},{text[:40].replace(',',' ')}\n")
    shutil.copy(c,out)
SR=44100; parts=[np.zeros(int(SR*0.3),np.float32)]; t=0.3; segs=[]
for i,(sp,tx) in enumerate(lines):
    tx=fill(tx,SUBS); f=f"{OUT}/l{i:02d}.mp3"; tts(VO[sp],TAG[sp]+tx,f)
    raw=subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.float32); idx=np.where(np.abs(a)>0.01)[0]; a=a[max(0,idx[0]-800):idx[-1]+3000]
    segs.append(("E" if sp=="Э" else "G",t)); parts.append(a); t+=len(a)/SR
    gap=0.7 if i==len(lines)-2 else 0.22; parts.append(np.zeros(int(SR*gap),np.float32)); t+=gap
parts.append(np.zeros(SR,np.float32)); x=np.concatenate(parts)
w=wave.open(f"{OUT}/dialog.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
# ---- video
FPS=30; W,H=1080,1350; FR=f"{D}/frames/"
def L(n): return cv2.imread(FR+n).astype(np.float32)
def M(n): return (cv2.imread(FR+n,0).astype(np.float32)/255)[...,None]
FT=f"{R}/tools/YesevaOne-Regular.ttf"
Lz=Image.new("L",(W,H),0); d=ImageDraw.Draw(Lz); f=ImageFont.truetype(FT,430 if SUBS<100 else 300 if SUBS<1000 else 220)
s=str(SUBS); tw=d.textlength(s,font=f); d.text((750-tw/2,380 if SUBS<100 else 450),s,font=f,fill=255)
A=np.asarray(Lz.rotate(-1.2,center=(750,650),resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32)[...,None]/255*0.97
ink=np.array([25,45,75],np.float32)
def scroll(img): return img*(1-A)+(img*0.12+ink*0.88)*A
C={"G":dict(b=L("a_g0.png"),t=L("a_g1.png"),k=L("a_g2.png"),mm=M("m_g_mouth.png"),me=M("m_g_eye.png"),piv=(540,560)),
   "E":dict(b=scroll(L("a_e0.png")),t=scroll(L("a_e1.png")),k=scroll(L("a_e2.png")),mm=M("m_e_mouth.png"),me=M("m_e_eye.png"),piv=(350,420))}
cover=L("cover.png")
raw=subprocess.run(f'ffmpeg -v error -i {OUT}/dialog.wav -ac 1 -ar 16000 -af "highpass=f=250,lowpass=f=3500" -f s16le -',shell=True,capture_output=True).stdout
a=np.frombuffer(raw,np.int16).astype(np.float32)/32768; hop=16000//FPS; n=len(a)//hop
db=np.array([20*np.log10(np.sqrt((a[i*hop:(i+1)*hop]**2).mean())+1e-6) for i in range(n)])
o=np.clip((db+40)/18,0,1); sm=np.zeros_like(o)
for i in range(n): sm[i]=max(o[i],sm[i-1]*0.5) if i else o[i]
sm=np.convolve(sm,[0.25,0.5,0.25],"same"); sm=sm*sm*(3-2*sm)
NF=n+int(1.6*FPS); random.seed(N); bl={"G":[],"E":[]}
for c in bl:
    tt=1.0
    while tt<NF/FPS: bl[c].append(tt); tt+=random.uniform(2.2,4.2)
def blink(c,tt):
    for b in bl[c]:
        if 0<=tt-b<0.18: return math.sin((tt-b)/0.18*math.pi)
    return 0.0
def cur(tt):
    c,st="E",0
    for sp,t0 in segs:
        if tt>=t0-0.05: c,st=sp,t0
    return c,st
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p {OUT}/vid.mp4",shell=True,stdin=subprocess.PIPE)
for k in range(NF):
    tt=k/FPS
    if k>=n:
        fr=cover; Mx=cv2.getRotationMatrix2D((W/2,H/2),0,1+0.04*(k-n)/(NF-n))
    else:
        c,st=cur(tt); q=C[c]; ov=sm[k]
        fr=q["b"]*(1-q["mm"]*ov)+q["t"]*(q["mm"]*ov)
        b=blink(c,tt)
        if b>0: fr=fr*(1-q["me"]*b)+q["k"]*(q["me"]*b)
        Mx=cv2.getRotationMatrix2D(q["piv"],0.35*math.sin(tt*0.8),1.03+0.012*(tt-st)); Mx[0,2]+=4*math.sin(tt*0.55); Mx[1,2]+=3*math.sin(tt*0.7)
    fr=cv2.warpAffine(fr,Mx,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
DUR=NF/FPS; final=f"{D}/out/duo_{TAGID}.mp4"
MIX=f"[1]apad[v];[2]volume=0.14,afade=t=in:d=0.5,afade=t=out:st={DUR-1.5:.2f}:d=1.5[m];[v][m]amix=inputs=2:duration=first:normalize=0"
# двухпроходная нормализация: однопроходный loudnorm давал ~-15.8 LUFS вместо -14 (qc.py, 11.12)
_m=subprocess.run(["ffmpeg","-hide_banner","-i",f"{OUT}/dialog.wav","-i",f"{OUT}/dialog.wav","-i",f"{D}/music.mp3","-filter_complex",
 MIX+",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[a]","-map","[a]","-t",f"{DUR:.2f}","-f","null","-"],capture_output=True,text=True).stderr
_j=json.loads(_m[_m.rindex("{"):_m.rindex("}")+1])
LN=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={_j['input_i']}:measured_TP={_j['input_tp']}:measured_LRA={_j['input_lra']}:measured_thresh={_j['input_thresh']}:offset={_j['target_offset']}:linear=true"
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{OUT}/vid.mp4","-i",f"{OUT}/dialog.wav","-i",f"{D}/music.mp3","-filter_complex",
 MIX+","+LN+"[a]",
 "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-t",f"{DUR:.2f}",final],check=True)
print("OK",final,round(DUR,1),"subs",SUBS,"|",name)
