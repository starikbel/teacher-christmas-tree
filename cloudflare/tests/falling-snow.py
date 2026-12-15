import concurrent.futures, os, re, sqlite3, tempfile, uuid
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'src.js').read_text()
section=source.split('async function ensureFallingPrize(db)',1)[1].split('function snowTarget',1)[0]
sql=re.findall(r'db\.prepare\("([^"]+)"\)',section)
assert len(sql)==3
with tempfile.TemporaryDirectory() as td:
 path=os.path.join(td,'isolated.sqlite')
 c=sqlite3.connect(path)
 c.executescript('CREATE TABLE economy_meta(id INTEGER PRIMARY KEY,epoch INTEGER NOT NULL); INSERT INTO economy_meta VALUES(1,1); CREATE TABLE coin_wallets(voter TEXT PRIMARY KEY,balance INTEGER NOT NULL);')
 for x in sql:c.execute(x)
 c.executemany('INSERT INTO coin_wallets VALUES(?,176)',[(str(i),) for i in range(100)])
 c.commit(); c.close()
 def attempt(i):
  c=sqlite3.connect(path,timeout=30)
  try:
   row=c.execute('INSERT INTO coin_falling_prizes(round_id,request_id,voter,epoch,claimed) VALUES(?,?,?,?,?) ON CONFLICT DO NOTHING RETURNING round_id',(123,str(uuid.uuid4()),str(i),1,0)).fetchone();c.commit();return bool(row)
  finally:c.close()
 with concurrent.futures.ThreadPoolExecutor(max_workers=32) as pool: results=list(pool.map(attempt,range(100)))
 assert sum(results)==1,results
 c=sqlite3.connect(path); assert c.execute('SELECT sum(balance) FROM coin_wallets').fetchone()[0]==100*176+500
 voter,request=c.execute('SELECT voter,request_id FROM coin_falling_prizes').fetchone()
 assert c.execute('INSERT INTO coin_falling_prizes VALUES(?,?,?,?,?) ON CONFLICT DO NOTHING RETURNING round_id',(123,request,voter,1,0)).fetchone() is None
 assert c.execute('SELECT balance FROM coin_wallets WHERE voter=?',(voter,)).fetchone()[0]==676
 c.execute('UPDATE economy_meta SET epoch=2');c.commit()
 try:c.execute('INSERT INTO coin_falling_prizes VALUES(?,?,?,?,?)',(124,str(uuid.uuid4()),voter,1,0));raise AssertionError('stale epoch accepted')
 except sqlite3.IntegrityError as e:assert 'COIN_STALE' in str(e)
 assert c.execute('INSERT INTO coin_falling_prizes VALUES(?,?,?,?,?) ON CONFLICT DO NOTHING RETURNING round_id',(123,str(uuid.uuid4()),voter,2,0)).fetchone() is None
 assert c.execute('SELECT balance FROM coin_wallets WHERE voter=?',(voter,)).fetchone()[0]==676
 print('PASS: 100 concurrent attempts, exactly one 500-coin award, retry and reset safety (isolated SQLite)')
