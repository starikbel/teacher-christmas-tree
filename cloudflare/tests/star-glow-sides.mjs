import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';
const html=readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
const setup=html.slice(html.indexOf('const starLight=new THREE.PointLight'),html.indexOf('// Lightweight CC0 holiday models'));
assert(setup.includes('starLight.position.set(0,5.72,.045)'));
assert(setup.includes('starGlow.position.set(0,5.72,.045)'));
assert(setup.includes('depthTest:false,depthWrite:false'));
assert(html.includes('starGlow.visible=treeLit||ambientGlow'));
assert(html.includes('starGlow.material.opacity=.35+starPulse*.5'));
console.log('PASS: centered, camera-facing glow is visible from both sides and follows the existing light state');
