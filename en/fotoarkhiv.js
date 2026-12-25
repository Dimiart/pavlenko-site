// Теми та перегляд фотографій
const shots = [...document.querySelectorAll('.shot')];
const groups = document.getElementById('groups'), chips = [...groups.children];
const viewer = document.getElementById('viewer'), big = document.getElementById('big');
let list = shots, i = 0;

function show(n) {
  i = (n + list.length) % list.length;
  const a = list[i];
  big.src = a.href;
  big.alt = a.querySelector('img').alt;
  document.getElementById('cap').textContent = a.querySelector('span').textContent;
  document.getElementById('pos').textContent = (i + 1) + ' of ' + list.length;
}
chips.forEach((c) => c.addEventListener('click', () => {
  chips.forEach((o) => o.setAttribute('aria-pressed', o === c));
  list = shots.filter((s) => c.dataset.g === 'all' || s.dataset.g === c.dataset.g);
  shots.forEach((s) => { s.hidden = !list.includes(s); });
}));
shots.forEach((s) => s.addEventListener('click', (e) => {
  if (e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault();
  show(list.indexOf(s));
  viewer.showModal();
}));
document.getElementById('prev').addEventListener('click', () => show(i - 1));
document.getElementById('next').addEventListener('click', () => show(i + 1));
document.getElementById('close').addEventListener('click', () => viewer.close());
viewer.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowLeft') show(i - 1);
  if (e.key === 'ArrowRight') show(i + 1);
});
groups.hidden = false;
