import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
const html=readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
const source=html.slice(html.indexOf('function welcomeSeen()'),html.indexOf('refresh().then(()=>{let raw='));
assert(source.includes('buildSnowman()'),'welcome must use existing snowman model');
assert(!source.includes('welcomeEntries()'),'old portrait introduction removed');
function fixture({voice=true}={}){
 let now=0,queue=new Map(),seq=0,spoken=[],events={},els={};
 for(const id of ['welcomeIntro','welcomeSpeech','welcomeSkip','welcomeQuiet','welcomeReplay']){
  let classes=new Set();els[id]={hidden:false,disabled:false,textContent:'',isConnected:true,classList:{add:x=>classes.add(x),remove:x=>classes.delete(x),contains:x=>classes.has(x)},focus(){doc.activeElement=this}};
 }
 let doc={hidden:false,activeElement:null,body:{classList:{add(){},remove(){}}},querySelector:()=>null,addEventListener:(name,fn)=>events[name]=fn};
 let timers=(fn,ms)=>{let id=++seq;queue.set(id,{fn,at:now+ms});return id};
 let speech={cancel(){},resume(){},getVoices(){return [{lang:'ru-RU',localService:true}]},speak(x){spoken.push(x)}};
 let window={speechSynthesis:speech};if(voice)window.SpeechSynthesisUtterance=function(t){this.text=t};else delete window.speechSynthesis;
 let ctx={window,document:doc,sessionStorage:{getItem:()=>null,setItem(){}},performance:{now:()=>now},setTimeout:timers,clearTimeout:id=>queue.delete(id),matchMedia:()=>({matches:false}),controls:{enabled:true,update(){}},screensaver:{active:false},walkMode:{active:false,stop(){}},snowman:null,gameActive:false,editing:false,adventPlacing:false,data:[{}],focusTween:null,welcomeState:null,hideHover(){},resetQualitySample(){},nextSnowGreeting:()=> 'Лови мешок чудес!',console,$:q=>els[q.slice(1)],SpeechSynthesisUtterance:window.SpeechSynthesisUtterance};
 vm.createContext(ctx);vm.runInContext(source+'\ndrawWelcomeSnowman=()=>{};',ctx);
 function advance(ms){let end=now+ms;while(true){let next=[...queue].filter(([,v])=>v.at<=end).sort((a,b)=>a[1].at-b[1].at)[0];if(!next)break;queue.delete(next[0]);now=next[1].at;next[1].fn()}now=end}
 return {ctx,els,events,spoken,advance};
}
{
 let f=fixture(),done=0;assert.equal(f.ctx.startWelcome({onDone:()=>done++}),true);assert.equal(f.els.welcomeIntro.hidden,false);assert.equal(f.ctx.controls.enabled,false);assert.equal(f.spoken.length,0,'speech requires user interaction');f.els.welcomeSkip.onclick();assert.equal(f.spoken[0].text,'Лови мешок чудес!');assert.equal(f.els.welcomeSpeech.textContent,'Лови мешок чудес!');f.spoken[0].onend();f.advance(400);assert(f.els.welcomeIntro.classList.contains('opening'));f.advance(1300);assert.equal(f.els.welcomeIntro.hidden,true);assert.equal(f.ctx.controls.enabled,true);assert.equal(done,1);
}
{
 let f=fixture({voice:false});f.ctx.startWelcome();f.els.welcomeSkip.onclick();f.advance(16000);assert.equal(f.els.welcomeIntro.hidden,true,'fallback opens without a voice');
}
{
 let f=fixture();f.ctx.startWelcome();f.els.welcomeQuiet.onclick();f.advance(1300);assert.equal(f.spoken.length,0);assert.equal(f.els.welcomeIntro.hidden,true);
}
{
 let f=fixture();f.ctx.startWelcome();f.els.welcomeSkip.onclick();f.ctx.document.hidden=true;f.events.visibilitychange();assert.equal(f.els.welcomeSkip.disabled,false);assert.equal(f.els.welcomeIntro.hidden,false);f.ctx.document.hidden=false;f.els.welcomeSkip.onclick();assert.equal(f.spoken.length,2);
}
console.log('PASS: same model, gesture-triggered speech, curtains, silent fallback, skip and visibility');
// SVG elements do not reliably reflect an assigned .hidden property as an attribute.
// Verify that exactly one of the rendered model and fallback is visible.
{
 const draw=source.slice(source.indexOf('function drawWelcomeSnowman()'),source.indexOf('function endWelcome()'));
 function runDraw(fail){
  let attrs=new Set(),fallback={setAttribute(k){attrs.add(k)},removeAttribute(k){attrs.delete(k)}},canvas={hidden:true,getContext(){return fail?null:{createImageData(w,h){return {data:new Uint8Array(w*h*4)}},putImageData(){}}}};
  let c={canvas,fallback,Uint8Array,$:s=>s==='#welcomeSnowCanvas'?canvas:fallback,
   renderer:{getRenderTarget:()=>null,getClearColor:()=>({clone:()=>({})}),getClearAlpha:()=>1,setRenderTarget(){},setClearColor(){},clear(){},render(){},readRenderTargetPixels(){}},
   THREE:{Color:class{},Scene:class{add(){}},WebGLRenderTarget:class{dispose(){}},OrthographicCamera:class{position={set(){}};lookAt(){}},HemisphereLight:class{},DirectionalLight:class{position={set(){}}}},
   buildSnowman:()=>({traverse(){}})};
  vm.createContext(c);vm.runInContext(draw+';drawWelcomeSnowman()',c);
  return {canvasHidden:canvas.hidden,svgHidden:attrs.has('hidden')};
 }
 assert.deepEqual(runDraw(false),{canvasHidden:false,svgHidden:true});
 assert.deepEqual(runDraw(true),{canvasHidden:true,svgHidden:false});
 console.log('PASS: exactly one snowman visible on both render and fallback paths');
}
