"""Fabrique les pages du guide à partir de src/contenu/*.json et src/sources_*.html.

python3 scripts/build.py          écrit les pages et sitemap.xml
python3 scripts/build.py --check  sort 1 si un fichier n'est pas à jour
"""
import html
import json
import pathlib
import posixpath
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE_URL = 'https://thot586.github.io/besoins_humains'
LANGS = ('fr', 'en')
DATA = {l: json.loads((ROOT / f'src/contenu/{l}.json').read_text(encoding='utf-8')) for l in LANGS}
ROUTES = {
    'home': {'fr': 'index.html', 'en': 'en/index.html'},
    'understand': {'fr': 'comprendre.html', 'en': 'en/understand.html'},
    'sources': {'fr': 'references.html', 'en': 'en/references.html'},
    **{k: {l: DATA[l]['besoins'][k]['page'] for l in LANGS} for k in DATA['fr']['besoins']},
}
# Les seuls textes écrits ici : les gestes de navigation, des noms lus par les lecteurs d'écran, et 1 description reprise.
LABELS = {
    'fr': {'source': 'Source', 'other': 'EN, English',
           'home': 'Accueil', 'previous': 'Retour', 'close': 'Fermer',
           'sources_desc': 'Références et méthodologie du guide sur les besoins humains fondamentaux.'},
    'en': {'source': 'Source', 'other': 'FR, Français',
           'home': 'Home', 'previous': 'Back', 'close': 'Close',
           'sources_desc': 'References and methodology of the guide on fundamental human needs.'},
}

# Le socle d'abord (copie vérifiée dans vendor/socle), la feuille du site ensuite.
STYLES = [f'vendor/socle/{name}.css'
          for name in ('polices/polices', 'jetons', 'base', 'luxe', 'luxe-nuit', 'barre', 'naviguer')]
STYLES.append('assets/styles.css')

# Où poser chaque nom sur la grande image : son centre, en % de l'image large puis de l'image en hauteur. Réglé à l'œil,
# pour ne pas cacher les objets. Ici et pas dans zones.json, que scripts/images.py réécrit.
NOMS = {
    'repas': ((42.3, 33.1), (37.7, 26)), 'parapluie': ((66.5, 41.7), (14.5, 41.2)), 'transat': ((84.7, 56), (72, 35)),
    'lettre': ((30, 51), (22, 70)), 'tablee': ((52, 63), (50, 55.5)), 'miroir': ((72.2, 74.5), (83, 56)),
    'connaissances': ((14.8, 70.8), (81, 92.5)), 'chevalet': ((37, 82), (39.5, 95)), 'cage': ((58.7, 93), (55.2, 78)),
}

# Icônes tracées à la main, sur une grille de 24.
ICONS = {
    'apporte': '<path d="M3.5 17.4c5.6-.2 11.4-.1 17 0M7 17.2c.1-3 2.3-5.3 5-5.2 2.800 0 4.900 2.3 5 5.200M12 5.8v3M5.2 9.3l2 2M18.9 9.2l-2.1 2M7.500 20.700h9"/>',
    'signes': '<path d="M5.8 3.9l1.600 15.200c.1.900.8 1.500 1.700 1.500h5.800c.9 0 1.600-.6 1.700-1.500l1.600-15.200M7.400 15.700c1.600-.9 3-.7 4.600 0 1.600.800 3 .8 4.600-.100"/>',
    'premier_pas': '<path d="M7.6 3.4c1.800 0 2.8 2 2.700 4.400-.1 2-.7 3.200-.8 4.700H5.800c-.2-1.6-1-2.800-1-4.8 0-2.4 1.100-4.300 2.8-4.300zM5.900 15.200h3.600c.1 1.6-.6 2.7-1.8 2.7s-1.9-1.1-1.8-2.7zM16.400 7.400c1.700 0 2.8 1.900 2.8 4.300 0 2-.8 3.200-1 4.800h-3.700c-.1-1.5-.7-2.7-.8-4.700-.1-2.4.9-4.4 2.7-4.4zM14.500 19.200h3.600c.1 1.6-.6 2.700-1.8 2.700s-1.9-1.100-1.8-2.700z"/>',
    'nourrit': '<path d="M12.100 20.400c-.2-2.800 0-5.600-.1-8.300M12 12.400c.1-3.700-2.600-6-6.800-5.700-.1 3.800 2.800 6.100 6.800 5.700zM12 10.500c0-3.500 2.700-6.2 6.800-6.100.1 4-2.700 6.300-6.800 6.100zM7.3 20.500c3.1-.2 6.300-.1 9.400 0"/>',
    'trompe': '<path d="M9.200 6.600c3 0 5.300 2.400 5.3 5.400s-2.400 5.500-5.4 5.400c-3 0-5.300-2.400-5.300-5.400s2.400-5.400 5.4-5.400z"/><path d="M14.800 6.600c3 0 5.400 2.400 5.400 5.400s-2.4 5.400-5.4 5.400-5.300-2.4-5.3-5.400 2.300-5.4 5.3-5.400z" stroke-dasharray="1.8 3"/>',
    'liens': '<path d="M9.300 14.700l5.400-5.400M11.200 7l1.600-1.600c1.600-1.600 4.200-1.600 5.800 0s1.6 4.200 0 5.800L17 12.800M12.800 17l-1.600 1.600c-1.6 1.6-4.200 1.6-5.8 0s-1.6-4.200 0-5.8L7 11.2"/>',
    'sources': '<path d="M12 6.7C9.900 5 7 4.600 3.8 5.1v13.3c3.200-.500 6.100-.100 8.2 1.6 2.100-1.700 5-2.100 8.2-1.600V5.1c-3.200-.500-6.100-.100-8.2 1.6zM12 6.800v13"/>',
    'left': '<path d="M19.500 12.100c-5-.2-10-.1-15 0M10.500 6l-6 6 6 6.100"/>',
    'right': '<path d="M4.500 12.100c5-.2 10-.1 15 0M13.500 6l6 6-6 6.100"/>',
    'up': '<path d="M12.100 19.5c-.2-5-.1-10 0-15M6 10.500l6-6 6.100 6"/>',
    'moon': '<path d="M19.800 14.300A8.200 8.200 0 1 1 9.700 4.200a6.500 6.500 0 0 0 10.1 10.1z"/>',
    'sun': '<circle cx="12" cy="12" r="4.200"/><path d="M12 2.8v2.4M12 18.8v2.400M2.8 12h2.400M18.8 12h2.400M5.500 5.500l1.700 1.700M16.8 16.8l1.700 1.700M5.500 18.500l1.700-1.700M16.8 7.2l1.700-1.700"/>',
    'alert': '<path d="M12 3.600l8.8 15.600H3.200zM12 9.800v4.300M12 16.6v.2"/>',
    'print': '<path d="M7 8.5V3.8h10v4.7M7 17H4.200V9h15.600v8H17M7 14h10v6.2H7z"/>',
}


def icon(name, cls='icon'):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def brand_mark(keys, groups):
    """9 socles en losange, 1 rangée de la couleur de chaque groupe."""
    cells = []
    for n, key in enumerate(keys):
        row, col = divmod(n, 3)
        x, y = 16 + (col - row) * 7.6, 16 + (col + row - 2) * 7.6
        cells.append(f'<rect class="g-{groups[key]}" x="{x - 3.5:.1f}" y="{y - 3.5:.1f}" width="7" height="7" rx="1.8" '
                     f'transform="rotate(45 {x:.1f} {y:.1f})"/>')
    return f'<svg class="mark" viewBox="-4 -4 40 40" aria-hidden="true">{"".join(cells)}</svg>'


def plain(s):
    """Texte sans balise ni appel de note, pour un attribut."""
    return html.escape(html.unescape(re.sub(r'\[\[\w+\]\]|<[^>]+>', '', s)), quote=True)


class Page:
    def __init__(self, lang, key):
        self.lang, self.key, self.path = lang, key, ROUTES[key][lang]
        self.d, self.t = DATA[lang], DATA[lang]['textes']
        self.l = LABELS[lang]
        self.notes = {}  # id de source -> liste des ancres des appels
        self.defs = 0
        self.ui = self.t['lecture']
        self.entries = []

    def url(self, target):
        """Adresse relative d'un fichier du site depuis cette page."""
        return posixpath.relpath(target, posixpath.dirname(self.path) or '.')

    def link(self, key):
        return self.url(ROUTES[key][self.lang])

    def rich(self, s):
        """Met en forme un texte du JSON : exemples, définitions, appels de note, espaces."""
        # L'exemple passe à la ligne ; la ponctuation qui le suit reste avec la phrase.
        s = re.sub(r'\s*<em>\((.*?)\)</em>([.,;:!?]*)((?:\[\[\w+\]\])*)', r'\2\3 <span class="ex">\1</span>', s)
        s = re.sub(r'<abbr title="([^"]*)">(.*?)</abbr>', self._term, s)
        # Le type d'une étude s'écrit en un mot : un sigle demanderait une explication à chaque source.
        s = re.sub(r'(<span class="ref-tag (\w+)">)\w+</span>\s*', lambda m: f'{m[1]}{self.t["sources"]["types"][m[2]]}</span> ', s)
        if self.lang == 'fr':
            s = re.sub(r' (?=[:;?!»])|(?<=«) ', '\u00a0', s)
        s = re.sub(r'(?<![\w-])(\d+) (?=[^\W\d])', '\\1\u00a0', s)
        return re.sub(r'\[\[(\w+)\]\]', self._note, s)

    def _term(self, m):
        self.defs += 1
        i = f'def-{self.defs}'
        return (f'<button type="button" class="term" data-lecture="explication" data-extrait="{i}" '
                f'aria-haspopup="dialog">{m[2]}</button><span class="def" id="{i}">{m[1]}</span>')

    def _note(self, m):
        anchors = self.notes.setdefault(m[1], [])
        number = list(self.notes).index(m[1]) + 1
        anchors.append(f'appel-{number}-{len(anchors) + 1}')
        return (f'\u2060<a class="note" id="{anchors[-1]}" href="#{m[1]}" '
                f'data-lecture="explication" data-extrait="ref-{number}" aria-haspopup="dialog" '
                f'aria-label="{self.l["source"]} {number}">{number}</a>')

    def footnotes(self):
        if not self.notes:
            return ''
        items = []
        for number, (source, anchors) in enumerate(self.notes.items(), 1):
            backs = ''.join(
                f'<a class="back" href="#{anchor}" aria-label="{self.ui["appel"].format(i, number)}">'
                f'{icon("up")}{i if len(anchors) > 1 else ""}</a>' for i, anchor in enumerate(anchors, 1))
            items.append(f'<li id="{source}"><p id="ref-{number}">{self.rich(self.d["sources"][source])}</p>'
                         f'<div>{backs}</div></li>')
        return (f'<section data-ancre class="footnotes" id="sources" aria-labelledby="h-sources">\n'
                f'{self.heading("sources", self.t["besoin"]["sources"])}\n<ol>\n' + '\n'.join(items) + '\n</ol>\n</section>')

    def heading(self, ident, title, level=2, medal=False):
        picto = f'<span class="lx-medaillon">{icon(ident)}</span>' if medal else icon(ident)
        return f'<h{level} id="h-{ident}">{picto}<span>{title}</span></h{level}>'

    def toc(self, entries):
        items = ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in entries)
        return (f'<nav class="toc lx-carte" id="sommaire" aria-labelledby="h-toc"><p id="h-toc">{self.t["besoin"]["dans_page"]}</p>'
                f'<ul>{items}</ul></nav>')

    def help(self):
        return f'<a class="help" href="#aide">{self.ui["aide"]}</a>'

    def picture(self, name, alt, sizes, first=False):
        """La pièce détourée, en 2 tailles : la niche du socle fait son fond dans les 2 thèmes."""
        base = self.url(f'assets/images/{name}-detoure')
        load = 'fetchpriority="high"' if first else 'loading="lazy"'
        return (f'<img src="{base}-480.webp" srcset="{base}-480.webp 480w, {base}.webp 1200w" sizes="{sizes}" '
                f'width="1200" height="1200" alt="{alt}" {load} decoding="async">')


def shell(p, title, description, body, kind):
    t, nav = p.t, p.t['nav']
    other = 'en' if p.lang == 'fr' else 'fr'

    def absolute(lang):
        return f'{BASE_URL}/' + re.sub(r'(^|/)index\.html$', r'\1', ROUTES[p.key][lang])

    def menu(key, label, cls=''):
        current = ' aria-current="page"' if key == p.key else ''
        c = f' class="{cls}"' if cls else ''
        return f'<a{c} href="{p.link(key)}"{current}>{label}</a>'

    home_only = kind == 'home'
    sheets = STYLES[:-1] + (['vendor/socle/ecran.css'] if home_only else []) + STYLES[-1:]
    styles = '\n'.join(f'<link rel="stylesheet" href="{p.url(path)}">' for path in sheets)
    modules = ''.join(f'\n<script type="module" src="{p.url(f"vendor/socle/{name}.js")}"></script>'
                      for name in ('barre', 'naviguer', *(['ecran'] if home_only else [])))
    author, role = t['auteur'].replace('T.J. ', 'T.J.' + chr(160)).rsplit(', ', 1)
    footer_links = ''.join(f'<li>{menu(k, nav[n])}</li>' for k, n in
                           (('home', 'accueil'), ('understand', 'comprendre'), ('sources', 'sources')))
    groups = {k: b['groupe'] for k, b in p.d['besoins'].items()}
    home_current = ' aria-current="page"' if p.key == 'home' else ''
    # La maison et la flèche : la page parente est l'accueil de la langue. Depuis une page anglaise, data-site garde le
    # retour vers la page française d'où l'on vient.
    gestures = (f'<a class="barre-accueil lx-touche lx-touche--petite" href="{p.link("home")}"{home_current}>'
                f'<span>{p.l["home"]}</span></a>')
    if p.key != 'home':
        root = p.url('.') + '/'
        site = f' data-site="{root}"' if p.lang != 'fr' else ''
        gestures += (f'\n<a class="barre-retour lx-touche lx-touche--petite" href="{p.link("home")}"{site}>'
                     f'<span>{p.l["previous"]}</span></a>')
    safety = re.sub(r'<strong>(\d+)</strong>', r'<a class="call" href="tel:\1"><strong>\1</strong></a>', p.rich(t['securite']))
    ui = p.ui
    language = (f'<a class="lx-touche lx-touche--petite lang" href="{p.url(ROUTES[p.key][other])}" '
                f'lang="{other}" hreflang="{other}" aria-label="{p.l["other"]}">{other.upper()}</a>')
    # Le menu d'une fiche porte aussi son nom : en bas de page, la tête de la fiche n'est plus à l'écran.
    title_menu = f'{ui["menu"]} · {p.d["besoins"][p.key]["nom"]}' if kind == 'need' else ui['menu']
    theme = (f'type="button" aria-label="{nav["theme"]}">{icon("moon", "icon moon")}{icon("sun", "icon sun")}</button>')
    plan = ''.join(f'<a href="#{section}" data-court="{plain(short)}">{name}</a>' for section, name, short in p.entries)
    snap = '' if kind == 'sources' else (
        '<div class="snap"><input type="checkbox" id="ancrage">'
        f'<label class="lx-choix" for="ancrage"><span class="lx-clou" aria-hidden="true"></span>{ui["ancrage"]}</label></div>')
    close = f'<button type="button" class="lx-touche lx-touche--petite fenetre-fermer">{p.l["close"]}</button>'
    return f'''<!DOCTYPE html>
<html lang="{p.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f6f3ec" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1f23" media="(prefers-color-scheme: dark)">
<link rel="icon" type="image/svg+xml" href="{p.url('assets/favicon.svg')}">
{styles}
<link rel="alternate" hreflang="fr" href="{absolute('fr')}">
<link rel="alternate" hreflang="en" href="{absolute('en')}">
<link rel="alternate" hreflang="x-default" href="{absolute('fr')}">
<script>try{{var t=localStorage.getItem('theme');if(t==='light'||t==='dark')document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<script defer src="{p.url('assets/main.js')}"></script>{modules}
<noscript><style>.def {{ display: inline }} .term {{ text-decoration: none }} .def::before {{ content: ' (' }} .def::after {{ content: ')' }}</style></noscript>
</head>
<body class="luxe page-{kind}">
<a class="skip lx-touche lx-touche--petite" href="#main">{nav['contenu']}</a>
<header class="top barre-fixe">
<div class="wrap">
{gestures}
<p class="brand">{brand_mark(list(groups), groups)}<span>{t['site']}</span></p>
<nav class="menu" aria-label="{ui['principal']}">
<a href="#navigation" class="lx-touche lx-touche--petite plan" data-lecture="menu" aria-haspopup="dialog">
<span class="bars" aria-hidden="true"></span><span>{ui['menu']}</span> <span data-repere></span></a>
{menu('understand', nav['comprendre'], 'direct')}{menu('sources', nav['sources'], 'direct')}
{language}
</nav>
<button class="theme theme-barre lx-touche lx-touche--petite" {theme}
</div>
</header>
<dialog id="menu" class="fenetre-lecture lx-carte" aria-labelledby="titre-menu">
<div class="fenetre-tete"><h2 id="titre-menu">{title_menu}</h2>
<button class="lx-touche lx-touche--petite fenetre-info" type="button" aria-expanded="false" aria-controls="a-propos"><span>{ui['info']}</span></button>
{close}</div>
<p class="fenetre-dit" hidden id="a-propos">{ui['explication']}</p>
<nav data-plan aria-labelledby="titre-page"><h3 id="titre-page">{t['besoin']['dans_page']}</h3>{plan}<a href="#aide">{ui['aide']}</a></nav>
<nav class="more" aria-labelledby="titre-guide"><h3 id="titre-guide">{ui['rubrique']}</h3>{menu('home', nav['accueil'])}{menu('understand', nav['comprendre'])}{menu('sources', nav['sources'])}
<div>{language}<button class="theme lx-touche lx-touche--petite" {theme}</div></nav>
{snap}
</dialog>
<dialog id="explication" class="fenetre-lecture lx-carte" aria-labelledby="titre-note">
<div class="fenetre-tete"><h2 id="titre-note"></h2>{close}</div>
<div data-contenu></div>
</dialog>
<main id="main">
{body}
<div class="wrap alert" id="aide"><p class="safety lx-creux lx-creux--garde">{icon('alert')}<span>{safety}</span></p></div>
</main>
<footer class="lx-bande lx-bande--bas lx-pied">
<p><strong>{author}</strong><span>{role}</span></p>
<nav id="navigation" aria-label="{ui['pied']}"><ul>{footer_links}<li>{language}</li><li><button type="button" class="print">{nav['imprimer']}</button></li></ul></nav>
</footer>
</body>
</html>
'''


def titled(p, name):
    return f'{plain(name)}{chr(160) + ":" if p.lang == "fr" else ":"} {p.t["site"]}'


def rounded(corners, part=0.14):
    """Le tour du socle, coins arrondis, en tracé SVG."""
    def between(m, n):
        return ' '.join(f'{u + (v - u) * part:.2f}' for u, v in zip(m, n))
    steps = []
    for i, corner in enumerate(corners):
        before, after = corners[i - 1], corners[(i + 1) % len(corners)]
        steps.append(f'{"L" if i else "M"}{between(corner, before)}Q{corner[0]} {corner[1]} {between(corner, after)}')
    return ''.join(steps) + 'Z'


def needs_map(p):
    """Les 9 besoins, rangés par groupe : sur la grande image, chaque nom et chaque objet est un lien. Dans une fenêtre
    basse, les mêmes liens forment une grille avec les petites images (styles.css).
    2 grandes images : large, et haute pour le téléphone. Chacune a ses zones, mesurées au moment du rendu."""
    shapes = json.loads((ROOT / 'src/contenu/zones.json').read_text(encoding='utf-8'))
    groups = []
    for g, (name, _) in p.t['groupes'].items():
        items = []
        for key, need in p.d['besoins'].items():
            if need['groupe'] != g:
                continue
            drawings, places = '', ''
            for (shape, axes), (x, y) in zip((('wide', 'xy'), ('tall', 'uv')), NOMS[need['image']]):
                zone = shapes[shape]['zones'][need['image']]
                outline = ' '.join(f'{u},{v}' for u, v in zone['contour'])
                drawings += (f'<svg class="{shape}" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'
                             f'<path d="{rounded(zone["socle"])}"/><polygon data-objet="{key}" points="{outline}"/></svg>')
                places += f'--{axes[0]}:{x}%;--{axes[1]}:{y}%;'
            small = p.url(f'assets/images/{need["image"]}-detoure-480.webp')
            items.append(f'''<li>{drawings}<a id="objet-{key}" data-ec-cible class="tag" href="{p.link(key)}" style="{places}" aria-describedby="phrase-{key}">
<span class="ec-image"><img src="{small}" width="480" height="480" alt="" loading="lazy" decoding="async"></span>
<span class="nom lx-carte">{need['nom']}</span></a></li>''')
        groups.append(f'<li class="g-{g}"><p class="map-groupe">{name}</p>\n<ul>\n' + '\n'.join(items) + '\n</ul></li>')
    sizes = {shape: f'width="{v["taille"][0]}" height="{v["taille"][1]}"' for shape, v in shapes.items()}
    return (f'<div class="map">\n<picture><source media="(max-width: 43.99em)" srcset="{p.url("assets/images/neuf-besoins-vertical.webp")}" {sizes["tall"]}>'
            f'<img src="{p.url("assets/images/neuf-besoins.webp")}" {sizes["wide"]} '
            f'alt="{plain(p.t["accueil"]["alt_image"])}" fetchpriority="high"></picture>\n<ul class="map-groupes">\n'
            + '\n'.join(groups) + '\n</ul>\n</div>')


def home(p):
    a, needs = p.t['accueil'], p.d['besoins']
    ui = p.ui
    p.entries = [('h-accueil', ui['carte'], ui['carte']), ('besoins', ui['situation'], ui['phrases'])]
    p.entries += [(g, name, name) for g, (name, _) in p.t['groupes'].items()]
    p.entries += [('ideas', a['idees_titre'], a['idees_titre']), ('sources', p.t['besoin']['sources'], p.t['nav']['sources'])]
    choices = ''.join(f'<a class="g-{g}" href="#{g}">{name}</a>' for g, (name, _) in p.t['groupes'].items())
    intro = p.rich(a['chapo'])
    ideas = ''.join(f'<li class="lx-carte"><span class="lx-medaillon" aria-hidden="true">{n}</span>'
                    f'<h3>{p.rich(h)}</h3><p>{p.rich(x)}</p></li>' for n, (h, x) in enumerate(a['idees'], 1))
    quote = ('«\u00a0', '\u00a0»') if p.lang == 'fr' else ('“', '”')
    groups = []
    for g, (name, about) in p.t['groupes'].items():
        cards = ''.join(f'''
<li><a class="card lx-carte lx-carte--touche" href="{p.link(k)}">
<span class="lx-niche">{p.picture(b['image'], '', '(min-width: 44em) 22rem, (min-width: 30em) 12rem, 42vw')}</span>
<h4>{b['nom']}</h4><div><p class="sub">{p.rich(b['sous_titre'])}</p><p class="quote" id="phrase-{k}">{quote[0]}{p.rich(b['signe_court'])}{quote[1]}</p></div>
</a></li>''' for k, b in needs.items() if b['groupe'] == g)
        groups.append(f'<section data-ancre class="group g-{g}" id="{g}" aria-labelledby="h-{g}">\n'
                      f'<header><h3 id="h-{g}">{name}</h3><p>{p.rich(about)}</p></header>\n<ul class="cards">{cards}\n</ul>\n</section>')
    body = f'''<div class="wrap">
<section data-ancre class="ec-premier accueil" data-serre="3" data-ec-repli="3" aria-labelledby="h-accueil">
<div class="accueil-titre">
<h1 id="h-accueil">{a['titre']}</h1>
<p class="question">{p.rich(a['question'])}</p>
</div>
<div class="accueil-choix">
{needs_map(p)}
</div>
<div class="accueil-suite">
<a class="lx-touche lx-touche--pleine" href="#besoins">{ui['situation']}</a>
{p.help()}
</div>
</section>
<section data-ancre class="needs" id="besoins" aria-labelledby="h-needs">
<h2 id="h-needs">{p.rich(a['liste_titre'])}</h2>
<p class="intro">{p.rich(a['liste_chapo'])}</p>
<nav class="groups" aria-label="{a['liste_titre']}">{choices}</nav>
<p class="group-note">{p.rich(a['liste_note'])}</p>
{chr(10).join(groups)}
</section>
<section data-ancre class="ideas" id="ideas" aria-labelledby="h-ideas">
<h2 id="h-ideas">{a['idees_titre']}</h2>
<p class="intro">{intro}</p>
<ol>{ideas}</ol>
</section>
{p.footnotes()}
</div>'''
    return shell(p, titled(p, a['titre']), plain(a['chapo']), body, 'home')


def need(p):
    b, u, nav, needs = p.d['besoins'][p.key], p.t['besoin'], p.t['nav'], p.d['besoins']
    g = b['groupe']
    name = p.t['groupes'][g][0]
    ui = p.ui
    sections = ['apporte', 'signes', 'premier_pas', 'nourrit', 'trompe', 'liens', 'sources']
    titles = {**u, 'nourrit': b['pistes_titre']}
    p.entries = [('fiche', b['nom'], b['nom'])] + [(k, titles[k], f'{b["nom"]} · {s}') for k, s in zip(sections, ui['courts'])]
    head = f'''<header data-ancre class="need-head" id="fiche">
<div>
<h1>{b['nom']}</h1>
<p class="sub">{p.rich(b['sous_titre'])}</p>
</div>
<span class="lx-niche">{p.picture(b['image'], plain(b.get('alt_image', '')), '(min-width: 48em) 26rem, 24vw', first=True)}</span>
<div class="begin">
<div class="actions-need"><a class="lx-touche lx-touche--petite" href="#signes">{ui['signes']}</a>
<a class="lx-touche lx-touche--petite lx-touche--pleine" href="#premier_pas">{ui['pas']}</a></div>
{p.help()}
<p class="lead">{p.rich(b['texte'])}</p>
<p class="where"><a href="{p.link('home')}#{g}">{ui['groupe'].format(name)}</a></p>
</div>
</header>'''

    def listing(key, note=None):
        items = [f'<li>{p.rich(x)}</li>' for x in b[key]]
        extra = f'\n<p class="aside lx-creux">{p.rich(u[note])}</p>' if note else ''
        return (f'<section data-ancre class="part lx-carte {key}" id="{key}" aria-labelledby="h-{key}">\n{p.heading(key, titles[key])}\n'
                f'<ul>{"".join(items[:2])}</ul>{extra}\n'
                f'<details><summary>{ui["plus"][key]}</summary><ul>{"".join(items[2:])}</ul></details>\n</section>')

    # Un seul exemple, puis des alternatives. Les deux ancres restent accessibles depuis le menu.
    parts = [listing('apporte'), listing('signes', 'signes_note')]
    step_title = f'{b["nom"]} · {u["premier_pas"]}'
    parts.append(f'''<div class="practice">
<section data-ancre class="step lx-carte lx-carte--grande" id="premier_pas" aria-labelledby="h-premier_pas">
{p.heading('premier_pas', step_title, medal=True)}
<p>{p.rich(b['premier_pas'])}</p>
<p class="why">{p.rich(b['pourquoi'])}</p>
</section>
{listing('nourrit')}
</div>''')
    parts.append(listing('trompe', 'trompe_note'))
    links = ''.join(
        f'<li class="g-{needs[x["vers"]]["groupe"]}"><a class="lx-carte lx-carte--touche" href="{p.link(x["vers"])}">'
        f'<span class="lx-niche lx-niche--petite">{p.picture(needs[x["vers"]]["image"], "", "7rem")}</span>'
        f'<span><strong>{needs[x["vers"]]["nom"]}</strong> <span>{p.rich(x["raison"])}</span></span></a></li>'
        for x in b['liens'])
    parts.append(f'<section data-ancre class="part together" id="liens" aria-labelledby="h-liens">\n'
                 f'{p.heading("liens", u["liens"])}\n<ul>{links}</ul>\n</section>')

    keys = list(needs)
    i = keys.index(p.key)

    def step(j, cls, label, arrow):
        if not 0 <= j < len(keys):
            return ''
        return (f'<a class="{cls} lx-carte lx-carte--touche" href="{p.link(keys[j])}">{icon(arrow)}<span><span>{label}</span> '
                f'<strong>{needs[keys[j]]["nom"]}</strong></span></a>')

    pager = (f'<nav class="pager" aria-labelledby="h-pager">{step(i - 1, "prev", nav["precedent"], "left")}'
             f'{step(i + 1, "next", nav["suivant"], "right")}'
             f'<a class="all lx-touche" id="h-pager" href="{p.link("home")}#besoins">{nav["tous"]}</a></nav>')
    body = (f'<article class="wrap g-{g}">\n{head}\n<div class="pairs">\n' + '\n'.join(parts)
            + f'\n{pager}\n{p.footnotes()}\n</div>\n</article>')
    return shell(p, titled(p, b['nom']), plain(b['description']), body, 'need')


def understand(p):
    c, needs, groups = p.t['comprendre'], p.d['besoins'], p.t['groupes']
    words = c['legende']
    shapes = {'vise': '<circle cx="12" cy="12" r="8" fill="currentColor"/>',
              'nourrit': '<path d="M12 4v16M4 12h16"/>',
              'gene': '<circle cx="12" cy="12" r="8.500"/><path d="M6 18 18 6"/>'}

    def shape(kind):
        return (f'<svg class="shape" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.600" '
                f'stroke-linecap="round" aria-hidden="true">{shapes[kind]}</svg>')

    def part(x):
        return (f'<section data-ancre class="text" id="{x["id"]}" aria-labelledby="h-{x["id"]}">\n<h2 id="h-{x["id"]}">{x["titre"]}</h2>\n'
                + ''.join(f'<p>{p.rich(t)}</p>' for t in x['texte']) + '\n</section>')

    first, second, third = c['parties']
    legend = ''.join(f'<li class="k-{k}">{shape(k)}{words[k]}</li>' for k in ('vise', 'nourrit', 'gene'))
    group_head = ''.join(f'<th class="g-{g}" scope="colgroup" colspan="{sum(b["groupe"] == g for b in needs.values())}">'
                         f'{name}</th>' for g, (name, _) in groups.items())
    cols = ''.join(f'<th class="g-{b["groupe"]}" scope="col"><a href="{p.link(k)}"><span>{b["nom"]}</span></a></th>'
                   for k, b in needs.items())
    rows = []
    for s in c['sortes']:
        cells = []
        for k, b in needs.items():
            kind = next((w for w in ('vise', 'nourrit', 'gene') if k in s[w]), None)
            if kind:
                cells.append(f'<td role="cell" class="k-{kind}">{shape(kind)}<span class="who">{b["nom"]}</span> '
                             f'<span class="word">{words[kind]}</span></td>')
            else:
                cells.append('<td role="cell" class="none"></td>')
        note = f'<p>{p.rich(s["note"])}</p>' if s.get('note') else ''
        rows.append(f'<tr id="type-{len(rows) + 1}" role="row"><th role="rowheader" scope="row"><strong>{p.rich(s["nom"])}</strong>'
                    f'<span class="term-name">{s["terme"]}</span><span class="example">{p.rich(s["exemple"])}</span>{note}</th>'
                    + ''.join(cells) + '</tr>')
    table = f'''<div class="kinds">
<ul class="legend">{legend}</ul>
<table role="table" aria-labelledby="h-{third['id']}">
<thead><tr><td rowspan="2"></td>{group_head}</tr><tr>{cols}</tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody>
</table>
</div>'''
    point, application = c['point'], c['application']
    ui = p.ui
    p.entries = [('main', c['titre'], ui['haut'])] + [(x['id'], x['titre'], x['titre']) for x in c['parties']]
    p.entries += [
        ('application', application['titre'], application['titre']),
        ('point', point['titre'], point['titre']),
        ('limites', c['limites']['titre'], c['limites']['titre']),
        ('sources', p.t['besoin']['sources'], p.t['nav']['sources']),
    ]
    overview = ''.join(f'<li><a href="#type-{i}">{s["nom"]}</a></li>' for i, s in enumerate(c['sortes'], 1))
    options = []
    for k, b in needs.items():
        # Les trois exemples racontent une seule situation fictive pour chaque besoin.
        examples = point['exemples'][k]
        if len(examples) != len(point['questions']) or not all(v.strip() for v in examples):
            raise ValueError(f"{p.lang} / {k} : il faut un exemple par question")
        attrs = ' '.join(f'data-q{i}="{plain(v)}"' for i, v in enumerate(examples))
        options.append(f'<option value="{p.link(k)}" {attrs}>{b["nom"]}</option>')
    questions = ''.join(f'<li><span class="lx-medaillon" aria-hidden="true">{n}</span>'
                        f'<span><span class="step-context" hidden><span class="selected-need"></span> · {ui["etape"].format(n)}</span>'
                        f'{p.rich(q)}</span></li>'
                        for n, q in enumerate(point['questions'], 1))
    check = f'''<section data-ancre class="check lx-carte lx-carte--grande" id="point" aria-labelledby="h-point">
<h2 id="h-point">{point['titre']}</h2>
<p>{p.rich(point['texte'])}</p>
<div class="exercise" hidden>
<label for="besoin">{ui['choix']}</label>
<select id="besoin" class="lx-champ">{''.join(options)}</select>
<p>{ui['rien']}</p>
</div>
<div class="guidance">
<ol>{questions}</ol>
<details class="hint" hidden><summary>{ui['exemple']}</summary><p></p></details>
</div>
<div class="exercise" hidden>
<button type="button" class="lx-touche lx-touche--petite before">{ui['avant']}</button>
<button type="button" class="lx-touche lx-touche--petite forward" data-fin="{ui['fin']}">{ui['suite']}</button>
<a class="open-need" href="{p.link(next(iter(needs)))}">{ui['ouvrir']}</a>
</div>
<button type="button" class="lx-touche lx-touche--pleine print-grid">{icon('print')}{point['bouton']}</button>
</section>'''
    practice = f'''<section data-ancre class="application part lx-carte" id="application" aria-labelledby="h-application">
<h2 id="h-application">{p.rich(application['titre'])}</h2>
{''.join(f'<p>{p.rich(t)}</p>' for t in application['situation'])}
<ol>{''.join(f'<li>{p.rich(q)}</li>' for q in application['questions'])}</ol>
<details><summary>{p.rich(application['bouton'])}</summary>
{''.join(f'<p>{p.rich(t)}</p>' for t in application['correction'])}
</details>
</section>'''
    limits = f'''<section data-ancre class="text" id="limites" aria-labelledby="h-limites">
<h2 id="h-limites">{c['limites']['titre']}</h2>
<p>{p.rich(c['limites']['texte'])}</p>
</section>'''
    heads = ''.join(f'<th scope="col">{p.rich(q)}</th>' for q in point['questions'])
    lines = ''.join(f'<tr><th scope="row">{b["nom"]}</th><td></td><td></td><td></td></tr>' for b in needs.values())
    sheet = f'''<div class="sheet" aria-hidden="true">
<p class="sheet-title">{point['titre']}</p>
<p>{p.rich(point['texte'])}</p>
<table><thead><tr><th scope="col">{point['colonne']}</th>{heads}</tr></thead><tbody>{lines}</tbody></table>
<p class="sheet-foot">{p.t['site']}, {p.t['auteur']}</p>
</div>'''
    body = f'''<div class="wrap">
<header data-ancre class="page-head">
<h1>{p.rich(c['titre'])}</h1>
<div class="shortcuts"><a class="lx-touche lx-touche--pleine" href="#point">{point['titre']}</a>
<a href="#{third['id']}">{ui['comparer']}</a></div>{p.help()}
<p class="lead">{p.rich(c['chapo'])}</p>
</header>
<div class="pairs">
{part(first)}
{part(second)}
</div>
{part(third)}
<ol class="overview">{overview}</ol>
{table}
{practice}
<p class="remember">{p.rich(c['retenir'])}</p>
<div class="pairs">
{check}
{limits}
</div>
{p.footnotes()}
</div>
{sheet}'''
    return shell(p, titled(p, c['titre']), plain(c['description']), body, 'understand')


def sources(p):
    source = (ROOT / f'src/sources_{p.lang}.html').read_text(encoding='utf-8')
    lede, content = source.split('\n', 1)
    title = p.t['sources']['titre']
    entries = re.findall(r'<section[^>]* id="([^"]+)"[^>]*>\s*<h2>(.*?)</h2>', content)
    toc = p.toc(entries)
    p.entries = [('sommaire', p.ui['sommaire'], p.ui['plan'])]
    p.entries += [(k, title, title.split('&')[0].split(',')[0]) for k, title in entries]
    content = content.replace('</section>', f'<a class="to-plan" href="#sommaire">{p.ui["retour"]}</a></section>')
    body = f'''<div class="wrap">
<header class="page-head">
<h1>{title}</h1>
{p.rich(lede)}
</header>
<search class="find" hidden>
<label for="auteur">{p.ui['chercher']}</label>
<div><input type="search" class="lx-champ" id="auteur" autocomplete="off" spellcheck="false">
<button class="lx-touche lx-touche--petite" type="button">{p.ui['effacer']}</button></div>
<p role="status" data-none="{p.ui['aucun']}" data-count="{p.ui['liste']}"></p>
</search>
<div class="columns">
{toc}
<div class="reading">
{p.rich(content).strip()}
</div>
</div>
</div>'''
    return shell(p, titled(p, title), plain(p.l['sources_desc']), body, 'sources')


def sitemap():
    urls = []
    for routes in ROUTES.values():
        pair = {l: f'{BASE_URL}/' + re.sub(r'(^|/)index\.html$', r'\1', routes[l]) for l in LANGS}
        links = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{pair[l]}"/>' for l in LANGS)
        links += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{pair["fr"]}"/>'
        urls += [f'  <url>\n    <loc>{pair[l]}</loc>{links}\n  </url>' for l in LANGS]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
            '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(urls) + '\n</urlset>\n')


def outputs():
    render = {'home': home, 'understand': understand, 'sources': sources}
    for key, routes in ROUTES.items():
        for lang in LANGS:
            yield routes[lang], render.get(key, need)(Page(lang, key))
    yield 'sitemap.xml', sitemap()


def main(check):
    stale = 0
    for path, content in outputs():
        target = ROOT / path
        if target.exists() and target.read_text(encoding='utf-8') == content:
            continue
        stale += 1
        if check:
            print(f'à refaire : {path}')
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding='utf-8')
            print(f'écrit : {path}')
    return 1 if check and stale else 0


if __name__ == '__main__':
    sys.exit(main('--check' in sys.argv[1:]))
