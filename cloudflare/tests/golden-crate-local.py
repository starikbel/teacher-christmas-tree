# Requires the isolated local test worker with its clock fixed to 20:00 Minsk.
import concurrent.futures,glob,sqlite3,uuid,requests
u='http://127.0.0.1:8796';h={'Origin':u}
def post(path,d):
 r=requests.post(u+path,json=d,headers=h,timeout=20);return r.status_code,r.json()
def wallet():
 v='gold-test-'+uuid.uuid4().hex;c,w=post('/api/coins/wallet',{'voter':v,'newVisitor':True});assert c==200;return v,w
v,w=wallet();post('/api/golden-crate',{'voter':v,'action':'status'})
paths=[p for p in glob.glob('/tmp/tree-golden-test/state/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not p.endswith('metadata.sqlite')];assert len(paths)==1
with sqlite3.connect(paths[0]) as db:
 db.execute('DELETE FROM festive_events');db.execute('DELETE FROM festive_wish_choices');db.execute('DELETE FROM tree_light_events');db.execute('UPDATE scene_light_state SET dark=0 WHERE id=1');db.execute('UPDATE scene_light_deadline SET expires=0 WHERE id=1')
req={'voter':v,'action':'claim','epoch':w['epoch'],'requestId':str(uuid.uuid4()),'bonus':'wish'}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:results=list(ex.map(lambda _:post('/api/golden-crate',req),range(6)))
assert all(code==200 for code,_ in results),results
assert len({(d['claim']['request_id'],d['claim']['kind'],d['claim']['value'],d['balance']) for _,d in results})==1,results
r=results[0][1];expected=176+(r['claim']['value'] if r['claim']['kind']=='coins' else 0);assert r['balance']==expected
code,d=post('/api/golden-crate',{**req,'requestId':str(uuid.uuid4()),'bonus':'snow'});assert code==200 and d['claim']['request_id']==req['requestId'] and d['balance']==expected
paths=[p for p in glob.glob('/tmp/tree-golden-test/state/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not p.endswith('metadata.sqlite')];assert len(paths)==1
# Parallel distinct request IDs cannot mint another daily reward or bonus.
vx,wx=wallet();calls=[{'voter':vx,'action':'claim','epoch':wx['epoch'],'requestId':str(uuid.uuid4()),'bonus':'snow' if i%2 else 'wish'} for i in range(8)]
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: parallel=list(ex.map(lambda x:post('/api/golden-crate',x),calls))
assert all(code==200 for code,_ in parallel),parallel
assert len({(d['claim']['request_id'],d['claim']['kind'],d['claim']['value'],d['balance']) for _,d in parallel})==1,parallel
# Grant one of each token in this disposable D1; test each existing event path.
with sqlite3.connect(paths[0]) as db:
 owner=db.execute('SELECT voter FROM golden_claims WHERE request_id=?',(req['requestId'],)).fetchone()[0]
 for kind in ['wish','snow','treat','tree_light','dark']:db.execute('INSERT INTO golden_tokens(voter,kind,amount) VALUES(?,?,1) ON CONFLICT(voter,kind) DO UPDATE SET amount=1',(owner,kind))
for kind in ['wish','snow','treat','tree_light','dark']:
 use={'voter':v,'action':'use','epoch':w['epoch'],'requestId':str(uuid.uuid4()),'kind':kind,'choice':6 if kind=='wish' else 0}
 code,d=post('/api/golden-crate',use);assert code==200,(kind,code,d);assert d['balance']==expected,(kind,d);assert not any(x['kind']==kind for x in d['tokens']);code,d2=post('/api/golden-crate',use);assert code==200 and d2['balance']==expected,(kind,code,d2)
 code,d3=post('/api/golden-crate',{**use,'requestId':str(uuid.uuid4())});assert code==409,(kind,code,d3)
# Restore must preserve inventories and not rerun award triggers.
r=requests.post(u+'/api/login',headers=h,json={'password':'testpassword'});ah={**h,'Cookie':r.headers['Set-Cookie'].split(';')[0]};r=requests.get(u+'/api/admin/backup',headers=ah);assert r.status_code==200;backup=r.json();assert backup['goldenClaims'] and 'goldenUses' in backup
r=requests.post(u+'/api/admin/restore',headers=ah,json=backup,timeout=30);assert r.status_code==200,(r.status_code,r.text[:500]);code,d=post('/api/golden-crate',{'voter':v,'action':'status'});assert code==200 and d['balance']==expected and d['claim']['request_id']==req['requestId'] and d['tokens']==[],d
print('PASS: concurrent daily claim, exactly-once awards, all five tokens, no coin debit, retries and backup/restore')
# Historical local-only inserts exercise all rare types and duplicate conversion.
v2,w2=wallet();v2hash=None
with sqlite3.connect(paths[0]) as db:
 import hashlib,base64
 v2hash=base64.urlsafe_b64encode(hashlib.sha256(v2.encode()).digest()).decode().rstrip('=');epoch=w2['epoch']
 for i,day in enumerate([36,37,38,36]):
  created=1797181200000+i*86400000 # 20:00 Minsk on consecutive days
  from datetime import datetime,timezone,timedelta
  date=(datetime.fromtimestamp(created/1000,timezone.utc)+timedelta(hours=3)).date().isoformat()
  db.execute("INSERT INTO golden_claims(request_id,voter,day,epoch,created,kind,value,bonus) VALUES(?,?,?,?,?,'souvenir',?,'wish')",(str(uuid.uuid4()),v2hash,date,epoch,created,day))
 awards=db.execute('SELECT day FROM golden_souvenirs WHERE voter=? ORDER BY day',(v2hash,)).fetchall();assert awards==[(36,),(37,),(38,)],awards
 assert db.execute('SELECT balance FROM coin_wallets WHERE voter=?',(v2hash,)).fetchone()[0]==186
 assert db.execute("SELECT amount FROM golden_tokens WHERE voter=? AND kind='wish'",(v2hash,)).fetchone()[0]==4
# At capacity an attempted free wish must roll back completely and retain its token.
v3,w3=wallet();v3hash=base64.urlsafe_b64encode(hashlib.sha256(v3.encode()).digest()).decode().rstrip('=');now=1797440400000
with sqlite3.connect(paths[0]) as db:
 db.execute("DELETE FROM festive_events WHERE kind='wish'")
 db.execute("INSERT INTO golden_tokens(voter,kind,amount) VALUES(?,'wish',1)",(v3hash,))
 for i in range(10):
  o=base64.urlsafe_b64encode(hashlib.sha256(('fixture-golden-'+str(i)).encode()).digest()).decode().rstrip('=');db.execute('INSERT OR REPLACE INTO coin_wallets(voter,balance) VALUES(?,1000)',(o,));db.execute("INSERT INTO festive_events(request_id,voter,epoch,kind,choice,cost,name,created) VALUES(?,?,?,'wish',0,50,'Тест',?)",(str(uuid.uuid4()),o,w3['epoch'],now-(10-i)*20000))
use={'voter':v3,'action':'use','epoch':w3['epoch'],'requestId':str(uuid.uuid4()),'kind':'wish','choice':0};code,d=post('/api/golden-crate',use);assert code==409 and d['balance']==176 and any(x['kind']=='wish' and x['amount']==1 for x in d['tokens']),(code,d)
print('PASS: rare souvenir ownership, duplicate converts to 10, full signs preserve token and wallet')
# A backup with rare souvenirs and unused tokens restores without minting twice.
r=requests.get(u+'/api/admin/backup',headers=ah);assert r.status_code==200;backup=r.json();before=post('/api/golden-crate',{'voter':v2,'action':'status'})[1];assert len(before['souvenirs'])==3 and before['tokens']
with sqlite3.connect(paths[0]) as db:db.execute('DELETE FROM golden_souvenirs WHERE voter=?',(v2hash,));db.execute('DELETE FROM golden_tokens WHERE voter=?',(v2hash,))
r=requests.post(u+'/api/admin/restore',headers=ah,json=backup,timeout=30);assert r.status_code==200,(r.status_code,r.text[:400]);after=post('/api/golden-crate',{'voter':v2,'action':'status'})[1];assert after['souvenirs']==before['souvenirs'] and after['tokens']==before['tokens'] and after['balance']==before['balance'],(before,after)
code,placed=post('/api/advent/decor',{'voter':v2,'action':'put','item':{'day':36,'surface':'ground','x':1,'y':.18,'z':1}});assert code==200,(code,placed)
print('PASS: backed-up rare souvenirs and unused tokens restored without duplicated balance; placement authorized')
