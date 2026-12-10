#!/usr/bin/env python3
"""Пост на свитке 1080x1350. usage: parchment_post.py spec.json OUT.jpg
spec: {"tag":"НОВОСТИ WOW","title":["Строка 1","строка 2"],"body":"текст","question":"Вопрос?"}
Текст сам подбирает размер, чтобы влезть в свиток (y 250..1110)."""
import json,sys,os,textwrap
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D)
s=json.load(open(sys.argv[1])); out=sys.argv[2]
INK=(62,36,18); GOLD=(150,90,20)
TPL=s.get("template","parchment")  # parchment | scroll_elf|scroll_goblin|scroll_orc|scroll_undead|scroll_draenei|scroll_troll
if TPL.startswith("scroll_"): CX=524; TOP=330; BOTTOM=1110; MAXW=760; BG=f"{R}/templates/{TPL}.jpg"
else: CX=555; TOP=265; BOTTOM=1110; MAXW=700; BG=f"{R}/templates/parchment.webp"
def F(n,sz): return ImageFont.truetype(f"{D}/{n}",sz)
def layout(k):
    im=Image.open(BG).convert("RGB"); d=ImageDraw.Draw(im)
    def c(t,y,f,fill): d.text((CX-d.textlength(t,font=f)/2,y),t,font=f,fill=fill)
    def wrap(t,f):
        words=t.split(); lines=[]; cur=""
        for w in words:
            tr=(cur+" "+w).strip()
            if d.textlength(tr,font=f)<=MAXW: cur=tr
            else: lines.append(cur); cur=w
        if cur: lines.append(cur)
        return lines
    y=TOP
    tg=F("YesevaOne-Regular.ttf",int(44*k)); c(f"— {s.get('tag','НОВОСТИ WOW')} —",y,tg,GOLD); y+=int(95*k)
    tt=F("YesevaOne-Regular.ttf",int(66*k))
    for t in s["title"]:
        for l in wrap(t,tt): c(l,y,tt,INK); y+=int(84*k)
    d.line([(CX-225,y+18),(CX+225,y+18)],fill=GOLD,width=3); y+=int(58*k)
    bf=F("Nunito.ttf",int(44*k))
    for l in wrap(s["body"],bf): c(l,y,bf,INK); y+=int(61*k)
    if s.get("question"):
        qf=F("YesevaOne-Regular.ttf",int(42*k)); y+=int(30*k)
        for l in wrap(s["question"],qf): c(l,y,qf,GOLD); y+=int(56*k)
    return im,y
k=1.1
while True:
    im,y=layout(k)
    if y<=BOTTOM or k<0.6: break
    k-=0.04
im.save(out,quality=93); print("ok scale",round(k,2),"bottom",y)
