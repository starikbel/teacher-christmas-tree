"""Only the disposable local Worker/D1; never a production address."""
import requests
from urllib.parse import urlparse
u='http://127.0.0.1:8791';assert urlparse(u).hostname=='127.0.0.1'
s=requests.Session();h={'Origin':u};bootstrap=s.post(u+'/api/login',headers=h,json={'password':'local-test-password'});assert bootstrap.ok;bootstrap_cookie=bootstrap.headers['Set-Cookie'].split(';')[0];r=s.put(u+'/api/admin/site-control',headers={**h,'Cookie':bootstrap_cookie},json={'key':'maintenance','value':False});assert r.ok;r=s.get(u+'/',timeout=15);assert r.status_code==200 and 'siteControlStatus' in r.text;assert 'no-store' in r.headers.get('Cache-Control','')
r=s.get(u+'/manage');assert r.status_code==200 and 'Вход администратора' in r.text and 'sharedDecorOpen' not in r.text
r=s.put(u+'/api/admin/site-control',headers=h,json={'key':'maintenance','value':True});assert r.status_code==401
r=s.post(u+'/api/login',headers=h,json={'password':'local-test-password'});assert r.ok;cookie=r.headers['Set-Cookie'].split(';')[0];admin={**h,'Cookie':cookie}
def update(key,value):
 r=s.put(u+'/api/admin/site-control',headers=admin,json={'key':key,'value':value});assert r.ok,(r.status_code,r.text);return r.json()['siteControl']
r=s.put(u+'/api/admin/site-control',headers=admin,json={'key':'maintenance','value':'yes'});assert r.status_code==400
state=update('maintenance',True);assert state['maintenance']==1
for path in ['/','/index.html']:
 r=s.get(u+path,timeout=10);assert r.status_code==503 and 'Ой! Кажется' in r.text and '/manage' in r.text,(path,r.status_code,r.text[:200]);assert 'no-store' in r.headers['Cache-Control']
r=s.get(u+'/',headers=admin,timeout=10);assert r.status_code==200 and 'siteControlStatus' in r.text
r=s.get(u+'/manage',headers=admin,timeout=10);assert r.status_code==200 and 'siteControlStatus' in r.text
r=s.get(u+'/api/settings?live=1',headers=admin,timeout=20);assert r.ok and r.json()['siteControl']['maintenance']==1 and r.json()['adminSession'] is True
r=s.get(u+'/api/settings?live=1',timeout=20);assert r.ok and r.json()['adminSession'] is False
state=update('test',False);assert state['test']==0 and state['maintenance']==1
assert s.get(u+'/',timeout=10).status_code==503
state=update('maintenance',False);assert state['maintenance']==0 and state['test']==0
r=s.get(u+'/',timeout=10);assert r.ok and 'siteControlStatus' in r.text
state=update('test',True);assert state['test']==1
print('PASS isolated: maintenance on/off, unauthenticated snowman, admin recovery and bypass, independent test switch, input validation')
