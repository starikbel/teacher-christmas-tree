import requests,uuid,datetime,glob,sqlite3,concurrent.futures
u='http://127.0.0.1:8801';base={'Origin':u};v='daily-vote-'+uuid.uuid4().hex
r=requests.post(u+'/api/coins/wallet',headers=base,json={'voter':v,'newVisitor':True});r.raise_for_status();epoch=r.json()['epoch'];assert r.json()['balance']==176
p=[p for p in glob.glob('/tmp/tree-quiz-test/state-daily-votes/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not p.endswith('metadata.sqlite')][0]
with sqlite3.connect(p) as d:d.execute("INSERT OR IGNORE INTO teachers(id,name,subject,votes,images,position) VALUES(1,'Тест','','0','',1)");d.execute("INSERT OR IGNORE INTO teachers(id,name,subject,votes,images,position) VALUES(2,'Тест 2','','0','',2)")
t=lambda h,m:int(datetime.datetime(2026,12,16,h,m,tzinfo=datetime.timezone.utc).timestamp()*1000)
def vote(id,time,reqid=None):
 r=requests.post(u+'/api/vote/'+str(id),json={'voter':v,'epoch':epoch,'requestId':reqid or str(uuid.uuid4())},headers={**base,'X-Test-Time':str(time)},timeout=30);return r.status_code,r.json()
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as e:results=list(e.map(lambda _:vote(1,t(20,59)),range(16)))
assert sum(c==200 for c,d in results)==1,results
assert sum(c==409 for c,d in results)==15,results
assert vote(2,t(20,59))[0]==200
rid=str(uuid.uuid4());c,x=vote(1,t(21,0),rid);assert c==200,(c,x);c,retry=vote(1,t(21,0),rid);assert c==200 and retry['balance']==x['balance'];assert x['balance']==167,x
c,denied=vote(1,t(21,1));assert c==409 and denied['balance']==167,(c,denied)
with sqlite3.connect(p) as d:assert d.execute('SELECT votes FROM teachers WHERE id=1').fetchone()[0]==2;assert d.execute('SELECT count(*) FROM vote_daily').fetchone()[0]==3
r=requests.post(u+'/api/login',headers=base,json={'password':'testpassword'});r.raise_for_status();admin={**base,'Cookie':r.headers['Set-Cookie'].split(';')[0]};r=requests.get(u+'/api/admin/backup',headers=admin,timeout=30);r.raise_for_status();snap=r.json();assert len(snap['voteDaily'])==3
r=requests.post(u+'/api/admin/restore',headers=admin,json={**snap,'voteDaily':[]},timeout=60);assert r.ok,(r.status_code,r.text[:500]);r=requests.post(u+'/api/coins/wallet',headers=base,json={'voter':v});epoch=r.json()['epoch'];assert vote(1,t(21,1))[0]==409
print('PASS: Minsk midnight, distinct participants, same-day concurrency, atomic balances, identical retry, ranking and restore')
