# Integration test against an isolated local Worker and throwaway D1 state only.
import concurrent.futures,glob,sqlite3,uuid,requests
u='http://127.0.0.1:8801';dbfile=next(p for p in glob.glob('/tmp/tree-quiz-test/state-vote-network/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not p.endswith('metadata.sqlite'))
ip='203.0.113.31';h={'Origin':u,'CF-Connecting-IP':ip};tid=requests.get(u+'/api/teachers').json()[0]['id']
def wallet():
 v='vn-test-'+uuid.uuid4().hex;r=requests.post(u+'/api/coins/wallet',headers=h,json={'voter':v,'newVisitor':True},timeout=20);r.raise_for_status();return v,r.json()['epoch']
def vote(pair,request_id=None,headers=h):
 v,epoch=pair;rid=request_id or str(uuid.uuid4());r=requests.post(u+f'/api/vote/{tid}',headers=headers,json={'voter':v,'epoch':epoch,'requestId':rid},timeout=20);return r,rid
pairs=[wallet() for _ in range(12)]
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool: results=list(pool.map(vote,pairs))
ok=[(pair,r,rid) for pair,(r,rid) in zip(pairs,results) if r.status_code==200];blocked=[(pair,r) for pair,(r,rid) in zip(pairs,results) if r.status_code==429]
assert len(ok)==8 and len(blocked)==4,[(r.status_code,r.text) for r,_ in results]
retry,_=vote(ok[0][0],ok[0][2]);assert retry.status_code==200
v,epoch=blocked[0][0];balance=requests.post(u+'/api/coins/wallet',headers=h,json={'voter':v}).json()['balance'];assert balance==176
h2={'Origin':u,'CF-Connecting-IP':'203.0.113.32'};r,_=vote(blocked[0][0],headers=h2);assert r.status_code==200
# Age the existing test network rows, then count up to the daily cap without sleeps.
for batch in (*([8]*11),4):
 with sqlite3.connect(dbfile) as db:db.execute('UPDATE vote_network_guard SET created=created-20000 WHERE teacher_id=?',(tid,))
 for _ in range(batch):
  r,_=vote(wallet());assert r.ok,(r.status_code,r.text)
with sqlite3.connect(dbfile) as db:db.execute('UPDATE vote_network_guard SET created=created-20000 WHERE teacher_id=?',(tid,))
extra=wallet();r,_=vote(extra);assert r.status_code==429 and 'завтра' in r.json()['error'];assert requests.post(u+'/api/coins/wallet',headers=h,json={'voter':extra[0]}).json()['balance']==176
with sqlite3.connect(dbfile) as db:
 assert db.execute("SELECT COUNT(*) FROM vote_network_guard WHERE network_key LIKE '%203.0.113%'").fetchone()[0]==0
print('PASS: 8/10s atomic burst limit, 100/day, separate networks, idempotent retry, no debit on block, hashed IP')
