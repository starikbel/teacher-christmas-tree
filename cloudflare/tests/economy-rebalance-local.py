# Run only on isolated local Wrangler D1. Never point at production.
import concurrent.futures,glob,uuid,requests,sqlite3,time,hashlib,base64
u='http://127.0.0.1:8798';h={'Origin':u}
def post(path,b):
 r=requests.post(u+path,json=b,headers=h,timeout=20);return r.status_code,r.json()
def wallet():
 v='policy-test-'+uuid.uuid4().hex;c,d=post('/api/coins/wallet',{'voter':v,'newVisitor':True});assert c==200,(c,d);return v,d
def vhash(v):return base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).decode().rstrip('=')
paths=[x for x in glob.glob('/tmp/tree-econ-test/state/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not x.endswith('metadata.sqlite')];assert len(paths)==1
v,w=wallet();assert w['balance']==176 and w['chestRemaining']==20 and w['fallingRemaining']==3
# Twenty parallel distinct attempts at most; all retries of a committed ID are free.
reqs=[{'voter':v,'epoch':w['epoch'],'choice':i%2,'requestId':str(uuid.uuid4())} for i in range(25)]
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex: results=list(ex.map(lambda d:post('/api/coins/chests',d),reqs))
assert sum(code==200 for code,_ in results)==20,results
assert sum(code==409 for code,_ in results)==5,results
chosen=next(i for i,x in enumerate(results) if x[0]==200);code,again=post('/api/coins/chests',reqs[chosen]);assert code==200 and again['reward']==results[chosen][1]['reward'] and again['chestRemaining']==0
before=post('/api/coins/wallet',{'voter':v})[1];assert before['chestRemaining']==0
# All five token types remain truly free at new prices; paid prices use one voter each.
with sqlite3.connect(paths[0]) as db:db.execute('DELETE FROM festive_events');db.execute('DELETE FROM festive_wish_choices');db.execute('DELETE FROM tree_light_events');db.execute('UPDATE scene_light_state SET dark=0 WHERE id=1')
for kind,cost in [('wish',30),('treat',20),('snow',90)]:
 who,w2=wallet();c,d=post('/api/festive',{'voter':who,'epoch':w2['epoch'],'requestId':str(uuid.uuid4()),'kind':kind,'choice':0});assert c==200 and d['balance']==176-cost,(kind,c,d)
for endpoint,cost in [('/api/tree-lights/activate',80),('/api/scene-light/darken',60)]:
 who,w2=wallet();c,d=post(endpoint,{'voter':who,'epoch':w2['epoch'],'requestId':str(uuid.uuid4())});assert c==200 and d['balance']==176-cost,(endpoint,c,d)
with sqlite3.connect(paths[0]) as db:db.execute('DELETE FROM festive_events');db.execute('DELETE FROM festive_wish_choices');db.execute('DELETE FROM tree_light_events');db.execute('UPDATE scene_light_state SET dark=0 WHERE id=1')
who,w2=wallet();post('/api/golden-crate',{'voter':who,'action':'status'})
with sqlite3.connect(paths[0]) as db:
 for kind in ['wish','snow','treat','tree_light','dark']:db.execute('INSERT INTO golden_tokens(voter,kind,amount) VALUES(?,?,1)',(vhash(who),kind))
for kind in ['wish','snow','treat','tree_light','dark']:
 b={'voter':who,'action':'use','epoch':w2['epoch'],'kind':kind,'choice':0,'requestId':str(uuid.uuid4())};c,d=post('/api/golden-crate',b);assert c==200 and d['balance']==176,(kind,c,d);assert post('/api/golden-crate',b)[1]['balance']==176
# Server—not the client—tracks mine hits and ignores a forged finish score.
m,wm=wallet();assert post('/api/coins/miner/start',{'voter':m,'epoch':wm['epoch']})[0]==409
c,run=post('/api/coins/miner/start',{'voter':m,'epoch':wm['epoch'],'protocol':2});assert c==200,(c,run);rid=run['id'];token=run['target']['token'];time.sleep(.11)
c,hit=post('/api/coins/miner/hit',{'voter':m,'id':rid,'token':token,'action':'hit','slot':run['target']['coin']});assert c==200 and hit['score']==1,(c,hit)
assert post('/api/coins/miner/hit',{'voter':m,'id':rid,'token':token,'action':'hit','slot':run['target']['coin']})[0]==409
with sqlite3.connect(paths[0]) as db:db.execute('UPDATE coin_miner_rounds SET started=started-20000 WHERE id=?',(rid,))
c,end=post('/api/coins/miner/finish',{'voter':m,'id':rid,'clicks':100});assert c==200 and end['earned']==0 and end['balance']==176,(c,end)
assert post('/api/coins/miner/finish',{'voter':m,'id':rid})[1]['earned']==0
# Stored caps survive restore and cannot be reduced by a stale snapshot.
r=requests.post(u+'/api/login',json={'password':'testpassword'},headers=h);ah={**h,'Cookie':r.headers['Set-Cookie'].split(';')[0]};backup=requests.get(u+'/api/admin/backup',headers=ah).json();assert any(x['voter']==vhash(v) and x['plays']==20 for x in backup['chestDaily']);stale={**backup,'chestDaily':[],'fallingDaily':[]}
r=requests.post(u+'/api/admin/restore',json=stale,headers=ah,timeout=30);assert r.status_code==200,(r.status_code,r.text[:300]);after=post('/api/coins/wallet',{'voter':v})[1];assert after['balance']==before['balance'] and after['chestRemaining']==0,(before,after)
print('PASS: 20 concurrent reward attempts, retry, preserved balances, 5 revised prices and free token paths, server-validated mine, safe backup/restore')
# Falling prizes: exact 30-coin credit, 3/day, and receipt retry outside the window.
f,wf=wallet();fh=vhash(f);now=int(time.time()*1000);rounds=[int(now//60000)-10000-(uuid.uuid4().int%10000000) for _ in range(4)];ids=[str(uuid.uuid4()) for _ in rounds]
with sqlite3.connect(paths[0]) as db:
 for n in range(3):db.execute('INSERT INTO coin_falling_prizes(round_id,request_id,voter,epoch,claimed) VALUES(?,?,?,?,?)',(rounds[n],ids[n],fh,wf['epoch'],now))
 try:db.execute('INSERT INTO coin_falling_prizes(round_id,request_id,voter,epoch,claimed) VALUES(?,?,?,?,?)',(rounds[3],ids[3],fh,wf['epoch'],now));raise AssertionError('Fourth falling reward accepted')
 except sqlite3.IntegrityError as e:assert 'FALLING_DAILY_LIMIT' in str(e)
 db.commit()
state=post('/api/coins/wallet',{'voter':f})[1];assert state['balance']==266 and state['fallingRemaining']==0,state
c,receipt=post('/api/coins/falling-snow',{'voter':f,'epoch':wf['epoch'],'round':rounds[2],'requestId':ids[2]});assert c==200 and receipt['earned']==30 and receipt['balance']==266,(c,receipt)
# Policy default guest gift is 40; admin custom values are not overwritten on another initialization.
g,wg=wallet();c,data=post('/api/guest-gifts/list',{'voter':g});assert c==200 and data['price']==40,(c,data)
print('PASS: falling three per day, 30 coins per reward, retry without duplication, guest gift default')
