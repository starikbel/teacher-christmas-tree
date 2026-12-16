import requests,uuid,concurrent.futures
u='http://127.0.0.1:8794';h={'Origin':u,'Content-Type':'application/json'}
def post(path,d):
 r=requests.post(u+path,headers=h,json=d,timeout=20);return r.status_code,r.json()
v='snowquiz-'+uuid.uuid4().hex;other='snowquiz-'+uuid.uuid4().hex
status,w=post('/api/coins/wallet',{'voter':v,'newVisitor':True});assert status==200
item={'day':32,'surface':'ground','x':1,'y':.18,'z':2}
assert post('/api/advent/decor',{'voter':v,'action':'put','item':item})[0]==403
assert post('/api/snowman-quiz',{'voter':v,'action':'finish','answers':[0]*5})[0]==400
for i in range(4):
 req={'voter':v,'action':'finish','answers':[i]*6}
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool: rs=list(pool.map(lambda _:post('/api/snowman-quiz',req),range(2)))
 assert all(code==200 and d['day']==32+i for code,d in rs),rs
assert post('/api/snowman-quiz',{'voter':v,'action':'list'})[1]['awards']==[32,33,34,35]
assert post('/api/snowman-quiz',{'voter':other,'action':'list'})[1]['awards']==[]
assert post('/api/advent/decor',{'voter':other,'action':'put','item':item})[0]==403
status,d=post('/api/advent/decor',{'voter':v,'action':'put','item':item});assert status==200,(status,d)
assert sum(x['day']==32 and not x['removed'] for x in d['own'])==1
assert post('/api/advent/decor',{'voter':v,'action':'put','item':{**item,'x':2}})[0]==200
r=requests.get(u+'/api/advent/decor',params={'after':0});assert r.status_code==200 and any(x['day']==32 and not x['removed'] for x in r.json()['changes'])
assert post('/api/coins/wallet',{'voter':v})[1]['balance']==w['balance']
r=requests.post(u+'/api/login',headers=h,json={'password':'testpassword'});ah={**h,'Cookie':r.headers['Set-Cookie'].split(';')[0]};r=requests.get(u+'/api/admin/backup',headers=ah);assert r.status_code==200;backup=r.json();assert len(backup['snowmanAwards'])>=4
r=requests.post(u+'/api/admin/restore',headers=ah,json=backup,timeout=30);assert r.status_code==200,(r.status_code,r.text[:300])
assert post('/api/snowman-quiz',{'voter':v,'action':'list'})[1]['awards']==[32,33,34,35]
assert post('/api/advent/decor',{'voter':v,'action':'remove','day':32})[0]==200
print('PASS: four awards, idempotency, access control, shared placement/move/removal, no coin charge and backup/restore')
