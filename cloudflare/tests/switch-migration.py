"""Migrate a simulated pre-version database without modifying any production data."""
from pathlib import Path
import sqlite3,re
s=(Path(__file__).parent.parent/'src.js').read_text();part=s[s.index('async function ensureEconomy'):s.index('function snowTarget(')]
db=sqlite3.connect(':memory:')
db.execute('CREATE TABLE coin_wallets (voter TEXT PRIMARY KEY,balance INTEGER NOT NULL DEFAULT 0 CHECK(balance>=0))')
db.execute("INSERT INTO coin_wallets VALUES('old-browser',400)")
db.execute('CREATE TABLE tree_light_events (request_id TEXT PRIMARY KEY,voter TEXT NOT NULL,epoch INTEGER NOT NULL,created INTEGER NOT NULL,expires INTEGER NOT NULL,name TEXT NOT NULL)')
db.execute("INSERT INTO tree_light_events VALUES('existing','old-browser',1,100,300100,'Гость')")
for statement in re.findall(r'db\.prepare\("([^"]+)"\)',part):db.execute(statement)
assert db.execute("SELECT balance FROM coin_wallets WHERE voter='old-browser'").fetchone()==(400,)
assert db.execute("SELECT request_id FROM tree_light_events").fetchone()==('existing',)
assert db.execute('SELECT version FROM tree_light_version').fetchone()==(1,)
db.execute("INSERT INTO tree_light_events VALUES('next','old-browser',1,300100,600100,'Гость')")
assert db.execute("SELECT balance FROM coin_wallets WHERE voter='old-browser'").fetchone()==(300,)
assert db.execute('SELECT version FROM tree_light_version').fetchone()==(2,)
db.execute("DELETE FROM tree_light_events WHERE request_id='next'")
assert db.execute('SELECT version FROM tree_light_version').fetchone()==(3,)
print('PASS: version schema migration preserves existing wallet/event, increments on insert/delete')
