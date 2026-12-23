// Пошук і фільтри у списку літератури
// Кирилиця й латиниця зводяться до одного запису, тож «Косенко» знаходить і Kosenko
const LAT = { а: 'a', б: 'b', в: 'v', г: 'h', ґ: 'g', д: 'd', е: 'e', є: 'ie', ё: 'e', ж: 'zh', з: 'z', и: 'y', і: 'i', ї: 'i', й: 'i', к: 'k', л: 'l', м: 'm', н: 'n', о: 'o', п: 'p', р: 'r', с: 's', т: 't', у: 'u', ф: 'f', х: 'kh', ц: 'ts', ч: 'ch', ш: 'sh', щ: 'shch', ъ: '', ы: 'y', ь: '', э: 'e', ю: 'iu', я: 'ia', ı: 'i', ł: 'l', ø: 'o' };
const norm = (s) => s.toLowerCase().replace(/[а-яёєіїґıłø]/g, (c) => LAT[c]).normalize('NFKD')
  .replace(/[\u0300-\u036f'’ʼ`"«»“”]/g, '').replace(/[–—]/g, '-').replace(/\s+/g, ' ');
// «Згадка» веде на чужий список літератури, а не на саму працю
const sources = (el) => [...el.querySelectorAll('a')].filter((a) => a.textContent !== 'Згадка');
const works = [...document.querySelectorAll('#works .work')].map((el) => ({
  el,
  year: parseInt(el.querySelector('b').textContent, 10) || 0,
  link: sources(el).length > 0,
  text: norm(el.querySelector('b').textContent + ' ' + el.querySelector('span').textContent + ' ' +
    sources(el).map((a) => a.getAttribute('href')).join(' '))
    .replace(/kosenko et opalko/g, ''), // автори латинської назви рослини, а не праці
}));
const STEP = 50;
const pick = Object.fromEntries(['theme', 'origin', 'years'].map((id) => [id, document.getElementById(id)]));
let limit = STEP;
const q = document.getElementById('q'), linked = document.getElementById('linked');
const count = document.getElementById('count'), more = document.getElementById('more');
const save = document.getElementById('save');
let found = [];

function update() {
  const words = norm(q.value).split(' ').filter(Boolean);
  const [from, to] = pick.years.value === 'all' ? [0, 9999] : pick.years.value.split('-').map(Number);
  let hits = 0;
  found = [];
  for (const w of works) {
    const ok = (pick.theme.value === 'all' || w.el.dataset.c === pick.theme.value) &&
      (pick.origin.value === 'all' || w.el.dataset.o === pick.origin.value) &&
      w.year >= from && w.year <= to && (!linked.checked || w.link) &&
      words.every((x) => w.text.includes(x));
    if (ok) { hits += 1; found.push(w.el); }
    w.el.hidden = !ok || hits > limit;
  }
  count.textContent = hits ? 'Знайдено праць: ' + hits : 'Нічого не знайдено. Спробуйте інше слово або зніміть фільтри.';
  save.disabled = !hits;
  more.hidden = hits <= limit;
  more.textContent = 'Показати ще ' + Math.min(STEP, hits - limit);
}
function restart() { limit = STEP; update(); }
for (const s of Object.values(pick)) s.addEventListener('change', restart);
q.addEventListener('input', restart);
linked.addEventListener('change', restart);
more.addEventListener('click', () => {
  const next = limit;
  limit += STEP;
  update();
  const first = works.filter((w) => !w.el.hidden)[next];
  if (first) { first.el.tabIndex = -1; first.el.focus({ preventScroll: true }); }
});
// Зберігає знайдене текстовим файлом, який відкривається у Word і Блокноті
save.addEventListener('click', () => {
  const lines = found.map((el, i) => (i + 1) + '. ' + el.querySelector('span').textContent +
    [...el.querySelectorAll(':scope > a')].map((a) => ' ' + a.href).join(''));
  const text = '\uFEFFЛітература про фундук\r\nПраць у списку: ' + found.length + '\r\n' +
    location.origin + location.pathname + '\r\n\r\n' + lines.join('\r\n') + '\r\n';
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain;charset=utf-8' }));
  a.download = 'literatura-pro-funduk-' + found.length + '.txt';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
});
save.hidden = false;
document.getElementById('filters').hidden = false;
update();
