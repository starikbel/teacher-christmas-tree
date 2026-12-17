import requests,concurrent.futures,uuid,datetime
u='http://127.0.0.1:8801';v='mystery-'+uuid.uuid4().hex
def stamp(day,h=10):return int(datetime.datetime(2026,12,day,h,tzinfo=datetime.timezone.utc).timestamp()*1000)
def post(action,t):
 r=requests.post(u+'/api/tree-mystery',json={'voter':v,'action':action},headers={'Origin':u,'X-Test-Time':str(t)},timeout=30);assert r.status_code==200,(r.status_code,r.text);return r.json()
a=post('status',stamp(10));assert a['count']==0 and not a['complete']
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as e:out=list(e.map(lambda _:post('collect',stamp(10)),range(20)))
assert all(x['count']==1 for x in out),out
for day in [11,13,15,18,19,21]:
 x=post('collect',stamp(day));assert x['count']==[11,13,15,18,19,21].index(day)+2
assert x['complete'] and post('collect',stamp(22))['count']==7
assert post('status',stamp(21))['collectedToday']
other=requests.post(u+'/api/tree-mystery',json={'voter':'mystery-'+uuid.uuid4().hex,'action':'status'},headers={'Origin':u,'X-Test-Time':str(stamp(21))}).json();assert other['count']==0
r=requests.post(u+'/api/login',json={'password':'testpassword'},headers={'Origin':u});r.raise_for_status();admin={'Origin':u,'Cookie':r.headers['Set-Cookie'].split(';')[0]};snap=requests.get(u+'/api/admin/backup',headers=admin).json();assert len(snap['mysteryClues'])==7
r=requests.post(u+'/api/admin/restore',json={**snap,'mysteryClues':[]},headers=admin,timeout=40);assert r.ok,(r.status_code,r.text[:500]);assert post('status',stamp(22))['count']==7
print('PASS: concurrency, once per Minsk day, seven nonconsecutive days, completion, separate visitor, backup and restore')
