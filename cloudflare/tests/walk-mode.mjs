import fs from 'node:fs';import assert from 'node:assert/strict';
let html=fs.readFileSync(new URL('../public/index.html',import.meta.url),'utf8'),walk=fs.readFileSync(new URL('../public/walk-mode.js',import.meta.url),'utf8');
for(let token of ['id="walkExit"','id="walkPad"','walkMode.update(dt,now)','walkMode.active'])assert(html.includes(token));
for(let token of ['KeyW','KeyA','KeyS','KeyD','pointercancel','lostpointercapture','visibilitychange','saved.position','enablePan','2.35','7.25'])assert(walk.includes(token));
assert(!html.includes('id="walkStart"'));assert(walk.includes("e.code!=='KeyW'"));assert(walk.includes('onVisualChange'));assert(!walk.includes('fetch('));console.log('PASS: optional third-person local walk, WASD, touch joystick, cleanup and boundaries');
let adventure=fs.readFileSync(new URL('../public/walk-adventure-ui.js',import.meta.url),'utf8');
assert(html.includes('id="walkCharacter"'));assert(html.includes('value="bunny"'));assert(walk.includes("appearance.bunny.visible=config.character==='bunny'"));assert(walk.includes('setAppearance(selectedAppearance)'));assert(adventure.includes("character:d.character==='bunny'?'bunny':'person'"));assert(adventure.includes("['character','coat','hat','scarf']"));console.log('PASS: local person/bunny choice persists and applies on avatar creation');
