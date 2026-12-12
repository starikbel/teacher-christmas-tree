"""Isolated SQLite regression for the actual economy initialization statements."""
from pathlib import Path
import re, sqlite3
src=(Path(__file__).parent.parent/'src.js').read_text()
section=src[src.index('async function ensureEconomy('):src.index('function minskToday()')]
db=sqlite3.connect(':memory:')
# Simulate the previous production rule; migration must remove it.
db.execute('CREATE TABLE coin_rounds (id TEXT PRIMARY KEY,voter TEXT NOT NULL,epoch INTEGER NOT NULL,started INTEGER NOT NULL,completed INTEGER NOT NULL DEFAULT 0,day TEXT,score INTEGER)')
db.execute('CREATE TRIGGER coin_round_award AFTER UPDATE OF completed ON coin_rounds BEGIN SELECT 1; END')
for sql in re.findall(r'db\.prepare\("([^"]+)"\)',section): db.execute(sql)
assert not db.execute("SELECT 1 FROM sqlite_master WHERE name='coin_round_award'").fetchone()
def finish(ident,points):
 db.execute('INSERT INTO coin_rounds(id,voter,epoch,started) VALUES(?,?,1,0)',(ident,'test'))
 db.execute("UPDATE coin_rounds SET completed=1,score=?,day='2026-12-01' WHERE id=?",(points,ident))
 return db.execute('SELECT amount,remainder FROM coin_snow_awards WHERE round_id=?',(ident,)).fetchone()
assert finish('a',6)==(0,6)
assert finish('b',9)==(1,5)
assert finish('c',25)==(3,0)
assert db.execute("SELECT balance FROM coin_wallets WHERE voter='test'").fetchone()==(4,)
db.execute("UPDATE coin_rounds SET completed=1 WHERE id='c'")
assert db.execute("SELECT balance FROM coin_wallets WHERE voter='test'").fetchone()==(4,)
assert 'coinSnowProgress' in src and "DELETE FROM coin_snow_progress" in src
print('PASS: migration, 10:1, carried remainder, independent rounds, no double award, backup/reset hooks')
