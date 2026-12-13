"""Test actual trigger SQL using isolated SQLite, never production data."""
from pathlib import Path
import sqlite3,re,tempfile,concurrent.futures
s=(Path(__file__).parent.parent/'src.js').read_text(); section=s[s.index('async function ensureEconomy('):s.index('function snowTarget(')]
with tempfile.TemporaryDirectory() as d:
 path=d+'/test.db'; db=sqlite3.connect(path)
 for sql in re.findall(r'db\.prepare\("([^"]+)"\)',section): db.execute(sql)
 db.executemany('INSERT INTO coin_wallets(voter,balance) VALUES(?,?)',[('one',200),('two',200),('poor',99)]);db.commit();db.close()
 def attempt(id,voter,epoch,created):
  db=sqlite3.connect(path,timeout=10)
  try:
   db.execute('INSERT INTO tree_light_events VALUES(?,?,?,?,?,?)',(id,voter,epoch,created,created+300000,'Гость Ёжик'));db.commit();return 'ok'
  except sqlite3.IntegrityError as e:return str(e)
  finally:db.close()
 with concurrent.futures.ThreadPoolExecutor(2) as pool:
  r=list(pool.map(lambda x:attempt(*x),[('a','one',1,1000),('b','two',1,1000)]))
 assert sorted(r)==['LIGHT_ACTIVE','ok'],r
 db=sqlite3.connect(path);balances=dict(db.execute('SELECT voter,balance FROM coin_wallets'));assert sum(balances.values())==399,balances
 assert attempt('c','poor',1,301001)=='COIN_INSUFFICIENT'
 assert attempt('d','one',0,301001)=='COIN_STALE'
 winner=db.execute('SELECT request_id,voter FROM tree_light_events').fetchone();db.close()
 assert attempt(winner[0],winner[1],1,301001).startswith('UNIQUE constraint failed')
 assert attempt('e','two',1,301001)=='ok'
 db=sqlite3.connect(path);assert db.execute('SELECT count(*) FROM tree_light_events').fetchone()[0]==2
 assert db.execute('SELECT sum(balance) FROM coin_wallets').fetchone()[0]==299
 assert "DELETE FROM tree_light_events" in s and "serverTime:now" in s
 print('PASS concurrent activation, atomic debit, replay, insufficient funds, stale epoch, expiry, reset hook')
