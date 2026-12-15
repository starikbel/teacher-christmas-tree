import requests,uuid,concurrent.futures
u='http://127.0.0.1:8791';h={'Origin':u,'Content-Type':'application/json'}
def post(p,d):
 r=requests.post(u+p,headers=h,json=d,timeout=20);return r.status_code,r.json()
a,b,c,d=['pickup-'+uuid.uuid4().hex for _ in range(4)]
for v in (a,b):
 assert post('/api/coins/wallet',{'voter':v,'newVisitor':True})[0]==200
 assert post('/api/presence/ping',{'voter':v})[0]==200
status,ls=post('/api/guest-gifts/list',{'voter':a});assert len(ls['people'])==1,ls
base={'voter':a,'epoch':1,'requestId':str(uuid.uuid4()),'recipient':ls['people'][0]['id'],'kind':'crystal','price':50};code,out=post('/api/guest-gifts/send',base);assert code==200,(code,out)
code,out=post('/api/guest-gifts/list',{'voter':b});gift=out['gifts'][0];gid=gift['id'];assert gift['from']
place=lambda v,action='put':post('/api/guest-gifts/place',{'voter':v,'id':gid,'action':action,'x':2,'z':3})
assert place(b)[0]==200
reqs=[{'voter':v,'id':gid,'requestId':str(uuid.uuid4())} for v in (c,d)]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(lambda x:post('/api/guest-gifts/pickup',x),reqs))
assert sorted(x[0] for x in results)==[200,409],results
idx=[x[0] for x in results].index(200);winner=(c,d)[idx];loser=(d,c)[idx];req=reqs[idx]
assert post('/api/guest-gifts/pickup',req)[0]==200
assert post('/api/guest-gifts/pickup',{**req,'voter':loser})[0]==409
assert requests.get(u+'/api/guest-gifts/placements').json()['placements']==[]
for v,owns in [(a,False),(b,False),(winner,True),(loser,False)]:
 status,o=post('/api/guest-gifts/list',{'voter':v});assert status==200 and any(g['id']==gid for g in o['gifts'])==owns,(v,o)
assert place(b)[0]==403 and place(loser)[0]==403
assert place(winner)[0]==200
assert post('/api/guest-gifts/pickup',{'voter':loser,'id':gid,'requestId':str(uuid.uuid4())})[0]==200
assert place(winner,'remove')[0]==403
assert place(loser)[0]==200
print('PASS: concurrent pickup one winner, retry idempotence, ownership transfer, original sender and repositioning')
