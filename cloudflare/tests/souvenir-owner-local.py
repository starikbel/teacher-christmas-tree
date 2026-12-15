"""Only a disposable local Worker/D1: never run on production."""
import requests,uuid
u='http://127.0.0.1:8790';assert u.startswith('http://127.0.0.1:')
s=requests.Session();v='owner-test-'+uuid.uuid4().hex;h={'Origin':u};item={'day':3,'surface':'tree','x':1.1,'y':2,'z':1}
def post(path,data):
 r=s.post(u+path,headers=h,json=data,timeout=10);assert r.ok,(r.status_code,r.text);return r.json()
name=post('/api/presence/ping',{'voter':v})['name'];out=post('/api/advent/decor',{'voter':v,'action':'migrate','items':[item]});id=out['own'][0]['id'];r=s.get(u+'/api/advent/decor/'+id+'/owner');assert r.ok and r.json()=={'name':name};assert v not in r.text
feed=s.get(u+'/api/advent/decor?after=0&fresh=1').json();assert all('voter' not in x for x in feed['changes']);post('/api/advent/decor',{'voter':v,'action':'remove','day':3});assert s.get(u+'/api/advent/decor/'+id+'/owner').status_code==404
assert s.get(u+'/api/advent/decor/00000000-0000-0000-0000-000000000000/owner').status_code==404
print('PASS isolated: established festive name for old souvenir, no visitor ID in public response/feed, removed or absent items return 404')
