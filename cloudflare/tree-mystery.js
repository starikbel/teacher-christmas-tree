let schemaPromise;
export async function ensureMystery(db){if(!schemaPromise)schemaPromise=db.batch([
 db.prepare('CREATE TABLE IF NOT EXISTS tree_mystery_clues (voter TEXT NOT NULL,day TEXT NOT NULL,created INTEGER NOT NULL,PRIMARY KEY(voter,day))'),
 db.prepare("CREATE TRIGGER IF NOT EXISTS tree_mystery_limit BEFORE INSERT ON tree_mystery_clues WHEN NOT EXISTS(SELECT 1 FROM tree_mystery_clues WHERE voter=NEW.voter AND day=NEW.day) AND (SELECT COUNT(*) FROM tree_mystery_clues WHERE voter=NEW.voter)>=7 BEGIN SELECT RAISE(ABORT,'MYSTERY_COMPLETE'); END")
 ]).catch(e=>{schemaPromise=null;throw e});await schemaPromise}
const reply=(x,status=200)=>new Response(JSON.stringify(x),{status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'}});
export async function mysteryHandle(req,db,{validVisitor,visitorHash}){
 let body=await req.json();if(!validVisitor(body?.voter)||!['status','collect'].includes(body.action))return reply({error:'Некорректный запрос'},400);
 await ensureMystery(db);let voter=await visitorHash(body.voter),now=Date.now(),day=new Date(now+10800000).toISOString().slice(0,10);
 if(body.action==='collect')try{await db.prepare('INSERT OR IGNORE INTO tree_mystery_clues(voter,day,created) VALUES(?,?,?)').bind(voter,day,now).run()}catch(e){if(!String(e).includes('MYSTERY_COMPLETE'))throw e}
 let rows=(await db.prepare('SELECT day FROM tree_mystery_clues WHERE voter=? ORDER BY day LIMIT 7').bind(voter).all()).results;
 return reply({ok:true,count:rows.length,collectedToday:rows.some(x=>x.day===day),complete:rows.length>=7,day});
}
