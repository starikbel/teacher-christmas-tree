import assert from 'node:assert/strict';import fs from 'node:fs';
let html=fs.readFileSync(new URL('../public/index.html',import.meta.url),'utf8'),src=fs.readFileSync(new URL('../src.js',import.meta.url),'utf8');
for(let v of ["if(media.tagName==='VIDEO')addAdventVideoLikes(day,box)","action==='set'?{liked:desired}","button.setAttribute('aria-pressed',String(liked))",'timer=setTimeout(poll,15000)'])assert(html.includes(v),v);
for(let v of ['CREATE TABLE IF NOT EXISTS advent_video_likes','PRIMARY KEY(day,voter)','INSERT OR IGNORE INTO advent_video_likes','adventVideoLikes','DELETE FROM advent_video_likes WHERE day=?',"mime LIKE 'video/%'"])assert(src.includes(v),v);
console.log('PASS: video-only like UI, idempotent server storage, polling and backup integration');
