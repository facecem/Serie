# Test-Dummy

Crashtest-Dummy mit Skelett zum Ausprobieren von Animationen.

| Datei | Wofür |
|---|---|
| `dummy.glb` | Modell mit Skelett und Animationen, für Unity, Unreal, Godot, three.js |
| `dummy.blend` | Blender-Datei (gebaut mit Blender 5.3) mit Licht und Kamera |
| `dummy_bauen.py` | erzeugt beide Dateien neu: `pip install bpy numpy`, dann `python dummy_bauen.py` |
| `index.html` | 3D-Betrachter, braucht Internet und einen lokalen Server: `python -m http.server` |

- 1,80 m groß, rund 99.000 Dreiecke, 52 Knochen, Finger einzeln beweglich, Ruhepose = T-Pose
- Blau = linke Körperseite, Rot = rechte
- Animationen (24 Bilder pro Sekunde): `Idle`, `Gehen` (auf der Stelle), `Sprung` (realistisch), `Anime-Sprung` (Salto, Landung auf Fuß und Faust), `Schlag` (Jab und Gerade), `Tritt`, `T-Pose`
- Knochen heißen links `.L`, rechts `.R`, Posen lassen sich in Blender spiegeln
- Reine Drehknochen (FK), keine IK-Griffe. Die Animationen haben auf jedem Bild einen Key.
- Anime-Look (Konturen, harte Schatten, Speedlines, Staub, Treffer) steckt im Betrachter `index.html`, nicht in den Modelldateien. Beispiel: `anime.mp4`
