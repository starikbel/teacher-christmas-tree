import requests,uuid,concurrent.futures
u='http://127.0.0.1:8790';h={'Origin':u,'Content-Type':'application/json'}
def post(path,d):
 r=requests.post(u+path,json=d,headers=h,timeout=20);return r.status_code,r.json()
def wallet():
 v='festive-test-'+uuid.uuid4().hex;status,d=post('/api/coins/wallet',{'voter':v,'newVisitor':True});assert status==200,(status,d);return v,d
v,w=wallet();assert w['balance']==176
req={'voter':v,'epoch':w['epoch'],'kind':'snow','choice':0,'requestId':str(uuid.uuid4())}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex: duplicate=list(ex.map(lambda _:post('/api/festive',req),range(2)))
assert all(a==200 and b['balance']==76 for a,b in duplicate),duplicate
a,b=post('/api/festive',req);assert a==200 and b['balance']==76,(a,b)
new={**req,'requestId':str(uuid.uuid4())};a,b=post('/api/festive',new);assert a==409 and b['balance']==76,(a,b)
new={**new,'kind':'wish','choice':0};a,b=post('/api/festive',new);assert a==200 and b['balance']==26,(a,b)
new={**new,'kind':'treat','requestId':str(uuid.uuid4())};a,b=post('/api/festive',new);assert a==409 and b['balance']==26,(a,b)
a,b=post('/api/festive',{**new,'kind':'wish','choice':30});assert a==400
r=requests.get(u+'/api/festive',timeout=20);assert r.status_code==200 and {e['kind'] for e in r.json()['events']}>={'snow','wish'}
assert all('voter' not in e for e in r.json()['events'])
v1,w1=wallet();v2,w2=wallet()
def treat(pair):
 v,w=pair;return post('/api/festive',{'voter':v,'epoch':w['epoch'],'kind':'treat','choice':1,'requestId':str(uuid.uuid4())})
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex: results=list(ex.map(treat,[(v1,w1),(v2,w2)]))
assert sorted(x[0] for x in results)==[200,409],results
assert sorted(x[1]['balance'] for x in results)==[146,176],results
v3,w3=wallet();same={'voter':v3,'epoch':w3['epoch'],'kind':'wish','choice':0,'requestId':str(uuid.uuid4())}
# Reusing a committed request ID never debits a second time (including after network retries).
existing={**req};status,result=post('/api/festive',existing);assert status==200 and result['balance']==26,(status,result)
print('PASS: concurrent purchase charges only one visitor')
print('PASS: local wallet debit, idempotency, overlapping snow, insufficient funds, validation and public events')
