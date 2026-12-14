"""Exercise the actual one-time wallet insert against isolated SQLite only."""
from pathlib import Path
import sqlite3, tempfile, concurrent.futures
src=(Path(__file__).parent.parent/'src.js').read_text()
sql='INSERT INTO coin_wallets(voter,balance) VALUES(?,?) ON CONFLICT(voter) DO NOTHING RETURNING balance'
assert sql in src and 'body.newVisitor===true?176:0' in src
with tempfile.TemporaryDirectory() as folder:
 path=folder+'/coins.db'
 with sqlite3.connect(path) as db:db.execute('CREATE TABLE coin_wallets(voter TEXT PRIMARY KEY, balance INTEGER NOT NULL)')
 def request(voter,amount):
  with sqlite3.connect(path,timeout=10) as db:
   inserted=db.execute(sql,(voter,amount)).fetchone()
   return inserted[0] if inserted else 0
 with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool: awards=list(pool.map(lambda _:request('new',176),range(30)))
 assert sum(awards)==176
 with sqlite3.connect(path) as db:db.execute("UPDATE coin_wallets SET balance=balance-2 WHERE voter='new'")
 assert request('new',176)==0
 assert request('old',0)==0 and request('old',176)==0
 with sqlite3.connect(path) as db:assert dict(db.execute('SELECT voter,balance FROM coin_wallets'))=={'new':174,'old':0}
print('PASS: one-time welcome grant, retries, concurrency, spending and existing wallet preservation')
