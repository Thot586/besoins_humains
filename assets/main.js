const root = document.documentElement;
const darkQuery = matchMedia('(prefers-color-scheme: dark)');
const isDark = () => (root.dataset.theme ?? (darkQuery.matches ? 'dark' : 'light')) === 'dark';

for (const button of document.querySelectorAll('.theme')) {
  button.addEventListener('click', () => {
    root.dataset.theme = isDark() ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
  });
}

for (const button of document.querySelectorAll('.print')) button.addEventListener('click', () => print());

// « Imprimer la grille » : seule la feuille de la grille part à l'imprimante.
for (const button of document.querySelectorAll('.print-grid')) {
  button.addEventListener('click', () => {
    root.classList.add('only-grid');
    print();
  });
}
addEventListener('afterprint', () => root.classList.remove('only-grid'));

// Un seul lien accessible par besoin. Son contour et son étiquette réagissent ensemble.
// Un glissement reste un défilement natif. Seul un clic aboutit à la fiche.
for (const zone of document.querySelectorAll('[data-objet]')) {
  const link = document.getElementById('objet-' + zone.dataset.objet);
  zone.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey) window.open(link.href, '_blank', 'noopener');
    else link.click();
  });
}

// Un lien direct vers un appel de note doit aussi marcher quand le complément est replié.
function revealPassage() {
  const target = document.getElementById(location.hash.slice(1));
  const details = target?.closest('details:not([open])');
  if (details) {
    details.open = true;
    target.scrollIntoView();
  }
}
addEventListener('hashchange', revealPassage);
revealPassage();

// L'impression comprend les exemples et les réserves, même si on n'a rien déplié à l'écran.
let folded = [];
addEventListener('beforeprint', () => {
  folded = [...document.querySelectorAll('details:not([open])')];
  for (const details of folded) details.open = true;
});
addEventListener('afterprint', () => {
  for (const details of folded) details.open = false;
  folded = [];
});

// La réflexion reste personnelle. Aucune saisie, aucun score, aucune sauvegarde.
const choice = document.querySelector('#besoin');
if (choice) {
  const questions = [...document.querySelectorAll('.guidance li')];
  const hint = document.querySelector('.hint');
  const next = document.querySelector('.forward');
  const previous = document.querySelector('.before');
  const label = next.textContent;
  let index = 0;
  function show(step) {
    index = step;
    const need = choice.selectedOptions[0];
    questions.forEach((question, i) => { question.hidden = i !== index; });
    const context = questions[index].querySelector('.step-context');
    context.querySelector('.selected-need').textContent = need.textContent;
    context.hidden = false;
    const example = need.dataset['q' + index];
    const text = hint.querySelector('p');
    if (text.textContent !== example) {
      hint.open = false;
      text.textContent = example;
    }
    previous.disabled = !index;
    next.textContent = step === questions.length - 1 ? next.dataset.fin : label;
    link.href = choice.value;
    link.textContent = need.textContent + ' · ' + link.dataset.label;
  }
  const link = document.querySelector('.open-need');
  link.dataset.label = link.textContent;
  function go(step) {
    show(step);
    const current = questions[index];
    current.tabIndex = -1;
    current.focus({ preventScroll: true });
    current.scrollIntoView({ block: 'start' });
  }
  choice.addEventListener('change', () => show(0));
  previous.addEventListener('click', () => go(index - 1));
  next.addEventListener('click', () => {
    if (index < questions.length - 1) go(index + 1);
    else {
      show(0);
      choice.focus();
      choice.scrollIntoView({ block: 'center' });
    }
  });
  document.querySelectorAll('.exercise').forEach(element => { element.hidden = false; });
  hint.hidden = false;
  show(0);
  addEventListener('pageshow', () => show(index));
}

// Chercher dans la bibliographie sans envoyer la requête. Les titres de rubrique comptent aussi.
const search = document.querySelector('.find');
if (search) {
  const field = search.querySelector('input');
  const status = search.querySelector('[role=status]');
  const clear = search.querySelector('button');
  const normalize = text => text.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '');
  const sections = [...document.querySelectorAll('.refs')].map(section => ({
    section,
    entries: [...section.querySelectorAll('li')].map(li => ({
      li,
      text: normalize(section.querySelector('h2').textContent + ' ' + li.textContent),
    })),
  }));
  function filter() {
    const words = normalize(field.value).split(/\s+/).filter(Boolean);
    let count = 0;
    for (const {section, entries} of sections) {
      for (const {li, text} of entries) {
        li.hidden = !words.every(word => text.includes(word));
        if (!li.hidden) count++;
      }
      section.hidden = entries.every(entry => entry.li.hidden);
    }
    document.querySelector('.method').hidden = Boolean(words.length);
    document.querySelector('.toc').hidden = Boolean(words.length);
    clear.disabled = !field.value;
    status.textContent = words.length ? (count ? status.dataset.count + ' · ' + count : status.dataset.none) : '';
  }
  function reset() {
    field.value = '';
    filter();
  }
  search.hidden = false;
  field.addEventListener('input', filter);
  clear.addEventListener('click', () => { reset(); field.focus(); });
  // Un lien du plan, un favori ou le retour du navigateur doit toujours atteindre sa rubrique.
  document.addEventListener('click', e => {
    if (field.value && e.target.closest('a[href^="#"]:not([data-lecture])')) reset();
  });
  addEventListener('hashchange', reset);
  addEventListener('pageshow', filter);
  filter();
}

// L'arrêt sur les titres est éteint au départ : il déplace la page sous les yeux de la personne qui lit.
const snap = document.getElementById('ancrage');
if (snap) {
  function syncSnap() {
    let mode = root.dataset.ancrage || 'libre';
    try { mode = localStorage.getItem('ancrage') || mode; } catch {}
    root.dataset.ancrage = mode;
    snap.checked = root.dataset.ancrage === 'souple';
  }
  syncSnap();
  addEventListener('pageshow', syncSnap);
  snap.addEventListener('change', () => {
    root.dataset.ancrage = snap.checked ? 'souple' : 'libre';
    try { localStorage.setItem('ancrage', root.dataset.ancrage); } catch {}
  });
}
