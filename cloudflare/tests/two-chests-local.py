"""Run exclusively against disposable local D1."""
import requests,uuid,concurrent.futures
u='http://127.0.0.1:8795';h={'Origin':u,'Content-Type':'application/json'}
def post(path,d):
 r=requests.post(u+path,headers=h,json=d,timeout=20);return r.status_code,r.json()
v='chest-test-'+uuid.uuid4().hex;other='chest-other-'+uuid.uuid4().hex
code,w=post('/api/coins/wallet',{'voter':v,'newVisitor':True});assert code==200
assert post('/api/coins/chests',{'voter':v,'epoch':w['epoch'],'requestId':str(uuid.uuid4()),'choice':2})[0]==400
base={'voter':v,'epoch':w['epoch'],'requestId':str(uuid.uuid4()),'choice':0}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: result=list(ex.map(lambda _:post('/api/coins/chests',base),range(8)))
assert all(code==200 for code,_ in result),result
assert len({(x['treasure'],x['prize'],x['reward'],x['balance']) for _,x in result})==1,result
balance=result[0][1]['balance'];assert balance==w['balance']+result[0][1]['reward']
assert post('/api/coins/chests',{**base,'choice':1})[0]==409
assert post('/api/coins/chests',{**base,'voter':other})[0]==409
wins=0;empty=0
for i in range(400):
 req={**base,'requestId':str(uuid.uuid4()),'choice':i%2};code,d=post('/api/coins/chests',req);assert code==200,(code,d)
 assert d['reward'] in [0,1,2,5,10,50,100,250,500,1000] and d['prize'] in [1,2,5,10,50,100,250,500,1000] and d['treasure']==(req['choice'] if d['reward'] else 1-req['choice']) and (not d['reward'] or d['prize']==d['reward'])
 balance+=d['reward'];assert d['balance']==balance;wins+=d['reward']>0;empty+=d['reward']==0
assert wins>0 and empty>0,(wins,empty)
assert post('/api/coins/wallet',{'voter':v})[1]['balance']==balance
# Backup/restore bumps the epoch and old request IDs cannot award again.
r=requests.post(u+'/api/login',headers=h,json={'password':'testpassword'});ah={**h,'Cookie':r.headers['Set-Cookie'].split(';')[0]};r=requests.get(u+'/api/admin/backup',headers=ah);assert r.status_code==200;backup=r.json();r=requests.post(u+'/api/admin/restore',headers=ah,json=backup,timeout=30);assert r.status_code==200,(r.status_code,r.text[:200]);assert post('/api/coins/chests',base)[0]==409
print('PASS: random results, concurrent retry idempotency, valid balances, other-chest outcomes, no cost and restore epoch; wins',wins,'/400')
