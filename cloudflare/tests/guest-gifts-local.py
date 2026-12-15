import requests,uuid,concurrent.futures
u='http://127.0.0.1:8792';h={'Origin':u,'Content-Type':'application/json'}
def post(p,d):
 r=requests.post(u+p,headers=h,json=d,timeout=20);return r.status_code,r.json()
a='guest-test-a-'+uuid.uuid4().hex;b='guest-test-b-'+uuid.uuid4().hex
for v in (a,b):
 status,d=post('/api/coins/wallet',{'voter':v,'newVisitor':True});assert status==200 and d['balance']==176
 status,d=post('/api/presence/ping',{'voter':v});assert status==200
status,l=post('/api/guest-gifts/list',{'voter':a});assert status==200 and l['price']==50 and len(l['people'])==1 and not l['gifts'],(status,l)
address=l['people'][0]['id'];assert len(address)==32
status,lb=post('/api/guest-gifts/list',{'voter':b});assert len(lb['people'])==1
selfaddress=lb['people'][0]['id']
base={'voter':a,'epoch':1,'requestId':str(uuid.uuid4()),'recipient':address,'kind':'crystal','price':50}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex: results=list(ex.map(lambda _:post('/api/guest-gifts/send',base),range(2)))
assert all(code==200 and data['balance']==126 for code,data in results),results
code,d=post('/api/guest-gifts/send',base);assert code==200 and d['balance']==126,(code,d)
code,d=post('/api/guest-gifts/send',{**base,'requestId':str(uuid.uuid4())});assert code==409 and d['balance']==126 and 'уже' in d['error'],(code,d)
code,d=post('/api/guest-gifts/send',{**base,'requestId':str(uuid.uuid4()),'recipient':selfaddress});assert code==409 and d['balance']==126,(code,d)
code,d=post('/api/guest-gifts/send',{**base,'requestId':str(uuid.uuid4()),'kind':'bell','price':1});assert code==409 and d['balance']==126,(code,d)
_,lb=post('/api/guest-gifts/list',{'voter':b});assert len(lb['gifts'])==1 and lb['gifts'][0]['kind']=='crystal' and 'sender' not in lb['gifts'][0],lb
_,la=post('/api/guest-gifts/list',{'voter':a});assert not la['gifts']
giftid=lb['gifts'][0]['id'];code,d=post('/api/guest-gifts/place',{'voter':a,'id':giftid,'action':'put','x':2,'z':3});assert code==403,(code,d)
code,d=post('/api/guest-gifts/place',{'voter':b,'id':giftid,'action':'put','x':20,'z':3});assert code==400,(code,d)
code,d=post('/api/guest-gifts/place',{'voter':b,'id':giftid,'action':'put','x':2,'z':3});assert code==200,(code,d)
r=requests.get(u+'/api/guest-gifts/placements');assert r.status_code==200 and r.json()['placements']==[{'id':giftid,'kind':'crystal','x':2,'z':3}],r.text
_,lb=post('/api/guest-gifts/list',{'voter':b});assert lb['gifts'][0]['placed'] is True,lb

assert requests.get(u+'/api/admin/guest-gifts').status_code==401
r=requests.post(u+'/api/login',headers=h,json={'password':'testpassword'});assert r.status_code==200,r.text
cookie=r.headers['Set-Cookie'].split(';')[0];ah={**h,'Cookie':cookie}
r=requests.put(u+'/api/admin/guest-gifts',headers=ah,json={'price':80});assert r.status_code==200 and r.json()['price']==80,r.text
code,d=post('/api/guest-gifts/send',{**base,'requestId':str(uuid.uuid4()),'kind':'bell'});assert code==409 and 'Цена' in d['error'] and d['balance']==126,(code,d)
code,d=post('/api/guest-gifts/send',{**base,'requestId':str(uuid.uuid4()),'kind':'bell','price':80});assert code==200 and d['balance']==46,(code,d)
r=requests.get(u+'/api/admin/backup',headers=ah);assert r.status_code==200,r.text;backup=r.json();assert backup['guestGiftPrice']==80 and len(backup['guestGifts'])==2 and len(backup['guestGiftPositions'])==1
r=requests.put(u+'/api/admin/guest-gifts',headers=ah,json={'price':20});assert r.status_code==200
third={**base,'requestId':str(uuid.uuid4()),'kind':'mitten','price':20};code,d=post('/api/guest-gifts/send',third);assert code==200 and d['balance']==26,(code,d)
r=requests.post(u+'/api/admin/restore',headers=ah,json=backup,timeout=30);assert r.status_code==200,(r.status_code,r.text[:500])
_,lb=post('/api/guest-gifts/list',{'voter':b});assert len(lb['gifts'])==2 and lb['price']==80 and sum(g['placed'] for g in lb['gifts'])==1,lb
code,d=post('/api/guest-gifts/place',{'voter':b,'id':giftid,'action':'remove'});assert code==200,(code,d)
assert requests.get(u+'/api/guest-gifts/placements').json()['placements']==[]
code,d=post('/api/guest-gifts/send',third);assert code==409,(code,d)
print('PASS: local backup and restore preserve gifts and do not reapply deleted receipt')
print('PASS: local guest gift privacy, concurrent idempotency, recipient checks, uniqueness, price change, balances, admin and backup')
