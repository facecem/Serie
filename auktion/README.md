# Die Auktion

Eigener 3D-Kurzfilm (Blender/Cycles, komplett per Skript gebaut): Ein Maschinenherz wird versteigert, das echte Herz im Pappkarton will keiner.

- `film.py`: alle 8 Szenen. `python film.py s2 960 540 10 F/s2 0:36:1` rendert die Bilder 0 bis 36 der Szene 2 (braucht `pip install bpy`)
- `final.sh`: rendert alles in Stücken, fertige Bilder werden übersprungen
- `hoch.sh`: rendert alles in echtem Hochformat nach `H/`, danach `python schnitt.py H fertig 1 5`
- `ton.py`: Langfassung des Tons, nur aus unveränderten Stücken des Originals (Tondateien liegen nicht im Repo)
- `schnitt.py`: Farblook und Varianten (lang, 12 s, Schwarzweiß, 9:16)

Die Pfade in den Skripten zeigen auf den Arbeitsordner der Sitzung und müssen angepasst werden.
