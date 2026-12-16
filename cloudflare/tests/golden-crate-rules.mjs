import assert from 'node:assert/strict';
import {goldenCrateSchedule,drawGoldenMain,GOLDEN_TOKEN_TYPES,GOLDEN_CRATE_DURATION} from '../golden-crate.js';
const t=Date.parse('2026-12-09T17:00:00Z'),before=goldenCrateSchedule(t-1),start=goldenCrateSchedule(t),end=goldenCrateSchedule(t+GOLDEN_CRATE_DURATION);
assert.equal(before.day,'2026-12-09');assert.equal(before.active,false);assert.equal(start.active,true);assert.equal(start.start,t);assert.equal(end.active,false);
const midnight=goldenCrateSchedule(Date.parse('2026-12-09T21:00:00Z'));assert.equal(midnight.day,'2026-12-10');assert.equal(midnight.start,Date.parse('2026-12-10T17:00:00Z'));
assert.throws(()=>goldenCrateSchedule(NaN));
function draw(...values){let i=0;return drawGoldenMain(max=>{let value=values[i++];assert(value>=0&&value<max);return value})}
assert.deepEqual(draw(0,0),{kind:'coins',amount:5});assert.deepEqual(draw(49,2),{kind:'coins',amount:25});assert.deepEqual(draw(50,0),{kind:'souvenir',day:36});assert.deepEqual(draw(79,2),{kind:'souvenir',day:38});assert.deepEqual(draw(80),{kind:'token',token:'wish'});assert.deepEqual(draw(94),{kind:'token',token:'wish'});assert.deepEqual(draw(95),{kind:'coins',amount:100});assert.deepEqual(draw(99),{kind:'coins',amount:100});assert.deepEqual(GOLDEN_TOKEN_TYPES,['wish','snow','treat','tree_light','dark']);console.log('PASS: Minsk 20:00, 15-minute boundary and 50/30/15/5 reward buckets');
