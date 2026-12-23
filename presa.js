// Посилання на статтю (presa.html#...) одразу її розгортає
function openFromHash() {
  const d = location.hash && document.getElementById(location.hash.slice(1));
  if (d && d.tagName === 'DETAILS') { d.open = true; d.scrollIntoView(); }
}
addEventListener('hashchange', openFromHash);
openFromHash();
