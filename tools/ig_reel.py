#!/usr/bin/env python3
"""Публикует рилс из локального mp4 (resumable upload, без хостинга).
usage: python3 -I tools/ig_reel.py video.mp4 caption.txt   -> печатает id. Токен вставляет прокси."""
import sys,os,json,time,urllib.request,urllib.parse
IG='17841438075419885'; G='https://graph.facebook.com/v21.0'
vid,capf=sys.argv[1],sys.argv[2]; cap=open(capf,encoding='utf-8').read().strip()
def post(u,d): return json.load(urllib.request.urlopen(urllib.request.Request(u,data=urllib.parse.urlencode(d).encode())))
c=post(f'{G}/{IG}/media',{'media_type':'REELS','upload_type':'resumable','share_to_feed':'true','caption':cap})['id']
data=open(vid,'rb').read()
r=urllib.request.Request(f'https://rupload.facebook.com/ig-api-upload/v21.0/{c}',data=data,
    headers={'Authorization':'OAuth proxy-injected','offset':'0','file_size':str(len(data))})
print(json.load(urllib.request.urlopen(r,timeout=600)))
for i in range(90):
    s=json.load(urllib.request.urlopen(f'{G}/{c}?fields=status_code'))['status_code']
    if s in('FINISHED','ERROR','EXPIRED'): break
    time.sleep(8)
if s!='FINISHED': sys.exit(f'container status {s}')
print('PUBLISHED',post(f'{G}/{IG}/media_publish',{'creation_id':c})['id'])
