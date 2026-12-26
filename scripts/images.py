"""Copie les pièces du dépôt fenohasina-pieces dans assets/images, prêtes pour les pages.

    python3 scripts/images.py ../fenohasina-pieces

L'ombre des pièces détourées est coupée net au bord du carré : ici elle s'efface avant d'y arriver.
L'objet lui-même, opaque, n'est pas touché.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent.parent
SORTIE = ICI / 'assets' / 'images'


def fond_doux(image, part=0.14, socle=8):
    """Retire le voile gris du fond et fait mourir l'ombre avant le bord."""
    pixels = np.asarray(image.convert('RGBA')).astype(float)
    haut, large = pixels.shape[:2]
    x = np.minimum(np.arange(large), np.arange(large)[::-1]) / (part * large)
    y = np.minimum(np.arange(haut), np.arange(haut)[::-1]) / (part * haut)
    x, y = (np.clip(v, 0, 1) for v in (x, y))
    bord = (x * x * (3 - 2 * x))[None, :] * (y * y * (3 - 2 * y))[:, None]
    alpha = pixels[..., 3]
    ombre = np.clip(alpha - socle, 0, None) * bord
    # Au-dessus de 150, c'est l'objet et son contour : ils restent entiers.
    objet = np.clip((alpha - 150) / 60, 0, 1)
    pixels[..., 3] = alpha * objet + ombre * (1 - objet)
    return Image.fromarray(pixels.round().astype('uint8'))


def main(pieces):
    besoins = json.loads((ICI / 'src/contenu/fr.json').read_text(encoding='utf-8'))['besoins']
    for nom in (b['image'] for b in besoins.values()):
        image = fond_doux(Image.open(pieces / 'images' / f'{nom}-detoure.webp'))
        image.save(SORTIE / f'{nom}-detoure.webp', quality=86, alpha_quality=90, method=6)
        image.resize((480, 480), Image.LANCZOS).save(
            SORTIE / f'{nom}-detoure-480.webp', quality=86, alpha_quality=90, method=6)
    formes = {}
    for forme, nom in (('wide', 'neuf-besoins'), ('tall', 'neuf-besoins-vertical')):
        image = fond_doux(Image.open(pieces / 'images' / f'{nom}-detoure.webp'), part=0.05)
        image.thumbnail((1600, 1600), Image.LANCZOS)
        image.save(SORTIE / f'{nom}.webp', quality=86, alpha_quality=90, method=6)
        zones = json.loads((pieces / 'images' / f'{nom}-zones.json').read_text(encoding='utf-8'))
        formes[forme] = {'taille': image.size, 'zones': zones}
    (ICI / 'src/contenu/zones.json').write_text(json.dumps(formes) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
