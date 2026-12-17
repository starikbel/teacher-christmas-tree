# Run only on the isolated local Worker and disposable D1 state.
import requests,uuid,re,concurrent.futures,glob,sqlite3,time,os
from pathlib import Path
u='http://127.0.0.1:8801';h={'Origin':u,'CF-Connecting-IP':'203.0.113.75'}
def call(v,action,**kw):return requests.post(u+'/api/chat',headers=h,json={'voter':v,'clientVersion':2,'action':action,**kw},timeout=15)
v='chat-'+uuid.uuid4().hex;other='chat-'+uuid.uuid4().hex;id=str(uuid.uuid4());text='<script>alert(1)</script> С праздником!'
assert requests.post(u+'/api/chat',json={'voter':v,'action':'list'}).status_code==403
assert requests.get(u+'/api/admin/chat').status_code==401
r=call(v,'send',id=id,text=text);assert r.ok,r.text
assert call(v,'send',id=id,text=text).ok
messages=call(other,'list').json()['messages'];assert all(m['id']!=id for m in messages)
row=next(m for m in call(v,'list').json()['messages'] if m['id']==id);assert row['body']==text and row['own']==True and row['pending']==True and 'voter' not in row and 'network_key' not in row
assert call(v,'send',id=str(uuid.uuid4()),text='ещё').status_code==429
assert call(v,'send',id=str(uuid.uuid4()),text='x'*281).status_code==400
assert call(v,'send',id=str(uuid.uuid4()),text='сука').status_code==400
assert call(other,'report',id=id).status_code==404
admin=requests.Session();pw=re.search(r'^ADMIN_PASSWORD\s*=\s*["\']?([^\n"\']+)',Path('/tmp/tree-quiz-test/worker/.dev.vars').read_text(),re.M).group(1);assert admin.post(u+'/api/login',headers={'Origin':u},json={'password':pw}).ok
for cookie in admin.cookies:cookie.secure=False
r=admin.get(u+'/api/admin/chat');assert r.ok and r.json()['enabled'];assert next(m for m in r.json()['messages'] if m['id']==id)['approved']==0
assert requests.post(u+'/api/admin/chat',headers={'Origin':u},json={'id':id}).status_code==401
assert admin.post(u+'/api/admin/chat',headers={'Origin':u},json={'id':id}).ok
assert next(m for m in call(other,'list').json()['messages'] if m['id']==id)['pending']==False
assert call(v,'report',id=id).status_code==400;assert call(other,'report',id=id).ok and call(other,'report',id=id).ok
assert next(m for m in admin.get(u+'/api/admin/chat').json()['messages'] if m['id']==id)['reports']==1
emo='chat-emoji-'+uuid.uuid4().hex;emoid=str(uuid.uuid4());r=call(emo,'send',id=emoid,text='😊🎄');assert r.ok and not r.json()['pending'];assert next(m for m in call(other,'list').json()['messages'] if m['id']==emoid)['pending']==False
not_allowed='chat-emoji-'+uuid.uuid4().hex;badid=str(uuid.uuid4());r=call(not_allowed,'send',id=badid,text='😈');assert r.ok and r.json()['pending'];assert all(m['id']!=badid for m in call(other,'list').json()['messages'])
assert admin.put(u+'/api/admin/chat',headers={'Origin':u},json={'enabled':False}).ok;assert call(other,'list').status_code==503
assert admin.put(u+'/api/admin/chat',headers={'Origin':u},json={'enabled':True}).ok
assert admin.delete(u+'/api/admin/chat',headers={'Origin':u},json={'id':id}).ok
assert all(m['id']!=id for m in call(other,'list').json()['messages']);assert call(v,'send',id=id,text=text).status_code==409
# Same browser concurrent sends are rate limited atomically.
v3='chat-'+uuid.uuid4().hex
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool: results=list(pool.map(lambda _:call(v3,'send',id=str(uuid.uuid4()),text='Привет'),range(8)))
assert sum(r.ok for r in results)==1 and sum(r.status_code==429 for r in results)==7,[(r.status_code,r.text) for r in results]
# Scheduled cleanup deletes old rows even when no user opens chat.
dbfile=next(p for p in glob.glob(os.environ.get('TREE_CHAT_STATE','/tmp/tree-quiz-test/state-chat')+'/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not p.endswith('metadata.sqlite'))
with sqlite3.connect(dbfile) as db:
 db.execute('UPDATE public_chat_messages SET created=?',(int(time.time()*1000)-90000000,))
 assert db.execute("SELECT COUNT(*) FROM public_chat_messages WHERE network_key LIKE '%203.0.113.%'").fetchone()[0]==0
r=requests.get(u+'/__scheduled?cron=*/15+*+*+*+*',timeout=20);assert r.ok,(r.status_code,r.text)
with sqlite3.connect(dbfile) as db:assert db.execute('SELECT COUNT(*) FROM public_chat_messages').fetchone()[0]==0
print('PASS: pending private text, moderation, allowlisted emoji, retries, reports, authorization, disable, concurrency, retention')
