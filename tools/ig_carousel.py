# ig_carousel.py spec.json outdir — 1080x1350 slides: blurred bg, sharp 16:9 image, big title + text
import json,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
W,H=1080,1350
F=next((d for d in [os.environ.get('KL_FONTS',''),os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts')+'/',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','docs','fonts')+'/','/home/user/kinglore-media/docs/fonts/','/home/user/king-lore-shorts/build/fonts/'] if d and os.path.exists(os.path.join(d,'Nunito.ttf'))),'/home/user/king-lore-shorts/build/fonts/')
TITLE=F+'YesevaOne-Regular.ttf'; BODY=F+'Nunito.ttf'
GOLD=(240,200,110); WHITE=(245,240,230)
def fit(d,t,font,sz,maxw):
    while d.textlength(t,font=ImageFont.truetype(font,sz))>maxw and sz>20: sz-=2
    return ImageFont.truetype(font,sz)
def wrap(d,t,f,maxw):
    out=[];line=''
    for w in t.split():
        if d.textlength((line+' '+w).strip(),font=f)<=maxw: line=(line+' '+w).strip()
        else: out.append(line); line=w
    return out+[line]
def shadow_text(im,xy,t,f,fill,anchor='mm'):
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text(xy,t,font=f,fill=(0,0,0,230),anchor=anchor)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); ImageDraw.Draw(im).text(xy,t,font=f,fill=fill,anchor=anchor)
spec=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
for i,s in enumerate(spec,1):
    src=Image.open(s['img']).convert('RGB'); sw,sh=src.size
    bg=src.resize((int(sw*H/sh),H)); x=(bg.width-W)//2; bg=bg.crop((x,0,x+W,H)).filter(ImageFilter.GaussianBlur(28))
    bg=ImageEnhance.Brightness(bg).enhance(0.38).convert('RGBA')
    fw=W-60; fh=int(fw*sh/sw); fg=src.resize((fw,fh)); y0=s.get('y',300)
    fr=Image.new('RGBA',(fw+8,fh+8),GOLD+(255,)); bg.alpha_composite(fr,(26,y0-4)); bg.paste(fg,(30,y0))
    d=ImageDraw.Draw(bg)
    if s.get('top'): f=fit(d,s['top'],TITLE,s.get('topsz',110),W-80); shadow_text(bg,(W//2,y0//2+10),s['top'],f,GOLD)
    y=y0+fh+90
    if s.get('title'): f=fit(d,s['title'],TITLE,88,W-80); shadow_text(bg,(W//2,y),s['title'],f,WHITE); y+=110
    if s.get('text'):
        f=ImageFont.truetype(BODY,50)
        for ln in wrap(d,s['text'],f,W-120): shadow_text(bg,(W//2,y),ln,f,(225,220,205)); y+=66
    if s.get('foot'): f=ImageFont.truetype(BODY,36); shadow_text(bg,(W//2,H-60),s['foot'],f,GOLD)
    bg.convert('RGB').save(f'{out}/{i:02d}.jpg',quality=92)
print('slides',len(spec))
