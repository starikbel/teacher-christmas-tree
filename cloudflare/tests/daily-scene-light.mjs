import fs from 'node:fs';import assert from 'node:assert/strict';import vm from 'node:vm';
let html=fs.readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
let start=html.indexOf("let giftDayKey=''"),end=html.indexOf('async function syncAdventClock()',start);assert(start>0&&end>start);
let now=Date.UTC(2026,11,9,12),resets=0;let gifts=Array.from({length:14},()=>({userData:{gift:{body:{material:{emissive:{setHex:()=>resets++}}},lid:{material:{emissive:{setHex:()=>resets++}}}}}}));let ctx={adventNow:()=>now,gifts};vm.createContext(ctx);vm.runInContext(html.slice(start,end),ctx);
let d1=Array.from(ctx.dailyGiftOrder());assert.equal(new Set(d1).size,14);assert.equal(resets,28);assert.deepEqual(Array.from(ctx.dailyGiftOrder()),d1);assert.equal(resets,28);
let idx=[ctx.adventGiftIndex(),ctx.minerGiftIndex(),ctx.lightGiftIndex(),ctx.sceneGiftIndex()];assert.equal(new Set(idx).size,4);assert(idx.every(x=>x>=0&&x<14));
now=Date.UTC(2026,11,9,20,59,59);assert.deepEqual(Array.from(ctx.dailyGiftOrder()),d1);now=Date.UTC(2026,11,9,21,0,0);let d2=Array.from(ctx.dailyGiftOrder());assert.notDeepEqual(d1,d2);assert.equal(resets,56);
assert(html.includes("sceneDimAmount+=((sceneLightDark?1:0)"));assert(html.includes('bulb.visible=treeLit||ambientGlow'));assert(html.includes("fetch('/api/scene-light'"));
console.log('PASS: daily deterministic permutation, Minsk midnight, unique gift types, shared scene control and dark-mode garland');
