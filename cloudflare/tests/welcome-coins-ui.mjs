import fs from 'node:fs';import vm from 'node:vm';import assert from 'node:assert/strict';
const html=fs.readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
const init=html.match(/let voter=localStorage\.getItem\('treeVoter'\);[^\n]+/)[0];
const load=html.match(/async function loadCoins\(\)\{[^\n]+/)[0];
let store=new Map(),requests=[],notices=[],fail=true,ctx={localStorage:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)},crypto:{randomUUID:()=> 'new-browser-id'},Number,showCoinNotice:(n)=>notices.push(n),setCoinState(){},fetch:async(_p,o)=>{requests.push(JSON.parse(o.body));if(fail)throw Error('offline');return {ok:true,json:async()=>({balance:176,epoch:1,welcomeAward:176})}}};
vm.createContext(ctx);vm.runInContext(init+'\n'+load,ctx);await assert.rejects(ctx.loadCoins());assert.equal(store.get('treeWelcomePending'),'new-browser-id');fail=false;await ctx.loadCoins();assert.equal(requests[1].newVisitor,true);assert.equal(store.has('treeWelcomePending'),false);assert.deepEqual(notices,[176]);
let existing=new Map([['treeVoter','existing-browser-id']]),c={localStorage:{getItem:k=>existing.get(k)||null,setItem:(k,v)=>existing.set(k,v)},crypto:{randomUUID:()=>{throw Error('must not create new id')}}};vm.createContext(c);vm.runInContext(init,c);assert(!existing.has('treeWelcomePending'));
console.log('PASS: only new browser requests the grant, retries preserve pending request');
