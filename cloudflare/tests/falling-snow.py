# Isolated SQLite: migration and atomic concurrent falling-prize awards.
import concurrent.futures, os, re, sqlite3, tempfile, time, uuid
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'src.js').read_text()
section=source.split('async function ensureFallingPrize(db)',1)[1].split('function minerTargets',1)[0]
sql=re.findall(r'db\.prepare\("([^"]+)"\)',section)
with tempfile.TemporaryDirectory() as td:
 path=os.path.join(td,'isolated.sqlite');c=sqlite3.connect(path)
 c.executescript('CREATE TABLE economy_meta(id INTEGER PRIMARY KEY,epoch INTEGER NOT NULL); INSERT INTO economy_meta VALUES(1,1); CREATE TABLE coin_wallets(voter TEXT PRIMARY KEY,balance INTEGER NOT NULL);')
 for x in sql:c.execute(x)
 c.executemany('INSERT INTO coin_wallets VALUES(?,176)',[(str(i),) for i in range(100)]);c.commit();c.close()
 now=int(time.time()*1000)
 def attempt(i):
  c=sqlite3.connect(path,timeout=30)
  try:
   row=c.execute('INSERT INTO coin_falling_prizes(round_id,request_id,voter,epoch,claimed) SELECT ?,?,?,?,? WHERE NOT EXISTS (SELECT 1 FROM coin_falling_prizes WHERE round_id=?) ON CONFLICT DO NOTHING RETURNING round_id',(123,str(uuid.uuid4()),str(i),1,now,-1)).fetchone();c.commit();return bool(row)
  finally:c.close()
 with concurrent.futures.ThreadPoolExecutor(max_workers=32) as pool:results=list(pool.map(attempt,range(100)))
 assert sum(results)==1,results
 c=sqlite3.connect(path);assert c.execute('SELECT sum(balance) FROM coin_wallets').fetchone()[0]==100*176+30
 voter=c.execute('SELECT voter FROM coin_falling_prizes WHERE round_id=123').fetchone()[0]
 assert c.execute('SELECT amount FROM coin_falling_amounts WHERE round_id=123').fetchone()==(30,)
 for n in [124,125]:c.execute('INSERT INTO coin_falling_prizes VALUES(?,?,?,?,?)',(n,str(uuid.uuid4()),voter,1,now))
 try:c.execute('INSERT INTO coin_falling_prizes VALUES(?,?,?,?,?)',(126,str(uuid.uuid4()),voter,1,now));raise AssertionError('fourth allowed')
 except sqlite3.IntegrityError as e:assert 'FALLING_DAILY_LIMIT' in str(e)
 assert c.execute('SELECT balance FROM coin_wallets WHERE voter=?',(voter,)).fetchone()[0]==266
 c.execute('UPDATE economy_meta SET epoch=2');c.commit()
 try:c.execute('INSERT INTO coin_falling_prizes VALUES(?,?,?,?,?)',(127,str(uuid.uuid4()),'99',1,now));raise AssertionError('stale epoch accepted')
 except sqlite3.IntegrityError as e:assert 'COIN_STALE' in str(e)
 print('PASS: one winner across 100 concurrent requests, 30 coins, three per day and stale epoch rejected')
