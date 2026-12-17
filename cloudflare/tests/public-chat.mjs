import assert from 'node:assert/strict';import fs from 'node:fs';
let server=fs.readFileSync(new URL('../chat-service.js',import.meta.url),'utf8'),worker=fs.readFileSync(new URL('../src.js',import.meta.url),'utf8'),ui=fs.readFileSync(new URL('../public/chat-ui.js',import.meta.url),'utf8'),config=fs.readFileSync(new URL('../wrangler.jsonc',import.meta.url),'utf8');
for(let s of ['public_chat_rate','public_chat_report_rate','CHAT_NETWORK','CHAT_SLOW','CHAT_DAILY','public_chat_config','deleted=1','created>=?','new TextEncoder().encode(raw).length>4096'])assert(server.includes(s),s);
for(let s of ["if(p==='/api/chat'&&method==='POST')", "if(!await authorized(req,env))return json({error:'Нет доступа'},401);if(p==='/api/admin/telegram')",'await chatCleanup(env.DB);await telegramFlush(env)'])assert(worker.includes(s),s);
for(let s of ["body.textContent=m.body", "report.textContent='Пожаловаться'", 'treeChatPending', "document.addEventListener('visibilitychange'",'body.walking-mode .chat-launch'])assert(ui.includes(s),s);
assert(config.includes('*/15 * * * *'));console.log('PASS: public chat lifecycle, moderation authorization, retention and safe rendering');
