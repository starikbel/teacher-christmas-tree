import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';import {File as NodeFile,Blob} from 'node:buffer';import vm from 'node:vm';
let s=readFileSync(new URL('../public/index.html',import.meta.url),'utf8'),code=s.slice(s.indexOf('async function compressStoredVideo('),s.indexOf('function renderEditors(')).replace("await import('/video-optimizer.js')",'mockModule');
async function testCase(mode){let status={},calls=[],original=new Blob([new Uint8Array(1000)],{type:'video/mp4'}),output=new NodeFile([new Uint8Array(mode==='larger'?1200:400)],'small.mp4',{type:'video/mp4'}),confirmed=false;
 let c={File:NodeFile,FormData,siteConfirm:()=>{confirmed=true;return mode!=='decline'},mockModule:{prepareOptimizedVideo:async(f,opts)=>{assert.equal(f.size,1000);assert.equal(opts.compressedOnly,true);return mode==='cancel'?null:output}},fetch:async(path,options)=>{calls.push({path,options});if(calls.length===1)return {ok:true,headers:{get:()=> 'hash-original'},blob:async()=>original};return {ok:mode!=='fail',json:async()=>mode==='fail'?{error:'Видео изменилось'}:{originalBytes:1000,compressedBytes:400}}}};
 vm.createContext(c);vm.runInContext(code,c);let result;try{result=await c.compressStoredVideo('/path',status)}catch(e){result=e.message}return {result,status,calls,confirmed}}
let x=await testCase('success');assert.equal(x.result,true);assert.equal(x.calls.length,2);assert.equal(x.calls[1].options.body.get('version'),'hash-original');assert(x.status.textContent.includes('Исходник заменён'));
x=await testCase('cancel');assert.equal(x.result,false);assert.equal(x.calls.length,1);assert(!x.confirmed);
x=await testCase('larger');assert.equal(x.result,false);assert.equal(x.calls.length,1);assert(!x.confirmed);
x=await testCase('decline');assert.equal(x.result,false);assert.equal(x.calls.length,1);assert(x.confirmed);
x=await testCase('fail');assert.equal(x.result,'Видео изменилось');assert.equal(x.calls.length,2);
console.log('PASS: original preserved on cancel, larger result, rejection and stale upload; replacement requires confirmation');
for(let [status,body,expected] of [[401,{error:'Нет доступа'},'Сессия администратора'],[404,{error:'Видео не найдено'},'Видео не найдено'],[503,{},'код 503']]){
 let context={File:NodeFile,FormData,fetch:async()=>({ok:false,status,json:async()=>body}),mockModule:{},siteConfirm:()=>false};vm.createContext(context);vm.runInContext(code,context);await assert.rejects(()=>context.compressStoredVideo('/path',{}),e=>e.message.includes(expected)&&e.message.includes('Исходник сохранён'));
}
console.log('PASS: clear login, missing-video and server-error messages without changing the source');
