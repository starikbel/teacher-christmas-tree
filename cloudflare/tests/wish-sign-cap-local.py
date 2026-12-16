# Run only against an isolated local Wrangler DB, never production.
import glob,sqlite3,time,uuid,requests
u='http://127.0.0.1:8792';h={'Origin':u};r=requests.post(u+'/api/coins/wallet',headers=h,json={'voter':'sign-fixture-'+uuid.uuid4().hex,'newVisitor':True});assert r.status_code==200
v='test-buyer-'+uuid.uuid4().hex;r=requests.post(u+'/api/coins/wallet',headers=h,json={'voter':v,'newVisitor':True});wallet=r.json();assert wallet['balance']==176
# Initial GET provisions the current triggers before arranging historical test events.
assert requests.get(u+'/api/festive').status_code==200
paths=[p for p in glob.glob('/tmp/tree-wish30-test/state/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not p.endswith('metadata.sqlite')];assert len(paths)==1
now=int(time.time()*1000)
with sqlite3.connect(paths[0]) as db:
 db.execute("DELETE FROM festive_events WHERE kind='wish'")
 epoch=db.execute('SELECT epoch FROM economy_meta WHERE id=1').fetchone()[0]
 for i in range(10):
  owner='test-local-wish-'+str(i);db.execute('INSERT OR REPLACE INTO coin_wallets(voter,balance) VALUES(?,?)',(owner,1000));db.execute("INSERT INTO festive_events(request_id,voter,epoch,kind,choice,cost,name,created) VALUES(?,?,?,'wish',?,50,'Тестовый гость',?)",(str(uuid.uuid4()),owner,epoch,i%6,now-(10-i)*20000))
req={'voter':v,'epoch':wallet['epoch'],'requestId':str(uuid.uuid4()),'kind':'wish','choice':0}
r=requests.post(u+'/api/festive',headers=h,json=req);assert r.status_code==409 and r.json()['balance']==176 and '10 мест' in r.json()['error'],(r.status_code,r.text)
with sqlite3.connect(paths[0]) as db:db.execute("UPDATE festive_events SET created=? WHERE request_id=(SELECT request_id FROM festive_events WHERE kind='wish' ORDER BY created LIMIT 1)",(now-301000,))
# A sign older than five minutes remains visible and still occupies its place.
wishes=[e for e in requests.get(u+'/api/festive').json()['events'] if e['kind']=='wish'];assert len(wishes)==10,len(wishes)
r=requests.post(u+'/api/festive',headers=h,json=req);assert r.status_code==409 and r.json()['balance']==176,(r.status_code,r.text)
with sqlite3.connect(paths[0]) as db:db.execute("UPDATE festive_events SET created=? WHERE request_id=(SELECT request_id FROM festive_events WHERE kind='wish' ORDER BY created LIMIT 1)",(now-1801000,))
r=requests.post(u+'/api/festive',headers=h,json=req);assert r.status_code==200 and r.json()['balance']==126,(r.status_code,r.text)
wishes=[e for e in requests.get(u+'/api/festive').json()['events'] if e['kind']=='wish'];assert len(wishes)==10,len(wishes)
print('PASS: cap 10 for 30 minutes; visible after five minutes; no debit when full; 30-minute expiry opens a slot')
