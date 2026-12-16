// Pure server-side rules for the daily golden crate. Nothing here trusts a
// browser clock or opens the crate; the API must enforce the returned window.
const MINUTE=60_000, DAY=86_400_000, MINSK_UTC_OFFSET=3*60*MINUTE;
export const GOLDEN_CRATE_DURATION=15*MINUTE;
export const GOLDEN_TOKEN_TYPES=Object.freeze(['wish','snow','treat','tree_light','dark']);
export const GOLDEN_SOUVENIR_TYPES=Object.freeze([36,37,38]);
export const GOLDEN_COIN_AMOUNTS=Object.freeze([5,10,25]);

/** Return today's scheduled event, even outside its window. */
export function goldenCrateSchedule(now=Date.now()) {
 if (!Number.isSafeInteger(now) || now<0) throw new RangeError('Invalid server time');
 const local=new Date(now+MINSK_UTC_OFFSET);
 const year=local.getUTCFullYear(), month=local.getUTCMonth(), day=local.getUTCDate();
 const start=Date.UTC(year,month,day,20)-MINSK_UTC_OFFSET;
 const date=local.toISOString().slice(0,10);
 return {day:date,start,end:start+GOLDEN_CRATE_DURATION,active:now>=start&&now<start+GOLDEN_CRATE_DURATION,serverTime:now};
}

/** Unbiased random integer in [0, max); server-side only. */
export function secureRandomInt(max) {
 if (!Number.isSafeInteger(max)||max<1||max>0x100000000) throw new RangeError('Invalid random bound');
 const range=0x100000000, limit=range-range%max, data=new Uint32Array(1);
 do { crypto.getRandomValues(data) } while(data[0]>=limit);
 return data[0]%max;
}

/** The server draws once and commits the result atomically with the claim. */
export function drawGoldenMain(random=secureRandomInt) {
 const category=random(100);
 if (!Number.isInteger(category)||category<0||category>=100) throw new RangeError('Invalid category draw');
 if (category<50) return {kind:'coins',amount:GOLDEN_COIN_AMOUNTS[random(GOLDEN_COIN_AMOUNTS.length)]};
 if (category<80) return {kind:'souvenir',day:GOLDEN_SOUVENIR_TYPES[random(GOLDEN_SOUVENIR_TYPES.length)]};
 if (category<95) return {kind:'token',token:'wish'};
 return {kind:'coins',amount:100};
}
