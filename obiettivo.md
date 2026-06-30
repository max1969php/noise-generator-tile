mi serve uno script per generare una tile .png 512 x512 con noise random, con dei parametri epr gestire la densità ela sfumatura da cli . scegli tu il linguaggio più adatto

Per questo sceglierei Python con Pillow e NumPy.

Motivi:

genera PNG velocemente;
è multipiattaforma;
facile da installare (pip install pillow numpy);
puoi aggiungere in futuro Perlin Noise, Simplex, Void-and-Cluster, Gaussian Blur, ecc.;
può essere usato sia da CLI che come libreria.

Ti propongo una CLI con questi parametri:

usage: noise_tile.py

--size Dimensione della tile (default 512)
--density Percentuale di pixel attivi (0.0-1.0)
--min Luminosità minima
--max Luminosità massima
--blur Blur gaussiano
--seed Seed random
--output File png

Esempio:

python noise_tile.py \
 --size 512 \
 --density 0.35 \
 --min 20 \
 --max 255 \
 --blur 0.7 \
 --seed 12345 \
 --output noise.png
Script completo
#!/usr/bin/env python3

import argparse
import random

import numpy as np
from PIL import Image, ImageFilter

def generate_noise(size, density, min_value, max_value, blur, seed):
random.seed(seed)
np.random.seed(seed)

    # matrice vuota
    img = np.zeros((size, size), dtype=np.uint8)

    # maschera di densità
    mask = np.random.random((size, size)) < density

    # valori casuali
    values = np.random.randint(
        min_value,
        max_value + 1,
        (size, size),
        dtype=np.uint8,
    )

    img[mask] = values[mask]

    image = Image.fromarray(img, mode="L")

    if blur > 0:
        image = image.filter(ImageFilter.GaussianBlur(radius=blur))

    return image

def main():
parser = argparse.ArgumentParser(
description="Generate random grayscale noise tile."
)

    parser.add_argument(
        "--size",
        type=int,
        default=512,
        help="Tile size",
    )

    parser.add_argument(
        "--density",
        type=float,
        default=0.30,
        help="Noise density (0-1)",
    )

    parser.add_argument(
        "--min",
        type=int,
        default=30,
        dest="min_value",
        help="Minimum brightness",
    )

    parser.add_argument(
        "--max",
        type=int,
        default=255,
        dest="max_value",
        help="Maximum brightness",
    )

    parser.add_argument(
        "--blur",
        type=float,
        default=0.5,
        help="Gaussian blur radius",
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed",
    )

    parser.add_argument(
        "--output",
        default="noise.png",
        help="Output PNG",
    )

    args = parser.parse_args()

    img = generate_noise(
        args.size,
        args.density,
        args.min_value,
        args.max_value,
        args.blur,
        args.seed,
    )

    img.save(args.output)

    print(f"Saved {args.output}")

if **name** == "**main**":
main()
Alcuni preset

Rumore molto fine

python noise_tile.py --density 0.15 --blur 0.4

Rumore Proton-like

python noise_tile.py \
 --density 0.40 \
 --min 10 \
 --max 180 \
 --blur 0.8

Rumore molto evidente

python noise_tile.py \
 --density 0.70 \
 --min 50 \
 --max 255 \
 --blur 0
Ti suggerirei però una versione più evoluta

Se l'obiettivo è ricreare un effetto simile al background di Proton Authenticator, il semplice rumore uniforme non basta: quello usa un blue noise (Void-and-Cluster), che distribuisce i punti in modo quasi uniforme, senza ammassi e con un aspetto molto più naturale.

Potremmo realizzare un generatore con modalità selezionabili:

python noise_tile.py --mode random
python noise_tile.py --mode blue
python noise_tile.py --mode perlin
python noise_tile.py --mode simplex

dove --mode blue genera una texture praticamente indistinguibile da quella usata da Proton. Questa soluzione è più sofisticata ma produce un risultato visivamente molto migliore.
