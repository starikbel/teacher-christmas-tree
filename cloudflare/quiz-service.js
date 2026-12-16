import {QUIZ_BANK} from './quiz-bank.js';
let quizSchemaPromise=null;
export async function ensureQuiz(db,ensureEconomy){
 await ensureEconomy(db);
 if(!quizSchemaPromise)quizSchemaPromise=db.batch([
  db.prepare("CREATE TABLE IF NOT EXISTS quiz_daily_attempts (voter TEXT NOT NULL,day TEXT NOT NULL,PRIMARY KEY(voter,day))"),
  db.prepare("CREATE TABLE IF NOT EXISTS quiz_daily_rounds (id TEXT PRIMARY KEY,voter TEXT NOT NULL,day TEXT NOT NULL,epoch INTEGER NOT NULL,started INTEGER NOT NULL,questions TEXT NOT NULL,position INTEGER NOT NULL DEFAULT 0 CHECK(position BETWEEN 0 AND 15),score INTEGER NOT NULL DEFAULT 0 CHECK(score BETWEEN 0 AND 15),UNIQUE(voter,day))"),
  db.prepare("CREATE TRIGGER IF NOT EXISTS quiz_daily_start BEFORE INSERT ON quiz_daily_rounds BEGIN SELECT CASE WHEN NEW.epoch<>(SELECT epoch FROM economy_meta WHERE id=1) THEN RAISE(ABORT,'QUIZ_STALE') END; SELECT CASE WHEN NOT EXISTS(SELECT 1 FROM coin_wallets WHERE voter=NEW.voter) THEN RAISE(ABORT,'NO_WALLET') END; SELECT CASE WHEN EXISTS(SELECT 1 FROM quiz_daily_attempts WHERE voter=NEW.voter AND day=NEW.day) THEN RAISE(ABORT,'QUIZ_USED') END; END"),
  db.prepare("CREATE TRIGGER IF NOT EXISTS quiz_daily_started AFTER INSERT ON quiz_daily_rounds BEGIN INSERT INTO quiz_daily_attempts(voter,day) VALUES(NEW.voter,NEW.day); END"),
  db.prepare("CREATE TRIGGER IF NOT EXISTS quiz_daily_winner_check BEFORE UPDATE OF position ON quiz_daily_rounds WHEN OLD.position=14 AND NEW.position=15 AND NEW.score=15 BEGIN SELECT CASE WHEN NEW.epoch<>(SELECT epoch FROM economy_meta WHERE id=1) THEN RAISE(ABORT,'QUIZ_STALE') END; SELECT CASE WHEN COALESCE((SELECT balance FROM coin_wallets WHERE voter=NEW.voter),0)>9007199254739991 THEN RAISE(ABORT,'COIN_BALANCE_LIMIT') END; END"),
  db.prepare("CREATE TRIGGER IF NOT EXISTS quiz_daily_winner AFTER UPDATE OF position ON quiz_daily_rounds WHEN OLD.position=14 AND NEW.position=15 AND NEW.score=15 BEGIN UPDATE coin_wallets SET balance=balance+1000 WHERE voter=NEW.voter; END")
 ]).catch(e=>{quizSchemaPromise=null;throw e});
 await quizSchemaPromise;
}
const response=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'}});
export function quizSchedule(now){let d=new Date(now+10800000),day=d.toISOString().slice(0,10),start=Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate(),10);return {day,start,end:start+900000,serverTime:now,active:now>=start&&now<start+900000}}
function rand(max){let limit=Math.floor(0x100000000/max)*max,a=new Uint32Array(1);do{crypto.getRandomValues(a)}while(a[0]>=limit);return a[0]%max}
function shuffle(items){let a=[...items];for(let i=a.length-1;i>0;i--){let j=rand(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
function questions(){let out=[];for(let level of [1,2,3])for(let row of shuffle(QUIZ_BANK.filter(x=>x[0]===level)).slice(0,5)){let options=shuffle([0,1,2,3]);out.push({question:row[1],options:options.map(i=>row[i+2]),answer:options.indexOf(0)})}if(out.length!==15)throw Error('QUIZ_BANK_TOO_SMALL');return out}
export async function quizHandle(req,db,{validVisitor,visitorHash,ensureEconomy,coinState}){
 let body=await req.json();if(!validVisitor(body?.voter)||!['status','start','answer'].includes(body.action))return response({error:'Некорректный запрос'},400);
 await ensureQuiz(db,ensureEconomy);let voter=await visitorHash(body.voter),now=Date.now(),schedule=quizSchedule(now),state=await coinState(db,voter);
 let get=()=>db.prepare('SELECT * FROM quiz_daily_rounds WHERE voter=? AND day=?').bind(voter,schedule.day).first();
 let row=await get(),used=!!(await db.prepare('SELECT day FROM quiz_daily_attempts WHERE voter=? AND day=?').bind(voter,schedule.day).first());
 function view(){let out={ok:true,schedule,used,completed:!!row&&row.epoch===state.epoch&&row.position===15,...state};if(row&&row.epoch===state.epoch&&row.position===15){out.score=row.score;out.earned=row.score===15?1000:0}else if(row&&row.epoch===state.epoch&&schedule.active){let q=JSON.parse(row.questions)[row.position];out.round=row.id;out.position=row.position;out.question=q.question;out.options=q.options}else if(row||used)out.expired=true;return out}
 if(body.action==='status')return response(view());
 if(!Number.isSafeInteger(body.epoch)||body.epoch!==state.epoch)return response({error:'Кошелёк обновился. Обновите страницу.',...state},409);
 if(!schedule.active)return response({error:'Викторина открыта только с 13:00 до 13:15 по Минску.',...view()},409);
 if(body.action==='start'){
  if(!row&&!used){let id=crypto.randomUUID(),q=JSON.stringify(questions());try{await db.prepare('INSERT INTO quiz_daily_rounds(id,voter,day,epoch,started,questions) VALUES(?,?,?,?,?,?)').bind(id,voter,schedule.day,state.epoch,now,q).run()}catch(e){if(!String(e).includes('QUIZ_USED')&&!String(e).includes('UNIQUE'))throw e}row=await get();used=!!row||!!(await db.prepare('SELECT day FROM quiz_daily_attempts WHERE voter=? AND day=?').bind(voter,schedule.day).first())}
  if(!row||row.epoch!==state.epoch)return response({error:'Сегодняшняя попытка уже использована.',...view()},409);return response(view());
 }
 if(typeof body.round!=='string'||!(/^[a-f0-9-]{36}$/i.test(body.round))||!Number.isInteger(body.position)||body.position<0||body.position>=15||!Number.isInteger(body.choice)||body.choice<0||body.choice>3)return response({error:'Некорректный ответ'},400);
 if(!row||row.id!==body.round||row.epoch!==state.epoch)return response({error:'Попытка недоступна.',...view()},409);
 if(row.position===body.position){let q=JSON.parse(row.questions)[row.position],correct=q.answer===body.choice?1:0;try{await db.prepare('UPDATE quiz_daily_rounds SET position=position+1,score=score+? WHERE id=? AND voter=? AND position=? AND epoch=(SELECT epoch FROM economy_meta WHERE id=1) AND ?>= ? AND ?< ?').bind(correct,row.id,voter,body.position,now,schedule.start,now,schedule.end).run()}catch(e){if(String(e).includes('COIN_BALANCE_LIMIT'))return response({error:'Невозможно начислить выигрыш: достигнут предел баланса.'},409);throw e}row=await get();state=await coinState(db,voter)}
 if(row.position<body.position||row.position>body.position+1)return response({error:'Вопрос уже изменился. Обновите викторину.',...view()},409);
 return response(view());
}
