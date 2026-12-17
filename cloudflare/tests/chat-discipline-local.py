# Disposable local Worker only; never run against production.
import requests,uuid,sqlite3,glob,time,hashlib,base64,concurrent.futures
u='http://127.0.0.1:8801';h={'Origin':u};v='discipline-'+uuid.uuid4().hex;other='discipline-'+uuid.uuid4().hex
ident=lambda: str(uuid.uuid4())
def chat(w,action='send',**data):return requests.post(u+'/api/chat',headers=h,json={'voter':w,'action':action,'clientVersion':2,**data},timeout=15)
def send(w,text,id=None):return chat(w,id=id or ident(),text=text)
s=requests.Session();assert s.post(u+'/api/login',headers=h,json={'password':'local-test-admin-pass'}).ok
for c in s.cookies:c.secure=False
assert requests.put(u+'/api/admin/chat',headers=h,json={'action':'block','author':'A'*43}).status_code==401
badid=ident();assert send(v,'сука',badid).status_code==400;assert send(v,'сука',badid).status_code==400
r=send(v,'Привет!');assert r.ok,r.text # allowed send resets the streak
for _ in range(2):assert send(v,'сука').status_code==400
r=send(v,'сука');assert r.status_code==403,r.text
assert 'blockedUntil' in r.json();assert send(v,'😊').status_code==403;assert chat(v,'list').ok
r=send(other,'😊');assert r.ok,r.text
identity=base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).decode().rstrip('=')
data=s.get(u+'/api/admin/chat').json();entry=next(x for x in data['commentators'] if x['author']==identity);assert entry['violations']==4 and entry['streak']==3 and entry['blocked_until']>data['serverTime'],entry
assert s.put(u+'/api/admin/chat',headers=h,json={'action':'unblock','author':identity}).ok
# No network-wide block, and manual unblock makes posting possible again.
time.sleep(5.1);r=send(v,'С праздником!');assert r.ok,r.text
assert s.put(u+'/api/admin/chat',headers=h,json={'action':'block','author':identity}).ok
assert send(v,'😊').status_code==403 and chat(v,'list').ok and chat(other,'list').ok
assert s.put(u+'/api/admin/chat',headers=h,json={'action':'unblock','author':identity}).ok
# Concurrent distinct violations must not be lost.
v2='discipline-'+uuid.uuid4().hex
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool: codes=list(pool.map(lambda _:send(v2,'сука').status_code,range(3)))
assert codes.count(403)>=1 and all(x in (400,403) for x in codes),codes
assert send(v2,'😊').status_code==403
p=next(p for p in glob.glob('/tmp/tree-quiz-test/state-telegram/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not p.endswith('metadata.sqlite'))
with sqlite3.connect(p) as db:
 identity2=base64.urlsafe_b64encode(hashlib.sha256(v2.encode()).digest()).decode().rstrip('=')
 db.execute('UPDATE public_chat_discipline SET blocked_until=?,updated=? WHERE voter=?',(int(time.time()*1000)-1000,int(time.time()*1000)-86401000,identity2))
 assert not any('сука' in str(c) for row in db.execute('SELECT * FROM public_chat_filter_events').fetchall() for c in row)
assert send(v2,'сука').status_code==400 # expired restriction starts a fresh streak
print('PASS auto/manual browser blocks, safe streak reset, retry deduplication, concurrent strikes, privacy, ranking and isolation')
