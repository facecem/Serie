# Todsünden-Bild: D und Capri

Fanart zu *Cyberpunk: Edgerunners 2*. D ist ein 3D-Modell (Blender), Capri, Netz und Schatten sind Vektorformen.

- `basis.py`: Körper, Skelett und Comic-Renderer. Braucht `bpy` und das Paket `anny` von PyPI, entpackt nach `dl/anny` (Körperdaten von MakeHuman/MPFB, CC0)
- `figur.py`: Pose, Anzug, Jacke, Haare, Narbe
- `von_oben.py 2400`: D von oben, dazu `punkte.json` für das Netz
- `komp.py`, dann `node shot.js`: setzt alles zum fertigen Bild zusammen
- `rundum.py WINKEL 1`: D aus einem beliebigen Winkel

`basis.py` enthält einen festen Pfad für Zwischendateien, der angepasst werden muss.
