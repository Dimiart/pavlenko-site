// Пошук і фільтри у списку праць
const works = [...document.querySelectorAll('#works .work')];
const state = { theme: 'all', dec: 'all', all: false };
const q = document.getElementById('q'), scan = document.getElementById('scan'), full = document.getElementById('full');
const count = document.getElementById('count'), more = document.getElementById('more');
const FIRST = 25;

function update() {
  const words = q.value.trim().toLowerCase();
  const hit = works.filter((w) =>
    (state.theme === 'all' || w.dataset.c === state.theme) &&
    (state.dec === 'all' || w.querySelector('b').textContent.startsWith(state.dec)) &&
    (!scan.checked || w.querySelector('a')) &&
    (!full.checked || w.querySelector('a[href$=".html"]')) &&
    (!words || (w.querySelector('b').textContent + ' ' + w.querySelector('span').textContent).toLowerCase().includes(words)));
  const shown = new Set(state.all ? hit : hit.slice(0, FIRST));
  works.forEach((w) => { w.hidden = !shown.has(w); });
  count.textContent = hit.length ? 'Знайдено праць: ' + hit.length : 'Нічого не знайдено. Спробуйте інше слово або зніміть фільтри.';
  more.hidden = shown.size === hit.length;
  more.textContent = 'Показати всі: ' + hit.length;
}
for (const key of ['theme', 'dec']) {
  const chips = document.querySelectorAll('[data-' + key + ']');
  chips.forEach((c) => c.addEventListener('click', () => {
    state[key] = c.dataset[key];
    state.all = false;
    chips.forEach((o) => o.setAttribute('aria-pressed', o === c));
    update();
  }));
}
q.addEventListener('input', () => { state.all = false; update(); });
for (const box of [scan, full]) box.addEventListener('change', () => { state.all = false; update(); });
more.addEventListener('click', () => { state.all = true; update(); });
document.getElementById('filters').hidden = false;
update();
