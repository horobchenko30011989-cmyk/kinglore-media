# ig_post.py POSTDIR  — publish image or carousel from POSTDIR/*.jpg with caption POSTDIR/caption.txt to @channelkinglore
# images must be pushed to the public repo first; token is injected by the proxy (never printed)
import sys,os,json,time,glob,urllib.request,urllib.parse
IG='17841438075419885'; G='https://graph.facebook.com/v21.0'
RAW='https://raw.githubusercontent.com/horobchenko30011989-cmyk/kinglore-media/main/'
def call(path,data=None,method='POST'):
    url=f'{G}/{path}'; body=urllib.parse.urlencode(data).encode() if data else None
    if method=='GET' and data: url+='?'+urllib.parse.urlencode(data); body=None
    try: return json.load(urllib.request.urlopen(urllib.request.Request(url,data=body,method=method)))
    except urllib.error.HTTPError as e: return json.loads(e.read() or b'{}')
d=sys.argv[1].rstrip('/'); name=os.path.basename(d)
imgs=sorted(glob.glob(d+'/*.jpg')); cap=open(d+'/caption.txt').read().strip()
urls=[RAW+name+'/'+os.path.basename(p) for p in imgs]
for u in urls:
    if urllib.request.urlopen(urllib.request.Request(u,method='HEAD')).status!=200: sys.exit('not public: '+u)
if len(urls)==1: c=call(f'{IG}/media',{'image_url':urls[0],'caption':cap})
else:
    kids=[]
    for u in urls:
        r=call(f'{IG}/media',{'image_url':u,'is_carousel_item':'true'})
        if 'id' not in r: sys.exit(f'item error {r}')
        kids.append(r['id'])
    c=call(f'{IG}/media',{'media_type':'CAROUSEL','children':','.join(kids),'caption':cap})
if 'id' not in c: sys.exit(f'container error {c}')
for _ in range(30):
    s=call(c['id'],{'fields':'status_code'},'GET').get('status_code')
    if s=='FINISHED': break
    if s=='ERROR': sys.exit('processing error')
    time.sleep(4)
p=call(f'{IG}/media_publish',{'creation_id':c['id']})
if 'id' not in p: sys.exit(f'publish error {p}')
open(d+'/published.txt','w').write(p['id']+'\n'); print('PUBLISHED',p['id'])
