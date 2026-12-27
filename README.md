# Besoins humains fondamentaux

Cours public en français et en anglais sur les 9 besoins humains décrits par Manfred Max-Neef (1991).

Auteur : **Dr FENOHASINA T.J. Felicien**, psychiatre.

## Les pages

| Page | Français | Anglais |
| --- | --- | --- |
| Accueil | `index.html` | `en/index.html` |
| Les 9 besoins | `besoins/*.html` | `en/needs/*.html` |
| Comprendre | `comprendre.html` | `en/understand.html` |
| Sources | `references.html` | `en/references.html` |

## Où modifier

| Quoi | Fichier |
| --- | --- |
| Les textes | `src/contenu/fr.json`, `src/contenu/en.json` |
| La liste des sources | `src/sources_fr.html`, `src/sources_en.html` |
| La mise en page | `scripts/build.py` |
| Le style | `assets/styles.css`, après le socle commun `vendor/socle/` (copie vérifiée : ne pas la modifier ici) |
| Le thème, la carte, l’exercice, la recherche et l’impression | `assets/main.js` |
| Les images | `assets/images/` |

Les pages HTML et `sitemap.xml` sont fabriqués : ne les modifiez pas à la main.

```bash
python3 scripts/build.py          # écrit les pages
python3 scripts/build.py --check  # sort 1 si une page n'est pas à jour
```

Dans un texte, `[[id]]` pose un appel de note vers la source `id`. `<em>(par ex. ...)</em>` met l'exemple à la ligne.
`<abbr title="définition">mot</abbr>` ajoute une définition qui s'ouvre au clic, au doigt ou au clavier. Sa tête porte
le mot et « Fermer ».

Pour « Faire le point », le champ `textes.comprendre.point.exemples` associe à chaque besoin une même
situation fictive déclinée en trois phrases, dans l’ordre des questions. Modifier les deux langues ensemble.
Le générateur vérifie la présence d’un exemple par question.

Sur chaque fiche, écrire dans `premier_pas` un seul geste que la personne peut essayer, dans `pourquoi`
ce qu’elle peut en attendre et dans `pistes_titre` le titre des alternatives. Le même titre se lit dans le
menu. Le nom du besoin vient de `nom`. Conserver les identifiants `premier_pas` et `nourrit` pour les liens partagés.

La barre du haut commence par l'accueil (maison), puis le retour sur les autres pages (`vendor/socle/naviguer.css` et
`naviguer.js`). Une page anglaise a l'accueil anglais. « Menu » mène aux passages de la page et aux autres rubriques. Au
téléphone, il porte aussi la langue et le thème. Les notes et définitions utilisent la fenêtre de lecture du socle 0.13.0.

[Retrouver les 25 changements et les parcours à vérifier](docs/lecture-mobile.md).

## Les images

Chaque besoin a une pièce, nommée dans le champ `image` du JSON, en 2 fichiers à fond transparent, pour les 2 thèmes :

- `<image>-detoure.webp` (1200 px) ;
- `<image>-detoure-480.webp` (480 px).

`neuf-besoins.webp` est l'image de l'accueil, `neuf-besoins-vertical.webp` la même en hauteur pour le téléphone. `src/contenu/zones.json` dit où
est chaque objet : un clic ouvre sa page. Les 9 noms se posent sur l’image quand il y a assez de place ; leur place est réglée à la main dans `NOMS`, au début de
`scripts/build.py`. Dans une fenêtre basse, les 9 noms forment une grille avec les petites images. `python3 scripts/images.py ../fenohasina-pieces`
refait les images et les zones.
Le texte de remplacement de chaque pièce est dans le champ `alt_image`.

## Voir le site

```bash
python3 -m http.server 8000
```

Puis ouvrir http://localhost:8000

## Mettre en ligne

Le cours est en ligne sur https://thot586.github.io/besoins_humains/ : `main` y est publié. Pour une autre adresse :

```bash
python3 set_base_url.py https://votre-domaine.fr
```

La commande change `scripts/build.py`, les pages, `sitemap.xml` et `robots.txt`.

## Licence

Contenu pédagogique. Auteur : Dr FENOHASINA T.J. Felicien.
