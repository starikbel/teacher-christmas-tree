// Cosmetic-only adventure: no coin awards or spend operations.
let schemaPromise=null;
export async function ensureWalkAdventure(db,ensureEconomy){await ensureEconomy(db);if(!schemaPromise)schemaPromise=db.batch([
 db.prepare("CREATE TABLE IF NOT EXISTS walk_adventure (voter TEXT NOT NULL,kind TEXT NOT NULL CHECK(kind IN ('mitten','bell','candy','treat','trail','rare')),day TEXT NOT NULL,progress INTEGER NOT NULL CHECK(progress BETWEEN 1 AND 5),PRIMARY KEY(voter,kind,day))"),
 db.prepare("CREATE INDEX IF NOT EXISTS walk_rare_rounds ON coin_rounds(voter,completed)"),
 db.prepare("CREATE INDEX IF NOT EXISTS walk_rare_miner ON coin_miner_rounds(voter,completed)"),
 db.prepare("CREATE INDEX IF NOT EXISTS walk_rare_chest ON coin_chest_rounds(voter)"),
 db.prepare("CREATE TABLE IF NOT EXISTS walk_treat_feed (voter TEXT PRIMARY KEY,id TEXT NOT NULL,created INTEGER NOT NULL)"),
 db.prepare("CREATE INDEX IF NOT EXISTS walk_treat_recent ON walk_treat_feed(created)"),
 db.prepare("CREATE TRIGGER IF NOT EXISTS walk_adventure_treat_check BEFORE INSERT ON walk_adventure WHEN NEW.kind='treat' AND NOT EXISTS(SELECT 1 FROM walk_adventure WHERE voter=NEW.voter AND kind='candy' AND day='permanent') BEGIN SELECT RAISE(ABORT,'NO_CANDY'); END")
]).catch(e=>{schemaPromise=null;throw e});await schemaPromise}
const reply=(d,status=200)=>new Response(JSON.stringify(d),{status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'}});
export async function walkAdventureHandle(req,db,{validVisitor,visitorHash,ensureEconomy,festiveName}){
 let b=await req.json();if(!validVisitor(b?.voter)||!['status','find','trail','treat'].includes(b.action))return reply({error:'Некорректный запрос'},400);
 if(b.action==='find'&&!['mitten','bell','candy'].includes(b.kind)||b.action==='trail'&&(!Number.isInteger(b.step)||b.step<1||b.step>5))return reply({error:'Некорректное действие'},400);
 await ensureWalkAdventure(db,ensureEconomy);let voter=await visitorHash(b.voter),now=Date.now(),day=new Date(now+10800000).toISOString().slice(0,10);
 if(b.action==='find')await db.prepare("INSERT OR IGNORE INTO walk_adventure(voter,kind,day,progress) VALUES(?,?,'permanent',1)").bind(voter,b.kind).run();
 if(b.action==='trail')await db.prepare("INSERT INTO walk_adventure(voter,kind,day,progress) SELECT ?,'trail',?,? WHERE ?=1 OR EXISTS(SELECT 1 FROM walk_adventure WHERE voter=? AND kind='trail' AND day=? AND progress=?-1) ON CONFLICT(voter,kind,day) DO UPDATE SET progress=excluded.progress WHERE walk_adventure.progress=excluded.progress-1").bind(voter,day,b.step,b.step,voter,day,b.step).run();
 if(b.action==='treat')try{await db.batch([db.prepare("INSERT OR IGNORE INTO walk_adventure(voter,kind,day,progress) VALUES(?,'treat','permanent',1)").bind(voter),db.prepare("INSERT OR IGNORE INTO walk_treat_feed(voter,id,created) SELECT ?,lower(hex(randomblob(16))),? WHERE EXISTS(SELECT 1 FROM walk_adventure WHERE voter=? AND kind='treat' AND day='permanent')").bind(voter,now,voter)])}catch(e){if(String(e).includes('NO_CANDY'))return reply({error:'Сначала найдите конфету возле ёлки.'},409);throw e}
 await db.prepare("INSERT OR IGNORE INTO walk_adventure(voter,kind,day,progress) SELECT ?,'rare','permanent',1 WHERE EXISTS(SELECT 1 FROM coin_rounds WHERE voter=? AND completed=1) OR EXISTS(SELECT 1 FROM coin_miner_rounds WHERE voter=? AND completed=1) OR EXISTS(SELECT 1 FROM coin_chest_rounds WHERE voter=?)").bind(voter,voter,voter,voter).run();
 let [permanent,today,stats]=await db.batch([
  db.prepare("SELECT kind FROM walk_adventure WHERE voter=? AND day='permanent'").bind(voter),
  db.prepare("SELECT progress FROM walk_adventure WHERE voter=? AND kind='trail' AND day=?").bind(voter,day),
  db.prepare("SELECT COUNT(*) AS count FROM walk_adventure WHERE voter=? AND kind='trail' AND progress=5").bind(voter)
 ]);let found=permanent.results.map(x=>x.kind),event=null;if(b.action==='treat'){let row=await db.prepare('SELECT id,created FROM walk_treat_feed WHERE voter=?').bind(voter).first();if(row&&now-row.created<65000)event={id:row.id,created:row.created,kind:'treat',choice:0,name:festiveName(voter)}}return reply({ok:true,day,serverTime:now,event,found:found.filter(x=>['mitten','bell','candy'].includes(x)),treated:found.includes('treat'),trail:today.results[0]?.progress||0,completedTrails:stats.results[0]?.count||0,rareOutfit:found.includes('rare')});
}
