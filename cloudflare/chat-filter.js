// Conservative pre-filter for a children's chat. It reduces risk, but cannot
// determine intent or replace human moderation. False positives are expected.
const latinLookalikes={a:'а',b:'в',c:'с',e:'е',h:'н',k:'к',m:'м',o:'о',p:'р',t:'т',x:'х',y:'у'};
const digitLookalikes={'0':'о','1':'и','3':'з','4':'ч','6':'б','8':'в'};
const riskyCyrillic=[
 /х[уy][йиееяю]/u,/п[иi][з3][дт]/u,/бля(?:д|т|тс)/u,/еб(?:ан|ат|ну|ал|аш|ет|ут|уч|лан|арь|ись|ись)/u,/ёб/u,
 /(?:^|[^а-я])(?:сука|суки|сучк|мраз|мудак|долбо|дебил|идиот|урод|твар|чмо|тупой|тупая|глупый|глупая|ничтожест|неудачник|козел|сдох|умри|шлюх|проститут|уеб|ублюд|говн|гандон|залуп|дроч|минет|вагин|пенис|письк|сиськ|пиписк)/u,
 /ненавиж|убить|убивать|порн|секс|интим|эротик|обнажен|голыш|педофил|домогат|изнасил|суицид|самоубий|самоуб|убийств|убью|убей|зареж|застрел|наркотик|кокаин|героин|амфетамин|мефедрон|спайс|наркоман/u,
 /(?:^|[^а-я])(?:адрес|телефон|мобил[а-я]*номер|паспорт|парол|почта|электронн[а-я]*почт|телеграм|ватсап|вотсап|инстаграм|тикток|вайбер|дискорд)(?:[^а-я]|[а-я]*)/u,
 /(?:пришли|пришлите|отправь|отправьте|скинь|скиньте|покажи|покажите).{0,24}(?:фот|сним|видео|телефон|номер|адрес)/u,
 /(?:мне|возраст|лет)\s*\d{1,2}\s*(?:лет|год|года)/u,/мне\s+\d{1,2}\s+лет/u
];
const riskyLatin=[/fuck|fck|shit|bitch|cunt|whore|asshole|nigg|porn|porno|sex|nude|naked|rape|groom|suicid|kill(?:yourself|myself)|drug|cocaine|heroin|telegram|whatsapp|discord|instagram|tiktok/iu,/khuy|huy|hui|pizd|pidor|blyad|blyat|suka|suki|sucka|ebat|yebat|eban|yeban|eblan|mudak|dolbo|shlyuh|shluha/iu];
const compactRisk=[/сука|суки|хуй|хуе|пизд|бляд|блять|ебат|ебан|ебуч|ебтвою|уеб|шлюх|ненавиж|убить|умри|сдох|порн|секс|интим|эротик|педофил|домогат|изнасил|суицид|самоуб|убей|убью|зареж|наркотик|героин|кокаин|телеграм|ватсап|дискорд|инстаграм/u,/fuck|shit|bitch|porn|khuy|huy|pizd|blyat|suka|ebat|yebat/iu];
export function unsafeChatText(text){
 let normalized=String(text).normalize('NFKC').toLocaleLowerCase('ru').replace(/[ё]/g,'е').replace(/[\u0300-\u036f\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufe0e\ufe0f\ufeff]/gu,'');
 // No direct links, addresses, handles, or phone-like numbers in a children's chat.
 if(/(?:https?\s*:\s*\/|www\s*\.|[a-zа-я0-9][a-zа-я0-9-]{0,62}\s*\.\s*[a-zа-я]{2,24}(?![a-zа-я])|@|[\w.+-]+\s*(?:\(at\)|\[at\])\s*[\w.-]+|(?:\+?\d[\s().-]*){6,})/iu.test(normalized))return true;
 if(/(?:мне|возраст|исполнилось)\s*\d{1,2}\s*(?:лет|год|года)/u.test(normalized))return true;
 // Exotic alphabetic scripts are rejected rather than silently bypassing the filter.
 if([...normalized].some(c=>/\p{L}/u.test(c)&&!/[a-zа-я]/u.test(c)))return true;
 let spaced=normalized.replace(/[\u{1F000}-\u{1FAFF}]/gu,' '),latin=spaced.replace(/[^a-z0-9]+/g,' '),latinCompact=latin.replace(/[^a-z0-9]/g,'');
 let cyr=[...spaced].map(c=>latinLookalikes[c]||digitLookalikes[c]||c).join('').replace(/[^а-я0-9]+/gu,' '),cyrCompact=cyr.replace(/[^а-я0-9]/gu,'');
 let cyrReduced=cyrCompact.replace(/(.)\1+/gu,'$1'),latinReduced=latinCompact.replace(/(.)\1+/g,'$1');return riskyCyrillic.some(re=>re.test(cyr))||riskyLatin.some(re=>re.test(latin)||re.test(latinCompact)||re.test(latinReduced))||compactRisk.some(re=>re.test(cyrCompact)||re.test(cyrReduced)||re.test(latinCompact)||re.test(latinReduced));
}
