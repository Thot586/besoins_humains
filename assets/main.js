const root = document.documentElement;
const darkQuery = matchMedia('(prefers-color-scheme: dark)');
const isDark = () => (root.dataset.theme ?? (darkQuery.matches ? 'dark' : 'light')) === 'dark';

// Les images du thème sombre suivent le choix fait à la main, pas seulement le système.
function syncImages() {
  const media = root.dataset.theme ? (isDark() ? 'all' : 'not all') : '(prefers-color-scheme: dark)';
  for (const source of document.querySelectorAll('source[data-dark]')) source.media = media;
}
syncImages();

document.querySelector('.theme').addEventListener('click', () => {
  root.dataset.theme = isDark() ? 'light' : 'dark';
  try { localStorage.setItem('theme', root.dataset.theme); } catch {}
  syncImages();
});

for (const button of document.querySelectorAll('.print')) button.addEventListener('click', () => print());

// « Imprimer la grille » : seule la feuille de la grille part à l'imprimante.
for (const button of document.querySelectorAll('.print-grid')) {
  button.addEventListener('click', () => {
    root.classList.add('only-grid');
    print();
  });
}
addEventListener('afterprint', () => root.classList.remove('only-grid'));

// Une définition s'ouvre sous son mot (clavier, doigt et souris : popover natif) et le suit au défilement.
function place(def) {
  const word = document.querySelector(`[popovertarget="${def.id}"]`).getBoundingClientRect();
  def.style.cssText = 'margin:0;right:auto;bottom:auto';
  const box = def.getBoundingClientRect();
  const left = Math.max(12, Math.min(word.left, root.clientWidth - box.width - 12));
  const below = word.bottom + 4;
  def.style.left = `${left}px`;
  def.style.top = `${below + box.height > innerHeight - 12 ? Math.max(12, word.top - box.height - 4) : below}px`;
}
for (const def of document.querySelectorAll('.def')) {
  def.addEventListener('toggle', event => { if (event.newState === 'open') place(def); });
}
for (const type of ['scroll', 'resize']) {
  addEventListener(type, () => document.querySelectorAll('.def:popover-open').forEach(place), { passive: true });
}
