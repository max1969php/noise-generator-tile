Esempi d'uso:
# Default (random, 512×512)
python noise_tile.py --output noise.png

# Blue noise stile Proton Authenticator
python noise_tile.py --mode blue --density 0.40 --min 10 --max 180 --blur 0.8

# Perlin organico
python noise_tile.py --mode perlin --density 0.60 --blur 1.5 --seed 42

# Tile riproducibile
python noise_tile.py --mode simplex --seed 12345 --output tile.png

--size      dimensione tile in pixel (default 512)
--mode      algoritmo: random | blue | perlin | simplex (default random)
--density   % pixel attivi 0.0–1.0  → meno dot = valore basso  (default 0.35)
--min       luminosità minima dei dot (default 30)
--max       luminosità massima dei dot → dot più scuri = valore basso (default 255)
--bg        luminosità sfondo/pixel inattivi (default 0 = nero)
--blur      raggio blur gaussiano → 0 = pixel singolo, >0 = dot morbido (default 0.5)
--seed      seed random per risultato riproducibile
--output    file PNG di output (default noise.png)

Il tuo preset attuale:
python noise_tile.py --mode blue --density 0.30 --min 10 --max 100 --blur 0 --bg 35

MIGLIOR PROTON CHE è IN TILE_PROTON_STYLE.PNG
python noise_tile.py --mode blue --density 0.38 --min 10 --max 50 --blur 0 --bg 32

COLORI 
151E9E

Funziona. Uso:

python noise_tile.py --mode blue --density 0.75 --min 10 --max 50 --blur 0.3 --bg 0 --bg-color 151E9E --dot-color ffffff

- --bg-color — colore hex dello sfondo (attiva output RGB)
- --dot-color — colore hex dei dot (default ffffff = bianco)

Esempi di palette scure:

┌────────────────┬────────────┐
│    Effetto     │ --bg-color │
├────────────────┼────────────┤
│ Blu notte      │ 1a2035     │
├────────────────┼────────────┤
│ Verde scuro    │ 0d1f0f     │
├────────────────┼────────────┤
│ Viola scuro    │ 1a1030     │
├────────────────┼────────────┤
│ Grigio ardesia │ 1c1c2e     │
└────────────────┴────────────┘