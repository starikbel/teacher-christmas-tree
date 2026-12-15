"""Run ONLY against a disposable local Worker/D1; never production."""
import requests,uuid
from urllib.parse import urlparse
u='http://127.0.0.1:8790';assert urlparse(u).hostname=='127.0.0.1'
s=requests.Session();h={'Origin':u};a='test-'+uuid.uuid4().hex;b='test-'+uuid.uuid4().hex

def call(action,voter,**kw):
 r=s.post(u+'/api/advent/decor',headers=h,json={'action':action,'voter':voter,**kw},timeout=10);assert r.ok,(r.status_code,r.text);return r.json()['own']
def changes():
 after=0;out=[]
 while True:
  r=s.get(u+f'/api/advent/decor?after={after}&fresh=1',timeout=10);assert r.ok;d=r.json();out.extend(d['changes']);after=d['next']
  if not d['more']:return out
item={'day':3,'surface':'tree','x':1.1,'y':2,'z':1};ground={**item,'surface':'ground','x':3,'y':.18,'z':2}
first=call('migrate',a,items=[item]);id1=first[0]['id'];assert first[0]['removed']==0
assert call('migrate',a,items=[item])[0]['id']==id1
id2=call('migrate',b,items=[item])[0]['id'];assert id1!=id2
assert call('put',a,item=ground)[0]['surface']=='ground'
assert call('mine',b)[0]['surface']=='tree'
call('remove',b,day=3);assert call('mine',a)[0]['removed']==0
r=s.delete(u+'/api/admin/advent/decor',headers=h,json={'id':id1});assert r.status_code==401
login=s.post(u+'/api/login',headers=h,json={'password':'local-test-password'});assert login.ok;h['Cookie']=login.headers['Set-Cookie'].split(';')[0]
r=s.delete(u+'/api/admin/advent/decor',headers=h,json={'id':id1});assert r.ok,(r.status_code,r.text)
assert call('migrate',a,items=[item])[0]['removed']==1
rows=changes();assert any(x['id']==id1 and x['removed']==1 for x in rows);assert all('voter' not in x for x in rows)
r=s.get(u+'/api/admin/backup',headers=h,timeout=20);assert r.ok;backup=r.json();assert any(x['id']==id1 and x['removed']==1 for x in backup['sharedDecor']);r=s.post(u+'/api/admin/restore',headers=h,json=backup,timeout=20);assert r.ok,(r.status_code,r.text)
assert call('mine',a)[0]['removed']==1
print('PASS isolated Worker/D1: distinct owners, migrate idempotence, tree/ground move, own removal, admin auth/tombstone, anonymous feed, backup/restore')
