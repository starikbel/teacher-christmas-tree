from pathlib import Path
import sqlite3,re,tempfile,concurrent.futures
src=(Path(__file__).parent.parent/'src.js').read_text();section=src[src.index('async function ensureEconomy('):src.index('function snowTarget(')]
with tempfile.TemporaryDirectory() as directory:
 path=directory+'/db';db=sqlite3.connect(path)
 for sql in re.findall(r'db\.prepare\("([^"]+)"\)',section):db.execute(sql)
 db.executemany('INSERT INTO coin_wallets(voter,balance) VALUES(?,?)',[('a',250),('b',250),('poor',99)]);db.commit();db.close()
 def charge(values):
  db=sqlite3.connect(path,timeout=10)
  try:db.execute('INSERT INTO scene_light_spends VALUES(?,?,?,?)',values);db.commit();return 'ok'
  except sqlite3.IntegrityError as e:return str(e)
  finally:db.close()
 with concurrent.futures.ThreadPoolExecutor(2) as pool:r=list(pool.map(charge,[('x','a',1,0),('y','b',1,0)]))
 assert sorted(r)==['SCENE_ALREADY_DARK','ok'],r
 db=sqlite3.connect(path);assert db.execute('SELECT dark,revision FROM scene_light_state').fetchone()==(1,1);assert db.execute('SELECT SUM(balance) FROM coin_wallets').fetchone()==(499,)
 winner=db.execute('SELECT request_id,voter FROM scene_light_spends').fetchone();db.execute('UPDATE scene_light_state SET dark=0,revision=revision+1');db.commit();db.close()
 assert charge((winner[0],winner[1],1,0)).startswith('UNIQUE constraint failed')
 assert charge(('p','poor',1,0))=='COIN_INSUFFICIENT'
 assert charge(('s','a',0,0))=='COIN_STALE'
 assert charge(('z','b',1,0))=='ok'
 db=sqlite3.connect(path);assert db.execute('SELECT dark,revision FROM scene_light_state').fetchone()==(1,3);assert db.execute('SELECT SUM(balance) FROM coin_wallets').fetchone()==(399,)
 # Model server time reaching the five-minute deadline: no recurring writes are needed.
 expiry=db.execute('SELECT expires FROM scene_light_deadline').fetchone()[0];assert expiry==300000
 effective=db.execute('SELECT CASE WHEN s.dark=1 AND d.expires>? THEN 1 ELSE 0 END FROM scene_light_state s JOIN scene_light_deadline d ON s.id=d.id',(expiry,)).fetchone()[0];assert effective==0
 db.commit();db.close();assert charge(('next','a',1,expiry))=='ok'
 db=sqlite3.connect(path);assert db.execute('SELECT expires FROM scene_light_deadline').fetchone()[0]==expiry+300000
 assert "if(b?.dark!==false)" in src and 'DELETE FROM scene_light_spends' in src
 print('PASS: paid darkening, atomic debit, concurrency, replay, poor wallet, stale epoch, free-on only')
