# Studie 03 – Grau gegen Schwarz (3 Minuten auf Einsern)

Ein ganzer Kampf: 3:00 Minuten, 4320 Bilder bei 24 fps, jedes Bild eine eigene Pose (auf Einsern).
Stil von Studie 01/02: graue Bühne, Schatten per Scherung, dicke runde Striche, Grau links, Schwarz rechts.
Genre: Anime-Stickfight im Sinn von Serien wie *Combat Gods* (Jhanzou). Dazu gehören schnelle Schläge, Impact-Frames, Wischer,
Kamera-Wackeln, Clashs, **Aufladen mit Aura, Teleport mit Nachbild, Klone, Kraftfeld, Energiekugeln, Strahlen-Duell und Luft-Kombo mit Krater**.
Übernommen sind nur diese Genre-Elemente. Figuren, Choreografie und Look sind eigen, es wird keine Folge und keine Figur nachgebaut.

## Dateien
- `engine.js`: Choreografie-Engine. Posen-Werkzeug, Arm-IK, Schläge, Reaktionen, Stürze, Aufstehen, Clash, Spacing und Overlap, Backen auf Einser.
- `kampf.js`: das Drehbuch, aufgeteilt in Akte. `node kampf.js` schreibt `kampf-daten.js`.
- `kampf.html`: Abspielseite mit Kamera, Effekten, Wischern und Impact-Frames, dazu Schalter für Rig, Effekte aus und feste Kamera.
- `pruefen.js`: prüft **alle** 4320 Bilder automatisch: gültige Zahlen, nichts unter dem Boden, niemand außerhalb des Kamerabilds, Figuren nicht vertauscht oder ineinander, keine Sprünge zwischen zwei Bildern (außer beim Teleport).
- `render.js`: rendert Bilder als PNG (`node render.js 1 4320 ordner`), daraus baut ffmpeg das Video.
- `kampf.mp4`: das fertige Video.

## Warum eine Engine und keine Bibliothek
4320 Bilder lassen sich nicht wie die Combo Key für Key von Hand stellen. Fertige Moves aus einer Bibliothek
sollten es aber auch nicht sein, die Moves sollen einzigartig bleiben. Deshalb wird jeder Schlag **bei jedem Aufruf neu posiert**:
- Faust oder Fuß zielt per IK auf den **echten** Kopf oder Körper des Gegners in genau diesem Moment.
- Ausholweite, Winkel, Höhe, Haltezeit und Timing bekommen jedes Mal eigene Werte (Zufall mit festem Seed, also reproduzierbar).
- Die Reaktion hängt von Treffer-Stelle und Wucht ab:
  - Kopf: Der Kopf schnappt zuerst, die Hüfte folgt zuletzt.
  - Körper: Der Rumpf klappt zuerst, der Kopf hängt nach.
  - Wucht 3: Der Getroffene fliegt (Bogen, Aufprall, Rutschen).
- Effekte pro Treffer wechseln zwischen Blitz, Stern, Ring, Streifen, Staub und Impact-Frame (Negativ). Wie stark das Bild wackelt und wie weit die Kamera reinzoomt, richtet sich nach der Wucht.
- Kräfte (`powerUp`, `teleport`, `blast`, `beamClash`, `airCombo`, `cloneOn`, `shieldBlock`): Der Klon ist das Spiegelbild des Angreifers um den Gegner herum und macht jede Bewegung von der anderen Seite mit. Die Aura folgt der Pose der Figur in jedem Bild. Das Nachbild ist die echte Pose aus dem Bild vor dem Teleport. Die Kugel fliegt zur echten Körperstelle des Gegners. Bei der Luft-Kombo taucht der Angreifer neben dem fliegenden Gegner auf: Tritt, Schlag, Hammerschlag von oben, dann Einschlag mit Rissen und Brocken.
- Grau hat helle Energie, Schwarz dunkle mit hellem Rand. So bleibt alles in Graustufen wie in Studie 01/02.
- Wischer entstehen automatisch, wenn Hand oder Fuß in einem Bild weit fliegt, aber nie im Trefferbild und nie am Boden.

## Ablauf
| Zeit | Akt |
|---|---|
| 0:00–0:30 | Akt 1: Abtasten. Jabs, Blocks, Ausweichen, erste Treffer. |
| 0:30–1:05 | Akt 2: Schwarz drückt. Kombos, Grau geht per Drehtritt zu Boden und steht wieder auf. |
| 1:05–1:40 | Akt 3: Grau dreht das Spiel. Grau lädt auf (Aura, Risse) und teleportiert rein. Schwarz fliegt, springt auf, lädt dunkel auf, erster Clash. |
| 1:40–2:17 | Akt 4: Luft und Tempo. Flugtritt, Energiekugel (geblockt), Teleport und Luft-Kombo mit Krater, Flugtritt in den Körper, Grau liegt wieder. |
| 2:17–2:48 | Akt 5: Finale. Schlagabtausch, zweiter Clash, Kugeln werden weggeschlagen, Strahlen-Duell mit Explosion, Schwarz lädt noch einmal auf und greift mit einem Klon von beiden Seiten an, Grau blockt mit dem Kraftfeld, Grau zerlegt Schwarz. |
| 2:49–3:00 | Ende. Schwarz versucht aufzustehen, Grau lässt die Deckung fallen und geht, Abblende. |

## Ändern
Das Drehbuch in `kampf.js` anpassen, dann `node kampf.js` und `node pruefen.js` ausführen und `kampf.html` neu laden.
Ein anderer Seed in `engine.js` (`let seed = …`) ergibt einen anderen Kampf mit derselben Dramaturgie.
