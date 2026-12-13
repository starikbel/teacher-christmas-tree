import assert from 'node:assert/strict';import fs from 'node:fs';
const s=fs.readFileSync(new URL('../public/index.html',import.meta.url),'utf8');const css=s.slice(s.indexOf('/* Matching scrollbars for rankings'),s.indexOf('</style></head><body>'));
for(const name of ['.ranking','.explore','.snow-rank-list','#snowRankModal .dialog','#resultsModal .dialog','.advent-dialog','.advent-modal']){for(const part of ['', '::-webkit-scrollbar','::-webkit-scrollbar-track','::-webkit-scrollbar-thumb'])assert(css.includes(name+part),name+part)}
assert(css.includes('scrollbar-color:#c9a965 #17392b'));assert(css.includes('-webkit-overflow-scrolling:touch'));assert(!css.includes('overflow:hidden'));console.log('PASS: ranking and calendar use gold-and-green scrollbars without changing overflow');
