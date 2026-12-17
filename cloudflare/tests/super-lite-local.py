# Disposable local Worker only: toggles local maintenance and test controls.
import requests
u='http://127.0.0.1:8801';h={'Origin':u};s=requests.Session()
assert s.post(u+'/api/login',headers=h,json={'password':'local-test-admin-pass'}).ok
for c in s.cookies:c.secure=False
initial=requests.get(u+'/api/settings').json()['siteControl']
def set_control(k,v):
 r=s.put(u+'/api/admin/site-control',headers=h,json={'key':k,'value':bool(v)});assert r.ok,r.text
try:
 set_control('maintenance',False)
 for path in ['/super-lite','/super-lite.html']:
  r=requests.get(u+path,timeout=10);assert r.status_code==200 and 'Суперлёгкая версия' in r.text,(path,r.status_code)
 r=requests.get(u+'/',headers={'Cookie':'treeSuperLite=1'},allow_redirects=False);assert r.status_code==302 and r.headers['Location']=='/super-lite'
 r=requests.get(u+'/?full=1',headers={'Cookie':'treeSuperLite=1'},allow_redirects=False);assert r.status_code==200 and 'Max-Age=0' in r.headers.get('Set-Cookie','')
 set_control('test',True);assert requests.get(u+'/api/settings?live=1').json()['siteControl']['test']==1
 set_control('maintenance',True)
 assert requests.get(u+'/',headers={'Cookie':'treeSuperLite=1'},allow_redirects=False).status_code==503
 for path in ['/super-lite','/super-lite.html']:
  r=requests.get(u+path,timeout=10);assert r.status_code==503,(path,r.status_code)
  assert requests.head(u+path,timeout=10).status_code==503
 # An authenticated administrator retains access just as on the main site.
 assert s.get(u+'/super-lite').status_code==200
finally:
 set_control('test',initial['test']);set_control('maintenance',initial['maintenance'])
print('PASS lite route, maintenance, admin access, test control and clean restoration')
