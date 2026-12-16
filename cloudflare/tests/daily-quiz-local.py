# Disposable local D1 with an injected test-only clock. Never run on production.
import requests,concurrent.futures,uuid,sqlite3,glob,json,hashlib,base64,datetime
u='http://127.0.0.1:8801';base={'Origin':u};stamp=lambda h,m:int(datetime.datetime(2026,12,16,h,m,tzinfo=datetime.timezone.utc).timestamp()*1000)
def post(p,b,t=None):
 h={**base,**({'X-Test-Time':str(t)} if t is not None else {})};r=requests.post(u+p,json=b,headers=h,timeout=30);return r.status_code,r.json()
def wallet():
 v='quiz-test-'+uuid.uuid4().hex;c,w=post('/api/coins/wallet',{'voter':v,'newVisitor':True});assert c==200,(c,w);return v,w
now=stamp(10,5);v,w=wallet();baseq={'voter':v,'epoch':w['epoch']};start={**baseq,'action':'start'}
assert post('/api/daily-quiz',start,stamp(9,59))[0]==409
assert post('/api/daily-quiz',start,stamp(10,15))[0]==409
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:starts=list(ex.map(lambda _:post('/api/daily-quiz',start,now),range(10)))
assert all(c==200 for c,d in starts),starts
assert len({d['round'] for c,d in starts})==1,starts
q=starts[0][1];assert q['position']==0 and len(q['options'])==4 and 'score' not in q and 'answer' not in q
paths=[p for p in glob.glob('/tmp/tree-quiz-test/state/v3/d1/miniflare-D1DatabaseObject/*.sqlite') if not p.endswith('metadata.sqlite')];assert len(paths)==1
with sqlite3.connect(paths[0]) as db:qs=json.loads(db.execute('SELECT questions FROM quiz_daily_rounds WHERE id=?',(q['round'],)).fetchone()[0])
assert len(qs)==15 and len({x['question'] for x in qs})==15
rid=q['round'];reqs=[]
for i,secret in enumerate(qs):
 now+=2100
 req={**baseq,'action':'answer','round':rid,'position':i,'choice':secret['answer']};reqs.append(req)
 if i in (0,14):
  with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:responses=list(ex.map(lambda _:post('/api/daily-quiz',req,now),range(15)))
  assert all(c==200 for c,d in responses),responses;q=responses[0][1]
 else:
  c,q=post('/api/daily-quiz',req,now);assert c==200,(i,c,q)
 if i<14:assert q['position']==i+1 and 'score' not in q and 'answer' not in q
assert q['score']==15 and q['earned']==1000 and q['balance']==1176,q
assert post('/api/daily-quiz',reqs[-1],now)[1]['balance']==1176
assert post('/api/daily-quiz',start,now)[1]['completed']
# Another participant misses a question and never receives a partial award.
other,ow=wallet();o={'voter':other,'epoch':ow['epoch']};c,q=post('/api/daily-quiz',{**o,'action':'start'},now);assert c==200
with sqlite3.connect(paths[0]) as db:qq=json.loads(db.execute('SELECT questions FROM quiz_daily_rounds WHERE id=?',(q['round'],)).fetchone()[0])
for i,secret in enumerate(qq):
 now+=2100
 c,end=post('/api/daily-quiz',{**o,'action':'answer','round':q['round'],'position':i,'choice':(secret['answer']+1)%4 if i==0 else secret['answer']},now);assert c==200,(i,c,end)
assert end['score']==14 and end['earned']==0 and end['balance']==176,end
assert post('/api/daily-quiz',{**o,'action':'start'},now)[1]['completed']
late,lw=wallet();l={'voter':late,'epoch':lw['epoch']};c,q=post('/api/daily-quiz',{**l,'action':'start'},now);assert c==200
assert post('/api/daily-quiz',{**l,'action':'answer','round':q['round'],'position':0,'choice':0},stamp(10,15))[0]==409
assert post('/api/daily-quiz',{**l,'action':'start'},stamp(10,15))[0]==409
# Restore old snapshot without quiz records: currently used attempts must remain used.
r=requests.post(u+'/api/login',json={'password':'testpassword'},headers=base);assert r.status_code==200,r.text
admin={**base,'Cookie':r.headers['Set-Cookie'].split(';')[0]};backup=requests.get(u+'/api/admin/backup',headers=admin,timeout=30).json();assert len(backup['quizDaily'])>=3
stale={**backup,'quizDaily':[]};r=requests.post(u+'/api/admin/restore',json=stale,headers=admin,timeout=40);assert r.status_code==200,(r.status_code,r.text[:500]);c,w2=post('/api/coins/wallet',{'voter':v});assert w2['balance']==1176
c,again=post('/api/daily-quiz',{'voter':v,'epoch':w2['epoch'],'action':'start'},now);assert c==409 and again['used']
print('PASS: daily 15-minute boundary, 15 private questions, concurrent starts/answers and exactly one 1000 prize, zero for 14/15, expiry, balance and attempt survive backup/restore')
