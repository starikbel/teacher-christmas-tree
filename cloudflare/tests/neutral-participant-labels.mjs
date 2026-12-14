import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';
const html=readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
const worker=readFileSync(new URL('../src.js',import.meta.url),'utf8');
assert(!/преподавател/i.test(html));assert(!/преподавател/i.test(worker));
assert(html.includes('Найти участника'));assert(html.includes('Карточка участника'));assert(html.includes('Голос — 3 монеты'));assert(html.includes('Подарок — 2 монеты'));
assert(html.includes('settings.event||eventConfig'));assert(html.includes("'/api/gift/'"));assert(html.includes("'/api/admin/teachers'"));
console.log('PASS: neutral labels without changing configured event or participant data');
