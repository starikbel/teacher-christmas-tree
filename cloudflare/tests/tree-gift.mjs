import fs from 'node:fs';import assert from 'node:assert/strict';import vm from 'node:vm';
const html=fs.readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
const footer=html.slice(html.indexOf('<footer class="foot">'),html.indexOf('</footer>'));
assert(!footer.includes('id="treeSwitch"'));assert(html.includes('id="treeLightModal"'));assert(html.includes('function lightGiftIndex(){return dailyGiftOrder().indexOf(4)}'));assert(html.includes('updateLightGiftGlow(now)'));
const source=html.match(/function openGift\(gift\)\{[^\n]+/)[0];let called=[];
const ctx={sceneGiftIndex:()=>5,openSceneLightModal:()=>called.push('scene'),editing:false,gameActive:false,adventOpening:false,document:{querySelector:()=>null},adventGiftIndex:()=>2,minerGiftIndex:()=>3,lightGiftIndex:()=>4,startAdventOpening:(gift,open)=>{called.push('animation');if(open)open();else called.push('calendar')},openMiner:()=>called.push('miner'),finishGift:()=>called.push('finish'),openTreeLightModal:()=>called.push('light'),activeGift:null,makeGiftSurprise:()=>{},performance};vm.createContext(ctx);vm.runInContext(source,ctx);
for(const [i,want] of [[2,'calendar'],[3,'miner'],[4,'light'],[5,'scene']]){called=[];ctx.openGift({userData:{gift:{index:i}}});assert.deepEqual(called,['animation',want],`${i} ${called}`)}
ctx.gameActive=true;called=[];ctx.openGift({userData:{gift:{index:4}}});assert.equal(called.length,0);
assert(html.includes("$('#treeLightClose').onclick=closeTreeLightModal"));assert(html.includes("e.key==='Escape'"));assert(html.includes('/api/tree-lights/activate'));
console.log('PASS: switch only inside dialog, dedicated highlighted gift, calendar and miner remain distinct, modal close and server action');
