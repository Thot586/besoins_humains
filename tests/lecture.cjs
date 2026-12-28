// Depuis la racine du guide, avec un serveur HTTP local. Voir README.md.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { chromium } = require('playwright');
const base = process.argv[2] || 'http://127.0.0.1:8055/';
const pages = ['index.html', 'comprendre.html', 'references.html', 'en/index.html', 'en/understand.html', 'en/references.html'];
for (const dir of ['besoins', 'en/needs']) {
  pages.push(...fs.readdirSync(dir).filter(name => name.endsWith('.html')).map(name => dir + '/' + name));
}

async function tester(browser) {
  const erreurs = [];
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  page.on('pageerror', err => erreurs.push(err.message));
  page.on('response', r => { if (r.status() >= 400) erreurs.push(r.url()); });
  page.setDefaultTimeout(4000);
  const el = selector => page.locator(selector);
  async function stable() {
    await page.evaluate(async () => {
      await document.fonts.ready;
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    });
  }
  async function ouvrir(path) {
    await page.goto(new URL(path, base).href);
    await stable();
  }
  const position = () => page.evaluate(() => scrollY);
  let appels = 0;
  let mots = 0;
  for (const path of pages) {
    await ouvrir(path);
    const problemes = await page.evaluate(() => {
      const ids = [...document.querySelectorAll('[id]')].map(e => e.id);
      const absents = [...document.querySelectorAll('a[href^="#"]')].map(a => a.hash.slice(1)).filter(id => !ids.includes(id));
      return [...absents, ...ids.filter((id, i) => ids.indexOf(id) !== i)];
    });
    assert.deepEqual(problemes, [], path);
    assert.equal(await el('.barre-accueil').count(), 1);
    assert.equal(await el('.barre-retour').count(), Number(!path.endsWith('index.html')));
    // Les rubriques se voient sans ouvrir le menu, et aucune destination n'est en double sur le premier écran.
    assert.equal(await el('.menu .direct:visible').count(), 2, path);
    assert.match(await el('.plan').innerText(), /Menu/, path);
    assert.deepEqual(await page.evaluate(() => {
      const vus = [...document.querySelectorAll('a[href]:not(.note, .barre-retour)')].filter(a => {
        const r = a.getBoundingClientRect();
        return r.width && r.top < innerHeight && r.bottom > 0 && a.checkVisibility({visibilityProperty:true});
      }).map(a => a.href);
      return vus.filter((href, i) => vus.indexOf(href) !== i);
    }), [], path + ' · doubles');
    if (path.includes('/needs/') || path.startsWith('besoins/')) {
      const nom = await el('#fiche h1').innerText();
      assert((await el('#h-premier_pas').innerText()).includes(nom), path);
      assert((await el('#premier_pas .why').innerText()).trim().length > 0, path);
      assert.equal(await el('#h-nourrit').innerText(), await el('[data-plan] [href="#nourrit"]').innerText());
      for (const target of ['#signes', '#premier_pas']) {
        const a = el('.actions-need [href="' + target + '"]');
        const rect = await a.boundingBox();
        assert(rect.y + rect.height <= 400 && rect.height >= 44, path);
        await a.tap();
        await stable();
        assert((await el(target).boundingBox()).y >= 56, path);
        await page.goBack();
        await stable();
      }
      assert(await page.evaluate(() => document.querySelector('.pager').offsetTop < document.querySelector('.footnotes').offsetTop));
      // Au doigt, les deux titres se relaient. Aucun ne peut recouvrir la carte suivante.
      for (const id of ['premier_pas', 'nourrit']) {
        const bloc = el('#' + id);
        const titre = el('#h-' + id);
        await bloc.evaluate(e => window.scrollBy(0, e.getBoundingClientRect().top + 20));
        await stable();
        const barre = await el('.top').boundingBox();
        const r = await titre.boundingBox();
        assert(Math.abs(r.y - barre.y - barre.height) < 2, path + ' · ' + id);
        assert(r.height <= 0.15 * 844, path + ' · titre trop haut');
        await bloc.evaluate(e => scrollBy(0, e.getBoundingClientRect().bottom - 44));
        await stable();
        const fin = await titre.boundingBox();
        assert(fin.y + fin.height <= barre.height + 1, path + ' · fin de ' + id);
      }
    }
    await page.evaluate(() => document.querySelectorAll('details').forEach(e => { e.open = true; }));
    for (const appel of await el('[data-extrait]').all()) {
      const note = await appel.evaluate(a => a.matches('a.note'));
      if (note) appels++;
      else mots++;
      await appel.evaluate(a => a.scrollIntoView({ block: 'center' }));
      await stable();
      const y = await position();
      const url = page.url();
      const b = await appel.boundingBox();
      if (note) assert(b.width >= 44 && b.height >= 44);
      await appel.tap();
      assert(await el('#explication').isVisible(), path + ' · ' + await appel.textContent());
      assert((await el('[data-contenu]').innerText()).trim().length > 0);
      assert.equal(await position(), y, path);
      if ((appels + mots) % 2) await page.keyboard.press('Escape');
      else await el('#explication .fenetre-fermer').tap();
      await stable();
      assert.equal(page.url(), url);
      assert(Math.abs(await position() - y) <= 1, path + ' · retour');
      assert(await appel.evaluate(a => a === document.activeElement));
      assert(await appel.evaluate(a => !!a.closest('[data-reprise]')), path + ' · repère');
    }
  }
  console.log(pages.length, 'pages,', appels, 'appels et', mots, 'définitions');
  for (const path of ['index.html', 'en/index.html']) {
    for (const [width, height] of [[390, 844], [1280, 800]]) {
      await page.setViewportSize({ width, height });
      await ouvrir(path);
      assert.equal(await el('.map a').count(), 9);
      assert(await el('.map picture img').isVisible());
      for (let i = 0; i < 9; i++) {
        const lien = el('.map a').nth(i);
        const cible = await lien.evaluate(a => a.href);
        const id = await lien.getAttribute('id');
        // La cible du dessin est réellement sous le doigt, sans passer par l'étiquette.
        const point = await lien.evaluate(a => {
          const zone = [...a.parentElement.querySelectorAll('polygon')].find(item => item.getBoundingClientRect().width);
          const r = zone.getBoundingClientRect();
          for (let rayon = 0; rayon < 50; rayon += 4) {
            for (let angle = 0; angle < 6.29; angle += 0.4) {
              const x = Math.round(r.x + r.width * (0.5 + rayon * Math.cos(angle) / 100));
              const y = Math.round(r.y + r.height * (0.5 + rayon * Math.sin(angle) / 100));
              if (document.elementFromPoint(x, y) === zone) return [x, y];
            }
          }
        });
        assert(point, id + ' sans zone');
        for (const objet of [false, true]) {
          await Promise.all([page.waitForURL(cible), objet ? page.touchscreen.tap(...point) : lien.tap()]);
          assert.equal(page.url(), cible, id);
          await page.goBack();
          await stable();
        }
      }
    }
  }
  console.log('Les 9 noms et leurs 9 objets ouvrent la bonne fiche dans les 2 langues et les 2 compositions.');
  for (const path of ['index.html', 'besoins/comprehension.html', 'comprendre.html', 'references.html',
    'en/index.html', 'en/needs/understanding.html', 'en/understand.html', 'en/references.html']) {
    await ouvrir(path);
    for (const [width, height, zoom = 100] of [[320, 568], [360, 640], [390, 844], [412, 915], [430, 932],
      [844, 390], [740, 360], [1280, 800], [390, 844, 125], [390, 844, 150], [390, 844, 200], [320, 640, 200]]) {
      await page.setViewportSize({width, height});
      await page.evaluate(z => { document.documentElement.style.fontSize = z + '%'; }, zoom);
      await stable();
      const result = await page.evaluate(() => {
        const cibles = [...document.querySelectorAll('.map a, .top a, .top button')].map(a => a.getBoundingClientRect())
          .filter(r => r.width && r.height);
        return [document.documentElement.scrollWidth,
          cibles.some((a, i) => cibles.slice(i + 1).some(b =>
            a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom)),
          cibles.every(a => a.width >= 44 && a.height >= 44)];
      });
      assert.deepEqual(result, [width, false, true], path + ' ' + width + ' px ' + zoom + '% ' + result);
    }
  }
  await page.setViewportSize({width:390, height:844});
  await ouvrir('index.html');
  await el('.accueil-suite a[href="#besoins"]').tap();
  await el('.groups a[href="#autres"]').tap();
  await stable();
  const origin = (await el('#autres').boundingBox()).y;
  await el('#autres .card').first().tap();
  await page.waitForURL('**/affection.html');
  await el('.barre-retour').tap();
  await page.waitForURL('**/index.html#autres');
  await stable();
  assert(Math.abs((await el('#autres').boundingBox()).y - origin) < 2);
  await ouvrir('besoins/protection.html#signes');
  await el('.plan').tap();
  assert.equal(await el('[data-plan] [aria-current]').getAttribute('href'), '#signes');
  await el('#menu .fenetre-info').tap();
  assert(await el('.fenetre-dit').isVisible());
  await el('[data-plan] [href="#premier_pas"]').tap();
  await stable();
  assert(!await el('#menu').isVisible());
  assert(page.url().endsWith('#premier_pas'));
  await el('.plan').tap();
  assert(!await el('.fenetre-dit').isVisible());
  await page.keyboard.press('Escape');
  for (const [path, mot] of [['comprendre.html', 'sur'], ['en/understand.html', 'of']]) {
    await ouvrir(path + '#application');
    const application = el('#application');
    const correction = application.locator('details > p').first();
    assert.equal(await application.locator('ol li').count(), 2);
    assert(await el('[data-plan] [href="#application"]').count());
    assert(!await correction.isVisible());
    await application.locator('summary').press('Enter');
    assert(await correction.isVisible());
    await page.keyboard.press('Space');
    assert(!await correction.isVisible());
    await page.emulateMedia({media:'print'});
    assert(await correction.isVisible());
    await page.emulateMedia({media:'screen'});
    await ouvrir(path + '#point');
    for (let i = 0; i < 9; i++) {
      await el('#besoin').selectOption({index:i});
      const option = el('#besoin option:checked');
      const nom = await option.textContent();
      for (let j = 0; j < 3; j++) {
        await stable();
        const question = el('.guidance li').nth(j);
        assert(await question.isVisible());
        const contexte = question.locator('.step-context');
        assert(await contexte.isVisible());
        assert.equal(await contexte.innerText(), nom + ' · Question ' + (j + 1) + ' ' + mot + ' 3');
        if (j) {
          assert(await question.evaluate(e => e === document.activeElement));
          assert((await contexte.boundingBox()).y >= (await el('.top').boundingBox()).height);
        }
        assert(!await el('.hint p').isVisible());
        await el('.hint summary').tap();
        assert(await el('.hint p').isVisible());
        assert.equal(await el('.hint p').innerText(), await option.getAttribute('data-q' + j));
        await el('.forward').tap();
      }
      assert(await el('#besoin').evaluate(e => e === document.activeElement));
    }
    await el('.forward').tap();
    await el('.hint summary').tap();
    await el('.before').tap();
    assert(!await el('.hint p').isVisible());
    assert(await el('.guidance li').first().isVisible());
    await el('.forward').tap();
    await el('#besoin').selectOption({index:2});
    assert(await el('.guidance li').first().isVisible());
    assert.equal(await el('.selected-need:visible').innerText(), await el('#besoin option:checked').textContent());
    await el('.forward').press('Enter');
    await page.keyboard.press('Tab');
    assert(await el('.hint summary').evaluate(e => e === document.activeElement));
    await page.keyboard.press('Enter');
    assert(await el('.hint p').isVisible());
    await page.emulateMedia({media:'print'});
    assert.equal(await el('.guidance li:visible').count(), 3);
    assert.equal(await el('.step-context:visible, .hint:visible').count(), 0);
    await page.emulateMedia({media:'screen'});
    const sansScript = await browser.newPage({javaScriptEnabled:false, viewport:{width:320, height:568}});
    await sansScript.goto(new URL(path + '#application', base).href);
    const reponse = sansScript.locator('#application details > p').first();
    assert(!await reponse.isVisible());
    await sansScript.locator('#application summary').press('Enter');
    assert(await reponse.isVisible());
    await sansScript.goto(new URL(path + '#point', base).href);
    assert.equal(await sansScript.locator('.guidance li:visible').count(), 3);
    assert.equal(await sansScript.locator('.exercise:visible, .hint:visible, .step-context:visible').count(), 0);
    await sansScript.close();
  }
  assert.equal(await page.evaluate(() => localStorage.length + sessionStorage.length), 0);
  await ouvrir('references.html');
  assert.equal(await el('.toc a:visible').count(), 6);
  assert.equal(await el('.to-plan').count(), 6);
  await el('#auteur').fill('identite Neff');
  assert.equal(await el('.refs li:visible').count(), 1);
  assert(await el('#neff2003').isVisible());
  await el('#auteur').fill('aucune-source-000');
  assert.equal(await el('.refs li:visible').count(), 0);
  assert((await el('[role=status]').innerText()).includes('Aucune'));
  await el('.find button').tap();
  assert.equal(await el('.toc a:visible').count(), 6);

  await ouvrir('besoins/loisir.html#appel-1-2');
  await el('#appel-1-2').tap();
  await el('#explication .fenetre-fermer').tap();
  assert.equal(await page.evaluate(() => document.activeElement.id), 'appel-1-2');
  await el('[data-reprise] #appel-1-2').waitFor();
  await page.keyboard.press('Tab');
  assert.equal(await el('[data-reprise]').count(), 0);
  await ouvrir('besoins/participation.html');
  await el('.apporte summary').tap();
  await el('.term').first().tap();
  const top = (await el('#explication').boundingBox()).y;
  const y = await position();
  for (const delta of [250, -250]) {
    await page.mouse.wheel(0, delta);
    await stable();
    assert.equal((await el('#explication').boundingBox()).y, top);
    assert.equal(await position(), y);
  }
  await page.keyboard.press('Escape');
  await page.setViewportSize({width:390, height:760});
  await stable();
  await page.setViewportSize({width:390, height:844});
  await stable();
  assert(Math.abs(await position() - y) <= 1);
  assert.equal(await el('.theme-barre:visible, .top .lang:visible').count(), 0);
  await el('.plan').tap();
  await el('#menu .theme').tap();
  assert.equal(await page.evaluate(() => document.documentElement.dataset.theme), 'dark');
  await page.keyboard.press('Escape');
  await ouvrir('besoins/protection.html');
  const mode = () => page.evaluate(() => getComputedStyle(document.documentElement).scrollSnapType);
  // Au départ, la page reste où la personne l'a laissée.
  assert.equal(await mode(), 'none');
  assert.equal(await page.evaluate(() => {
    let deplaces = 0;
    for (let y = 0; y < document.body.scrollHeight - innerHeight; y += 40) {
      scrollTo(0, y);
      if (Math.abs(scrollY - y) > 1) deplaces++;
    }
    return deplaces;
  }), 0);
  await el('.plan').tap();
  await el('label[for=ancrage]').tap();
  await page.keyboard.press('Escape');
  assert.match(await mode(), /^y/);
  await ouvrir('index.html');
  assert.match(await mode(), /^y/);
  await page.emulateMedia({reducedMotion:'reduce'});
  assert.equal(await mode(), 'none');
  await ouvrir('besoins/protection.html#premier_pas');
  const titresLibres = () => el('.practice h2').evaluateAll(titres =>
    titres.length === 2 && titres.every(t => getComputedStyle(t).position !== 'sticky'));
  assert(await titresLibres());
  await page.emulateMedia({reducedMotion:'no-preference'});
  await page.setViewportSize({width:320, height:760});
  assert(await titresLibres());
  await page.setViewportSize({width:844, height:390});
  assert(await titresLibres());
  await page.setViewportSize({width:390, height:844});
  await page.evaluate(() => { document.documentElement.style.fontSize = '200%'; });
  assert(await titresLibres());
  await page.emulateMedia({media:'print'});
  assert(await titresLibres());
  await page.emulateMedia({media:'screen'});
  await ouvrir('references.html');
  assert.equal(await mode(), 'none');
  await ouvrir('besoins/protection.html');
  await el('.plan').tap();
  await el('label[for=ancrage]').tap();
  assert.equal(await mode(), 'none');
  assert.deepEqual(erreurs, []);
  console.log('Navigation, agrandissement du texte, orientation et exercice vérifiés.');
}
(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM || undefined});
  try { await tester(browser); } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
