import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';
const html=readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
assert(html.includes('sceneHemi.intensity=2.2*(1-.97*sceneDimAmount)'));
assert(html.includes('light.intensity=3*(1-.985*sceneDimAmount)'));
assert(html.includes('multiplyScalar(1-.92*sceneDimAmount)'));
assert(html.includes('sceneDimAmount*(treeLit?3.5:.25)'));
assert(html.includes('sceneDimAmount+=((sceneLightDark?1:0)-sceneDimAmount)'));
assert(html.includes('expireSceneLight();'));
console.log('PASS: deep night, subdued unlit garland, smooth transition and automatic expiry');
