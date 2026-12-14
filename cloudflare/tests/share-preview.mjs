import assert from 'node:assert/strict';import {readFileSync,statSync} from 'node:fs';
const html=readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
for(const field of ['og:type','og:title','og:description','og:image','og:image:width','og:image:height','twitter:card'])assert(html.includes(`"${field}"`));
assert(html.includes('https://elka2027.xyz/share-card.jpg'));assert(!html.includes('property="og:url"'),'deep links must not be rewritten to the home page');assert(statSync(new URL('../public/share-card.jpg',import.meta.url)).size<1000000);
const code=readFileSync(new URL('../../www-redirect/src.js',import.meta.url),'utf8');const mod=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));
for(const input of ['https://www.elka2027.xyz/path?a=1&teacher=2','http://www.elka2027.xyz/%2F%2Fevil.example?q=1']){let r=mod.default.fetch(new Request(input)),u=new URL(r.headers.get('location'));assert.equal(r.status,308);assert.equal(u.host,'elka2027.xyz');assert.equal(u.protocol,'https:');assert.equal(u.pathname,new URL(input).pathname);assert.equal(u.search,new URL(input).search)}
console.log('PASS: social metadata and canonical www redirects preserve path and query');
