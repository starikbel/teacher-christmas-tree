import fs from 'node:fs';import assert from 'node:assert/strict';import vm from 'node:vm';
const html=fs.readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
const source=html.slice(html.indexOf('let adventOpening=null;'),html.indexOf("document.addEventListener('visibilitychange',()=>{if(document.hidden)finishAdventOpening(false)})"));
let timers=[],opened=0,disposed=0,removed=0,reduced=false;
class SpriteMaterial{constructor(){this.opacity=0}dispose(){disposed++}}
class Sprite{constructor(material){this.material=material;this.position={};this.scale={setScalar(){}}}removeFromParent(){removed++}}
const ctx={THREE:{Sprite,SpriteMaterial,AdditiveBlending:1},selectionTexture:{},performance:{now:()=>100},matchMedia:()=>({matches:reduced}),sparkleAdventGift(){},finishGift(){},openAdventCalendar(){opened++},document:{hidden:false,querySelector:()=>null},editing:false,gameActive:false,setTimeout(fn){timers.push(fn);return timers.length},clearTimeout(){}};vm.createContext(ctx);vm.runInContext(source,ctx);
let gift={userData:{gift:{height:1,hinge:{rotation:{x:0}}}},add(){}};
ctx.startAdventOpening(gift,()=>opened+=10);assert.equal(opened,0,'dialog must wait for animation');ctx.updateAdventOpening(475);assert(gift.userData.gift.hinge.rotation.x<0,'lid opens');timers.pop()();assert.equal(opened,10);assert.equal(gift.userData.gift.hinge.rotation.x,0);assert.equal(disposed,1);assert.equal(removed,1);
ctx.startAdventOpening(gift,()=>opened+=10);ctx.finishAdventOpening(false);assert.equal(opened,10,'cancellation does not open dialog');assert.equal(disposed,2);reduced=true;ctx.startAdventOpening(gift,()=>opened+=10);assert.equal(opened,20,'reduced motion opens directly');
for(const id of ['treeLightModal','sceneLightModal'])assert(html.includes(`#${id} .dialog`));
console.log('PASS: animated opening delays special content, cleans up and respects reduced motion');
