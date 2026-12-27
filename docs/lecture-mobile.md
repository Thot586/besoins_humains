# Lire et choisir sur téléphone

Une personne ouvre l'accueil ou reçoit un lien vers une fiche. Elle peut reconnaître une phrase, choisir un besoin
et trouver un premier pas. Si elle consulte un mot ou une étude, elle reprend là où elle lisait.
La barre mène au menu, à l'accueil et aux 2 rubriques. Le retour reprend le contexte précédent ou remonte à la page parente.
Les textes de fond, leurs réserves et les références restent lisibles en français et en anglais.

## La barre et le menu

Au téléphone, la barre porte la maison, le retour, « Menu », « Comprendre » et « Sources ». La langue et le thème sont
dans le menu. Sur un écran plus large, ils reviennent dans la barre, avec le nom du passage lu. Sous 360 px ou avec un
texte très agrandi, les 2 rubriques passent dans le menu, et le passage lu s'écrit à côté de « Menu ».
Sur une fiche, la fenêtre du menu porte le nom du besoin.

## Défilement

Le défilement est libre : la page reste où on l'a laissée. Dans une première version, elle se calait sur les titres.
Nous l'avons mesuré : au moins 1 arrêt sur 2 était déplacé, de 258 px au plus. Aucune étude ne montre que cela aide.

Le calage reste un réglage du menu, éteint au départ : « Quand je défile, s'arrêter sur les titres ». Le choix est gardé
dans ce navigateur, comme le thème. Il est suspendu si les mouvements sont réduits ou si l'écran est trop bas.

## Relier le premier pas aux autres pistes

En arrivant directement sur `#premier_pas`, la personne doit pouvoir nommer le besoin, le geste proposé
et son intérêt. Par exemple, prévoir un autre trajet si le dernier bus est passé donne une solution pour
rentrer. Les conseils sous le titre « Autres pistes pour se sentir en sécurité » sont des alternatives.
La personne peut en choisir une qui lui convient. Elle n’a pas à suivre toute une série d’étapes.

Sur téléphone, la carte de couleur et les pistes partagent un même cadre. Seul leur titre respectif
reste sous la barre pendant la lecture de chaque partie. La limite du parent le fait remonter.
Le défilement reste natif. Aucun script ne suit le doigt. La présentation sur deux colonnes de
l’ordinateur reste inchangée.

Les titres suivent le texte quand le cadre est étroit, la fenêtre basse, la barre libérée ou le mouvement
réduit. Ils restent aussi dans le texte sur papier et quand une commande de leur section a le focus au clavier.

Pour vérifier sur appareil, ouvrir directement Protection au premier pas, puis faire défiler lentement dans les
deux sens. Essayer de nommer l’action et son but sans remonter. Ouvrir les autres pistes, consulter une source
et revenir à la phrase. Le repère doit céder la place avant « Ce qui peut faire illusion ». Refaire l’essai
avec un texte agrandi et sur une autre fiche. Le confort de ce passage reste à observer avec des lecteurs.

## Les 25 points de l'audit

| N° | Changement à vérifier |
| --- | --- |
| 1 | Chaque appel ouvre sa source sur place. Fermer ramène au bon appel, même pour la deuxième citation du même livre. La bibliographie propose tous les retours. |
| 2 | Les définitions restent stables. La page derrière la fenêtre ne défile plus. |
| 3 | Les commandes pour les signes et le premier pas sont en tête des neuf fiches. |
| 4 | Si les zones des noms se touchent quand le texte grandit, les mêmes liens passent en liste illustrée. |
| 5 | Les six rubriques de Sources sont accessibles au téléphone. Chaque groupe ramène au plan. Le type de chaque étude est écrit en un mot : Synthèse, Essai, Observation ou Théorie. Il n'y a plus de sigle à ouvrir. La recherche locale accepte auteur, thème et année. |
| 6 | « Partir de mon ressenti » mène à la suite de l'accueil. « Comprendre », dans la barre, ouvre la théorie. |
| 7 | Les situations et les trois groupes passent avant les idées générales. La personne choisit librement son point de départ. |
| 8 | La consigne sur l'objet et la question sur le ressenti ont deux fonctions distinctes. |
| 9 | L'image profite de la largeur. L'espace au-dessus et au-dessous laisse la place au chemin par situation. |
| 10 | Sur téléphone, la vignette accompagne le nom et la phrase repère au lieu d'occuper tout le haut de la fiche. |
| 11 | Le menu signale le passage lu. Le clavier et les lecteurs d'écran disposent aussi du nom de la rubrique courante. Sur un écran large, il est écrit dans la barre. |
| 12 | Deux idées ouvrent chaque liste. Un volet nommé donne les deux compléments. Les réserves restent visibles. |
| 13 | Les besoins liés, les fiches voisines et la liste des neuf besoins précèdent la bibliographie. |
| 14 | Le lien du groupe indique son nom et le nombre de fiches. La maison et Retour gardent leurs fonctions respectives. |
| 15 | Les cinq réponses se comparent d'abord par leur effet. Leurs exemples restent dans le tableau. Sur téléphone, des lignes simples décrivent les effets. |
| 16 | « Faire le point » rappelle le besoin et l’étape à chaque question. Un exemple facultatif suit la même situation sur trois questions. Aucune saisie personnelle. La grille papier reste disponible. |
| 17 | « Trouver de l'aide » mène aux numéros, en bas de page. Le menu y mène aussi. |
| 18 | Les noms longs prennent toute la largeur de la carte de situation. |
| 19 | Les 94 appels sur les deux versions linguistiques ont des cibles d'au moins 44 × 44 px. |
| 20 | La fermeture replace le focus et marque le passage d'origine. La marque reste tant qu'on ne va pas ailleurs, même après un tour par un autre onglet. |
| 21 | Les ancres sautent directement au passage voulu. Les notes locales laissent l'historique intact. |
| 22 | La navigation principale, le plan et les liens de pied de page portent des noms accessibles distincts. |
| 23 | Chaque nom a son propre rectangle. Le contour de l'objet renvoie au même lien. Vérifier les deux séparément. |
| 24 | Au téléphone, le thème et la langue sont dans le menu, pour laisser la place aux rubriques. La langue est aussi au pied de la page. |
| 25 | La composition surveille la hauteur utile, la largeur et la taille du texte. Les mesures sont regroupées. La barre d'adresse réelle reste à vérifier sur appareil. |

## Reproduire les contrôles

Utiliser Node.js avec Playwright et Chromium pour les tests. Le site lui-même ne charge aucune de ces dépendances.
Depuis la racine du guide, vérifier la génération puis démarrer un serveur local.

```sh
python3 scripts/build.py --check
python3 -m http.server 8055 --bind 127.0.0.1
```

Dans un second terminal, depuis la même racine, avec Playwright installé et son navigateur disponible, lancer
`node tests/lecture.cjs`. La variable `CHROMIUM` accepte le chemin d'un autre exécutable. Pour un autre port,
passer l'adresse locale complète, avec la barre finale, en argument.

Les essais parcourent les 24 pages, les appels et les définitions. Ils activent les objets et les liens des deux
compositions puis vérifient les principaux gabarits en portrait, en paysage et avec un texte agrandi.
Le programme vérifie les destinations internes. Il ne valide ni le contenu scientifique ni les sites tiers.

## Essai à la main

- Sur « Faire le point », choisir Compréhension. Avancer puis, après une pause, retrouver le besoin et l’étape
  sans remonter. Ouvrir un exemple, revenir à la première question puis changer de besoin. Seul l’exemple de
  la question en cours doit être proposé. Sur papier ou sans script, retrouver les trois questions.
- Partir de « Je me sens coupable dès que je m'arrête ». Trouver le premier pas de Loisir, puis revenir à la phrase.
- Consulter la deuxième citation de Sonnentag et Fritz. Fermer, relire la phrase et ouvrir le menu.
- Dans Participation, déplier les autres effets, ouvrir « La réciprocité », faire glisser le doigt et fermer.
- Dans Sources, atteindre Identité et Liberté, dire de quel type est une étude, chercher « Neff » et effacer la recherche.
- Essayer une arrivée directe sur une fiche, la rotation, le retour système, la barre d'adresse qui se replie,
  le texte à 200 %, VoiceOver et TalkBack. Imprimer une fiche repliée puis la grille seule.

Ces contrôles sur téléphone physique et l'observation de lecteurs complètent l'émulation. Noter le temps,
les appuis accidentels et toute perte de position.

## Ce qui reste à établir

| Choix du guide | Observation avec une personne | Motif de révision |
| --- | --- | --- |
| Neuf entrées par objet et par nom | Demander une destination précise, puis proposer une situation ouverte à une autre personne. | Plusieurs appuis sur le même voisin ou impossibilité d’expliquer une différence. Accepter plusieurs choix motivés pour la situation. |
| Repère de retour | Après la seconde citation, faire reprendre la lecture à voix haute. Le passage est teinté et le lien entouré tant qu’il garde le focus. | La personne repart de la première citation ou le contour gêne les lignes voisines. |
| Calage des titres | Alterner lecture libre et calage sur deux fiches comparables. Inverser les ordres entre séances. Faire retrouver la ligne précédant le titre. | Personne ne l'allume, ou la ligne précédente se perd : retirer le réglage. |
| Exemple à la demande | Proposer une situation fictive. Vérifier si la personne trouve l’aide au besoin et peut ensuite imaginer une autre réponse. | L’aide passe inaperçue ou la personne croit devoir reproduire l’exemple. |

Les neuf situations de « Faire le point » sont inventées pour illustrer la démarche. Elles ne servent ni à
attribuer un score ni à interpréter une réponse. Conserver séparément les réussites sans aide, les abandons,
les erreurs et le confort rapporté. Un test du navigateur ne mesure pas la compréhension.
