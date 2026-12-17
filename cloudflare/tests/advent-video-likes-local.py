# Only run against an isolated local Worker/state, never production.
import concurrent.futures,re,requests,uuid
from pathlib import Path
u='http://127.0.0.1:8801';h={'Origin':u};s=requests.Session();password=re.search(r'^ADMIN_PASSWORD\s*=\s*["\']?([^\n"\']+)',Path('/tmp/tree-quiz-test/worker/.dev.vars').read_text(),re.M).group(1)
r=s.post(u+'/api/login',headers=h,json={'password':password});assert r.ok
for cookie in s.cookies:cookie.secure=False
video=b'\x1a\x45\xdf\xa3fake-local-video';upload=lambda:s.post(u+'/api/admin/advent/day/1/media',headers=h,files={'file':('test.webm',video,'video/webm')},timeout=20)
assert upload().ok
v='likes-'+uuid.uuid4().hex;v2='likes-'+uuid.uuid4().hex
url=u+'/api/advent/day/1/likes'
def op(v,action,liked=None):
 b={'voter':v,'action':action};
 if liked is not None:b['liked']=liked
 return requests.post(url,headers=h,json=b,timeout=20)
assert op(v,'status').json()=={'count':0,'liked':False}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:responses=list(pool.map(lambda _:op(v,'set',True),range(8)))
assert all(r.ok for r in responses);assert op(v,'status').json()=={'count':1,'liked':True}
assert op(v2,'set',True).json()=={'count':2,'liked':True};assert op(v,'set',False).json()=={'count':1,'liked':False};assert op(v,'set',False).json()=={'count':1,'liked':False}
assert requests.post(u+'/api/advent/day/31/likes',headers=h,json={'voter':v,'action':'set','liked':True}).status_code==404
backup=s.get(u+'/api/admin/backup',timeout=30);assert backup.ok;data=backup.json();assert len([x for x in data['adventVideoLikes'] if x['day']==1])==1
assert op(v2,'set',False).ok;restore=s.post(u+'/api/admin/restore',headers=h,json=data,timeout=60);assert restore.ok,(restore.status_code,restore.text[:300]);assert op(v2,'status').json()=={'count':1,'liked':True}
assert upload().ok;assert op(v2,'status').json()=={'count':0,'liked':False}
assert s.delete(u+'/api/admin/advent/day/1/media',headers=h).ok;assert op(v2,'status').status_code==404
print('PASS: per-browser likes, idempotency, concurrency, locked day, backup/restore, media replacement/deletion')
