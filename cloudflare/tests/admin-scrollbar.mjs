import assert from 'node:assert/strict';import fs from 'node:fs';
let html=fs.readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
for(let fragment of ['#modal,#modal .dialog,#modal .dialog *{scrollbar-width:thin;scrollbar-color:#c9a965 #17392b}','#modal .dialog,#modal .chat-admin-list{-webkit-overflow-scrolling:touch;overscroll-behavior:contain}','#modal .dialog *::-webkit-scrollbar-thumb','background:#c9a965;border:2px solid #17392b'])assert(html.includes(fragment),fragment);
console.log('PASS: themed scrollbars for admin dialog and nested lists');
