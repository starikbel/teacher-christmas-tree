# Integration test ONLY against disposable local Worker and fake Telegram API.
import requests,uuid,time,glob,sqlite3,urllib.parse
u='http://127.0.0.1:8801';fake='http://127.0.0.1:8899';h={'Origin':u};s=requests.Session()
def state():return requests.get(fake,timeout=10).json()
def wait(f,seconds=12):
 end=time.time()+seconds
 while time.time()<end:
  result=f()
  if result:return result
  time.sleep(.2)
 raise AssertionError('Timed out waiting for mock Telegram')
def chat(v,action,**kwargs):return requests.post(u+'/api/chat',headers=h,json={'voter':v,'clientVersion':2,'action':action,**kwargs},timeout=15)
assert requests.get(u+'/api/admin/telegram').status_code==401
assert requests.post(u+'/api/telegram/webhook',json={}).status_code==403
r=s.post(u+'/api/login',headers=h,json={'password':'local-test-admin-pass'});assert r.ok
for c in s.cookies:c.secure=False
r=s.get(u+'/api/admin/telegram');assert r.ok and r.json()['configured'] and not r.json()['connected']
r=s.post(u+'/api/admin/telegram',headers=h,json={'action':'connect'});assert r.ok,(r.status_code,r.text)
link=r.json()['link'];assert link.startswith('https://t.me/TreeModeratorBot?start=');code=urllib.parse.parse_qs(urllib.parse.urlparse(link).query)['start'][0];hook=state()['hook'];secret=hook['secret_token'];assert hook['url']=='https://tree.example.test/api/telegram/webhook';assert len(secret)>=32
wh={'X-Telegram-Bot-Api-Secret-Token':secret}
def webhook(data,headers=wh):return requests.post(u+'/api/telegram/webhook',headers=headers,json=data,timeout=15)
# Group chats and bad codes cannot pair; only a single use, private start pairs.
assert webhook({'message':{'chat':{'type':'group','id':10001},'from':{'id':10001},'text':'/start '+code}}).ok
assert not s.get(u+'/api/admin/telegram').json()['connected']
assert webhook({'message':{'chat':{'type':'private','id':10001},'from':{'id':10001},'text':'/start '+code}}).ok
assert s.get(u+'/api/admin/telegram').json()['connected'];wait(lambda:any('подключён' in x.get('text','') for x in state()['messages']))
# A replay of the pairing code cannot bind a different user.
assert webhook({'message':{'chat':{'type':'private','id':10002},'from':{'id':10002},'text':'/start '+code}}).ok
v='tg-test-'+uuid.uuid4().hex;v2='tg-test-'+uuid.uuid4().hex;mid=str(uuid.uuid4());r=chat(v,'send',id=mid,text='Привет всем!');assert r.ok and r.json()['pending']
msg=wait(lambda:next((m for m in state()['messages'] if any('a:'+mid==b.get('callback_data') for row in m.get('reply_markup',{}).get('inline_keyboard',[]) for b in row)),None));assert msg['chat_id']=='10001' and 'Привет всем!' in msg['text'] and v not in msg['text']
assert all(m['id']!=mid for m in chat(v2,'list').json()['messages'])
def cb(fromid,data,midtg):return {'callback_query':{'id':str(uuid.uuid4()),'from':{'id':fromid},'data':data,'message':{'message_id':midtg,'chat':{'id':10001,'type':'private'}}}}
assert webhook(cb(10002,'a:'+mid,msg['message_id'])).ok;assert all(m['id']!=mid for m in chat(v2,'list').json()['messages'])
assert webhook(cb(10001,'a:'+mid,msg['message_id'])).ok;assert next(x for x in chat(v2,'list').json()['messages'] if x['id']==mid)['pending']==False
wait(lambda:any(x.get('message_id')==msg['message_id'] and 'одобрено' in x.get('text','') for x in state()['edited']))
# Approved text cannot be deleted by a stale bot button.
assert webhook(cb(10001,'d:'+mid,msg['message_id'])).ok;assert any(m['id']==mid for m in chat(v2,'list').json()['messages'])
# Rejecting a pending message erases it and it remains hidden.
v3='tg-test-'+uuid.uuid4().hex;mid2=str(uuid.uuid4());assert chat(v3,'send',id=mid2,text='Хорошего дня!').ok
msg2=wait(lambda:next((m for m in state()['messages'] if any('d:'+mid2==b.get('callback_data') for row in m.get('reply_markup',{}).get('inline_keyboard',[]) for b in row)),None));assert webhook(cb(10001,'d:'+mid2,msg2['message_id'])).ok;assert all(m['id']!=mid2 for m in chat(v3,'list').json()['messages'])
# A temporary Telegram failure never publishes the chat message; a retry delivers it.
requests.post(fake+'/toggle',json={'fail':True});v4='tg-test-'+uuid.uuid4().hex;mid3=str(uuid.uuid4());assert chat(v4,'send',id=mid3,text='С новым годом!').ok
p=next(p for p in glob.glob('/tmp/tree-quiz-test/state-telegram/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not p.endswith('metadata.sqlite'))
def failed():
 with sqlite3.connect(p) as db:return db.execute('SELECT retry_after FROM telegram_notifications WHERE message_id=?',(mid3,)).fetchone()
wait(lambda:(row:=failed()) and row[0]>0);assert all(m['id']!=mid3 for m in chat(v2,'list').json()['messages']);requests.post(fake+'/toggle',json={'fail':False})
assert s.post(u+'/api/admin/telegram',headers=h,json={'action':'retry'}).ok
wait(lambda:next((m for m in state()['messages'] if any('a:'+mid3==b.get('callback_data') for row in m.get('reply_markup',{}).get('inline_keyboard',[]) for b in row)),None))
# Messages older than a day are deleted from Telegram on scheduled cleanup.
with sqlite3.connect(p) as db:db.execute('UPDATE telegram_notifications SET sent_at=? WHERE message_id=?',(int(time.time()*1000)-90000000,mid3))
assert requests.get(u+'/__scheduled?cron=*/15+*+*+*+*').ok;wait(lambda:len(state()['deleted'])>0)
assert s.post(u+'/api/admin/telegram',headers=h,json={'action':'disconnect'}).ok;assert not s.get(u+'/api/admin/telegram').json()['connected']
print('PASS: secure private pairing, webhook auth, moderator binding, delivery, approve/delete, retries, stale buttons, expiry and disconnect')
