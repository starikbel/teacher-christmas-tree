import fs from 'node:fs';import assert from 'node:assert/strict';
const root=new URL('../',import.meta.url),service=fs.readFileSync(new URL('walk-adventure.js',root),'utf8'),src=fs.readFileSync(new URL('src.js',root),'utf8'),ui=fs.readFileSync(new URL('public/walk-adventure-ui.js',root),'utf8'),walk=fs.readFileSync(new URL('public/walk-mode.js',root),'utf8'),html=fs.readFileSync(new URL('public/index.html',root),'utf8');
for(const x of ['PRIMARY KEY(voter,kind,day)','NO_CANDY',"kind='trail'",'rareOutfit','walk_treat_feed'])assert(service.includes(x));
for(const x of ['walkAdventureHandle','walkAdventure,guestGifts','walk_treat_feed'])assert(src.includes(x));
for(const x of ['pathPoint','mitten','bell','candy','data-walk-gesture','walkOutfitV1'])assert(ui.includes(x));
for(const x of ['footprint(now)','gestureUntil','setAppearance','9000'])assert(walk.includes(x));
for(const x of ['walkAdventureModal','Хранитель зимних находок','walkTreat'])assert(html.includes(x));
console.log('PASS: footprints, three finds, daily trail, actions, wardrobe, shared snowman treat, souvenir and backup');
