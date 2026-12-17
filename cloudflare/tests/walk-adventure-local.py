# Disposable local D1 only; worker must inject X-Test-Time into walk-adventure.js.
import requests,concurrent.futures,uuid,datetime
u='http://127.0.0.1:8801';v='walk-test-'+uuid.uuid4().hex;origin={'Origin':u};t=int(datetime.datetime(2026,12,15,20,55,tzinfo=datetime.timezone.utc).timestamp()*1000)
def call(a,time=t,**kw):
 r=requests.post(u+'/api/walk-adventure',headers={**origin,'X-Test-Time':str(time)},json={'voter':v,'action':a,**kw},timeout=30);return r.status_code,r.json()
wallet=requests.post(u+'/api/coins/wallet',headers=origin,json={'voter':v,'newVisitor':True});wallet.raise_for_status();initial_balance=wallet.json()['balance']
c,d=call('status');assert c==200 and d['trail']==0 and not d['rareOutfit']
assert call('treat')[0]==409
assert call('trail',step=2)[1]['trail']==0
for i in range(1,6):
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as e: result=list(e.map(lambda _:call('trail',step=i),range(8)))
 assert all(c==200 for c,x in result),result;assert call('status')[1]['trail']==i
assert call('status')[1]['completedTrails']==1
assert call('trail',step=1)[1]['trail']==5
for item in ['mitten','bell','candy']:assert call('find',kind=item)[0]==200
c,d=call('treat');assert c==200 and d['treated'] and len(d['found'])==3
assert call('status',time=t+3600*1000)[1]['trail']==0
wallet=requests.post(u+'/api/coins/wallet',headers=origin,json={'voter':v});wallet.raise_for_status();assert wallet.json()['balance']==initial_balance
r=requests.post(u+'/api/login',headers=origin,json={'password':'testpassword'});r.raise_for_status();admin={**origin,'Cookie':r.headers['Set-Cookie'].split(';')[0]};snap=requests.get(u+'/api/admin/backup',headers=admin).json();assert len(snap['walkAdventure'])>=5
r=requests.post(u+'/api/admin/restore',headers=admin,json={**snap,'walkAdventure':[]},timeout=60);assert r.ok,(r.status_code,r.text[:500]);assert call('status')[1]['trail']==5
print('PASS: no candy without find, five ordered unique trail steps under concurrency, daily boundary, finds, gift, backup, merge')
