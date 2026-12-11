# Studie 03 – Grau gegen Schwarz (3 Minuten auf Einsern)

Ein ganzer Kampf: 3:00 Minuten, 4320 Bilder bei 24 fps, jedes Bild eine eigene Pose (auf Einsern).
Stil von Studie 01/02: graue Bühne, Schatten per Scherung, dicke runde Striche, Grau links, Schwarz rechts.
Genre: TikTok-Stickfight, also schnelle Schläge, Impact-Frames, Wischer, Kamera-Wackeln, Luftangriffe, Clashs.
Die Choreografie ist eigen, es wird kein bestimmtes Video nachgebaut.

## Dateien
- `engine.js`: Choreografie-Engine. Posen-Werkzeug, Arm-IK, Schläge, Reaktionen, Stürze, Aufstehen, Clash, Spacing und Overlap, Backen auf Einser.
- `kampf.js`: das Drehbuch, aufgeteilt in Akte. `node kampf.js` schreibt `kampf-daten.js`.
- `kampf.html`: Abspielseite mit Kamera, Effekten, Wischern und Impact-Frames, dazu Schalter für Rig, Effekte aus und feste Kamera.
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
- Wischer entstehen automatisch, wenn Hand oder Fuß in einem Bild weit fliegt, aber nie im Trefferbild und nie am Boden.

## Ablauf
| Zeit | Akt |
|---|---|
| 0:00–0:30 | Akt 1: Abtasten. Jabs, Blocks, Ausweichen, erste Treffer. |
| 0:30–1:06 | Akt 2: Schwarz drückt. Kombos, Grau geht per Drehtritt zu Boden und steht wieder auf. |
| 1:06–1:41 | Akt 3: Grau dreht das Spiel. Schwarz fliegt, springt wieder auf, erster Clash. |
| 1:41–2:17 | Akt 4: Luft und Tempo. Flugtritte, Dreh-Backfist, Grau liegt wieder. |
| 2:17–2:49 | Akt 5: Finale. Schlagabtausch, zweiter Clash, Grau zerlegt Schwarz. |
| 2:49–3:00 | Ende. Schwarz versucht aufzustehen, Grau lässt die Deckung fallen und geht, Abblende. |

## Ändern
Das Drehbuch in `kampf.js` anpassen, dann `node kampf.js` ausführen und `kampf.html` neu laden.
Ein anderer Seed in `engine.js` (`let seed = …`) ergibt einen anderen Kampf mit derselben Dramaturgie.
