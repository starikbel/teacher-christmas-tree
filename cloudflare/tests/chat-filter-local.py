# Run only against disposable local Worker/D1 state.
import requests,uuid,time,sqlite3,glob
u='http://127.0.0.1:8801';h={'Origin':u}
def send(text):return requests.post(u+'/api/chat',headers=h,json={'voter':'safe-test-'+uuid.uuid4().hex,'action':'send','clientVersion':2,'id':str(uuid.uuid4()),'text':text},timeout=15)
for text in ['с у к а','п.и.з.д.е.ц','п0рн0','f.u.c.k','пиши в телеграм','пример.рф','+375 29 123-45-67','пришли своё фото']:
 r=send(text);assert r.status_code==400,(text,r.status_code,r.text)
for text in ['Привет всем! 🎄','С Новым 2027 годом!','Пусть у всех будут подарки!']:
 r=send(text);assert r.ok,(text,r.status_code,r.text)
dbfile=next(p for p in glob.glob('/tmp/tree-quiz-test/state-chat/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not p.endswith('metadata.sqlite'));id=str(uuid.uuid4())
with sqlite3.connect(dbfile) as db:db.execute("INSERT INTO public_chat_messages(id,voter,name,body,created,network_key) VALUES(?,?,?,?,?,NULL)",(id,'old-browser-hash','Тест','с.у.к.а',int(time.time()*1000)))
r=requests.post(u+'/api/chat',headers=h,json={'voter':'safe-check-'+uuid.uuid4().hex,'action':'list'},timeout=15);assert r.ok and all(m['id']!=id for m in r.json()['messages'])
print('PASS: backend blocks obfuscation, links and contacts; greetings work; old unsafe content hidden')
