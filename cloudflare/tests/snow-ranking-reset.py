"""Check the exact reset scope in an isolated in-memory database."""
from pathlib import Path
import sqlite3
src=(Path(__file__).parent.parent/'src.js').read_text(encoding='utf8')
handler=src.split("if(p==='/api/admin/economy/reset'",1)[1].split('// Compression reads',1)[0]
query="DELETE FROM settings WHERE key GLOB 'snow_hits:[0-9]*' AND substr(key,11) NOT GLOB '*[^0-9]*'"
assert query in handler and "body?.confirm!=='СБРОСИТЬ'" in handler
html=(Path(__file__).parent.parent/'public/index.html').read_text(encoding='utf8')
assert 'монетки и рейтинг снежков?' in html
conn=sqlite3.connect(':memory:');conn.execute('CREATE TABLE settings(key TEXT PRIMARY KEY,value TEXT)')
conn.executemany('INSERT INTO settings VALUES (?,?)',[('snow_hits:1','5'),('snow_hits:27','99'),('snow_hits:1x','keep'),('snow_hits:','keep'),('event','keep'),('thresholds','keep'),('video_mute:1:0','keep')])
conn.execute(query)
assert dict(conn.execute('SELECT key,value FROM settings'))=={'snow_hits:1x':'keep','snow_hits:':'keep','event':'keep','thresholds':'keep','video_mute:1:0':'keep'}
print('PASS: only numeric snow ranking counters reset; event, thresholds, video settings and other keys retained')
