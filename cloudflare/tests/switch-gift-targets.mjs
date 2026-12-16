import fs from 'node:fs';import assert from 'node:assert/strict';
const html=fs.readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
assert(!html.includes('id="treeLightGiftHit"'));assert(!html.includes('id="sceneLightGiftHit"'));assert(html.includes('id="giftKeyboard"'));assert(html.includes('for(let kind of [2,3,4])'));assert(html.includes('function chestGiftIndex(){return dailyGiftOrder().indexOf(4)}'));assert(html.includes('startAdventOpening(gift,openChestGame)'));console.log('PASS: retired light hit overlays; hidden random game gift and keyboard access');
