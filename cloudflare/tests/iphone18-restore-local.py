# DESTRUCTIVE: run only on the cloned, disposable Worker on 127.0.0.1:8802.
import requests
u='http://127.0.0.1:8802';h={'Origin':u};s=requests.Session()
assert s.post(u+'/api/login',headers=h,json={'password':'local-test-admin-pass'}).ok
for c in s.cookies:c.secure=False
r=s.get(u+'/api/admin/backup',timeout=30);assert r.ok,r.text[:200];backup=r.json()
phones=[x for x in backup['coinGiftTypes'] if x['gift_type']=='iphone18'];assert phones
r=s.post(u+'/api/admin/restore',headers=h,json=backup,timeout=40);assert r.ok,(r.status_code,r.text)
after=s.get(u+'/api/admin/backup',timeout=30).json();afterphones=[x for x in after['coinGiftTypes'] if x['gift_type']=='iphone18'];assert afterphones==phones
for x in phones:
 d=requests.get(u+'/api/teacher-gifts/'+str(x['teacher_id']),timeout=15).json();assert d['gift_types']['iphone18']==x['total']
print('PASS cloned local backup/restore keeps iPhone gift counts')
