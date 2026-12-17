import fs from 'node:fs';import vm from 'node:vm';import assert from 'node:assert/strict';
const html=fs.readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
const code=html.slice(html.indexOf('function showFallingPrize(){'),html.indexOf('setInterval(showFallingPrize,500)'));
assert(code.startsWith('function showFallingPrize(){'));
async function snow(reply){let notices=[],toasts=[],button;const ctx={document:{hidden:false,body:{append(x){button=x}},createElement(){return {style:{setProperty(){}},setAttribute(){},remove(){},disabled:false}}},fallingRemaining:3,adventNow:()=>960001,fallingSettingsAt:()=>({anchor:0,interval:2,duration:30}),fallingShownRound:-1,fallingBusy:false,fallingLastShownAt:0,fallingButton:null,sessionStorage:{setItem(){}},Date,Math,Number,crypto:{randomUUID:()=> 'test-id'},voter:'test',coinEpoch:1,loadCoins:async()=>{},setCoinState(){},setTimeout:()=>1,clearTimeout(){},fetch:async()=>reply,showCoinNotice:(...args)=>notices.push(args),showVoteToast:x=>toasts.push(x)};vm.runInNewContext(code+';showFallingPrize()',ctx);assert(button);await button.onclick({preventDefault(){},stopPropagation(){}});return {notices,toasts}}
let success=await snow({ok:true,json:async()=>({earned:30,balance:200})});assert.deepEqual(success.notices,[[30,'снежок']]);assert.deepEqual(success.toasts,[]);
let error=await snow({ok:false,json:async()=>({error:'Снежок уже поймали'})});assert.equal(error.notices.length,0);assert.deepEqual(error.toasts,['Снежок уже поймали']);
let empty=await snow({ok:true,json:async()=>({earned:0})});assert.equal(empty.notices.length,0);assert.equal(empty.toasts.length,1);
for(const s of ["!$('#minerModal').classList.contains('open')", "!$('#chestModal').classList.contains('open')", "!$('#goldenModal').classList.contains('open')", "!$('#gameResult').classList.contains('hidden')"])assert(html.includes(s),s);
console.log('PASS: one snow reward notification; game results and errors avoid duplicate toasts');
