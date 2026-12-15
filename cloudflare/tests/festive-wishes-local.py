import concurrent.futures, requests, uuid
u='http://127.0.0.1:8790'; headers={'Origin':u,'Content-Type':'application/json'}
def post(path,body):
 r=requests.post(u+path,json=body,headers=headers,timeout=20); return r.status_code,r.json()
v='wish-extra-'+uuid.uuid4().hex; status,w=post('/api/coins/wallet',{'voter':v,'newVisitor':True}); assert status==200
req={'voter':v,'epoch':w['epoch'],'requestId':str(uuid.uuid4()),'kind':'wish','choice':29}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(lambda _:post('/api/festive',req),range(2)))
assert all(status==200 and d['balance']==w['balance']-50 for status,d in results),results
status,d=post('/api/festive',req); assert status==200 and d['balance']==w['balance']-50
assert any(e['id']==req['requestId'] and e['choice']==29 for e in requests.get(u+'/api/festive').json()['events'])
status,d=post('/api/festive',{**req,'choice':28});assert status==409 and d.get('balance',w['balance']-50)==w['balance']-50,(status,d)
status,d=post('/api/festive',{**req,'choice':30,'requestId':str(uuid.uuid4())});assert status==400
print('PASS: new wish visible to everyone; concurrent retries debit once; changed receipt and invalid choice rejected')
