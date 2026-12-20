import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
const html=readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
let group=html.slice(html.indexOf('const giftDetails='),html.indexOf('function show(){if(!selected)'));
let chat=html.slice(html.indexOf('const seenGiftEvents='),html.indexOf('function onlineNotice('));
class Element{constructor(){this.children=[];this.textContent='';this.className='';this.parent=null}append(...nodes){for(let node of nodes){node.parent=this;this.children.push(node)}}replaceChildren(...nodes){this.children=[];this.append(...nodes)}get firstElementChild(){return this.children[0]}remove(){if(this.parent)this.parent.children=this.parent.children.filter(x=>x!==this)}}
let profile=new Element(),notices=new Element(),refreshes=0;
let context={document:{createElement:()=>new Element()},$:s=>s==='#profileGifts'?profile:notices,setTimeout(){},selected:{id:1},syncProfileGifts:()=>{refreshes++;return Promise.resolve()}};
vm.createContext(context);vm.runInContext(group+chat,context);
context.renderProfileGifts({gift_count:7,gift_types:{tree:2,star:1,gift:1}});
assert.equal(profile.children[0].textContent,'Подарки: 7');assert.equal(profile.children[1].children.length,3);
assert(profile.children[1].children.some(e=>e.textContent==='🎁 Подарок × 4'));assert(profile.children[1].children.some(e=>e.textContent==='🎄 Ёлочка × 2'));
let event={id:'a',name:'Снежный Пингвин',teacher:'Анна Сергеевна',giftType:'tree'};
context.processGiftEvents([event]);context.processGiftEvents([event]);assert.equal(notices.children.length,1);assert.equal(refreshes,1);assert.equal(notices.children[0].textContent,'Снежный Пингвин · подарок для Анна Сергеевна: 🎄 Ёлочка');
context.renderProfileGifts({gift_count:2,gift_types:{iphone18:2}});assert(profile.children[1].children.some(e=>e.textContent==='📱 Apple iPhone 18 Pro Max 1TB × 2'));context.processGiftEvents([{id:'phone',name:'Гость',teacher:'Анна',giftType:'iphone18'}]);assert(notices.children.some(e=>e.textContent.includes('📱 Apple iPhone 18 Pro Max 1TB')));
context.renderProfileGifts({gift_count:0,gift_types:{}});assert.equal(profile.children[1].children.length,0);
console.log('PASS: grouped types and legacy gifts; live notifications and deduplication');
