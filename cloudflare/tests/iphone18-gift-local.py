# Only disposable local Worker/D1; this spends test coins, never production coins.
import requests,uuid,sqlite3,glob,hashlib,base64
u='http://127.0.0.1:8801';h={'Origin':u};v='iphone-test-'+uuid.uuid4().hex
p=next(p for p in glob.glob('/tmp/tree-quiz-test/state-telegram/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not p.endswith('metadata.sqlite'))
teachers=requests.get(u+'/api/teachers',timeout=15).json();assert teachers;tid=teachers[0]['id']
before=requests.get(u+f'/api/teacher-gifts/{tid}').json();r=requests.post(u+'/api/coins/wallet',headers=h,json={'voter':v,'newVisitor':True},timeout=15);assert r.ok,r.text;wallet=r.json();assert wallet['balance']>=2
body={'voter':v,'epoch':wallet['epoch'],'requestId':str(uuid.uuid4()),'giftType':'iphone18'}
def send(d):return requests.post(u+f'/api/gift/{tid}',headers=h,json=d,timeout=15)
r=send(body);assert r.ok,r.text;assert r.json()['balance']==wallet['balance']-2
r=send(body);assert r.ok and r.json()['balance']==wallet['balance']-2,r.text
after=requests.get(u+f'/api/teacher-gifts/{tid}').json();assert after['gift_count']==before['gift_count']+1;assert after['gift_types'].get('iphone18',0)==before['gift_types'].get('iphone18',0)+1;assert after['gift_types'].get('gift',0)==before['gift_types'].get('gift',0)
with sqlite3.connect(p) as db:
 row=db.execute('SELECT gift_type FROM coin_special_gifts WHERE request_id=?',(body['requestId'],)).fetchone();assert row==('iphone18',)
 # Spend errors must roll back both selection rows.
 badv='no-coins-'+uuid.uuid4().hex;hashed=base64.urlsafe_b64encode(hashlib.sha256(badv.encode()).digest()).decode().rstrip('=');db.execute('INSERT OR REPLACE INTO coin_wallets(voter,balance) VALUES(?,0)',(hashed,))
failed={'voter':badv,'epoch':wallet['epoch'],'requestId':str(uuid.uuid4()),'giftType':'iphone18'};r=send(failed);assert 400<=r.status_code<500,r.text
with sqlite3.connect(p) as db:assert db.execute('SELECT count(*) FROM coin_special_gifts WHERE request_id=?',(failed['requestId'],)).fetchone()[0]==0
admin=requests.Session();assert admin.post(u+'/api/login',headers=h,json={'password':'local-test-admin-pass'}).ok
for c in admin.cookies:c.secure=False
backup=admin.get(u+'/api/admin/backup',timeout=30);assert backup.ok,backup.text[:300];assert any(x['teacher_id']==tid and x['gift_type']=='iphone18' for x in backup.json()['coinGiftTypes'])
print('PASS iPhone gift migration, atomic charge, idempotent retry, counts, rollback and backup')
