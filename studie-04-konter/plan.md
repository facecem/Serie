# Studie 04: Konter

Eine kurze, einfache Choreografie nach `ANLEITUNG.md`.
- 6 Sekunden, 144 Bilder bei 24 fps, am Ende komplett auf Einsern
- Grau links, Schwarz rechts
- Stil wie in Studie 01–03: graue Bühne, Schatten per Scherung, dicke runde Striche
- Feste Kamera halbtotal von der Seite, nur beim Finisher ein Zoom-Puls

**Idee:** Schwarz greift an und wird übermütig. Grau wartet ab, nutzt den einen Fehler und beendet es.

**Rhythmus:** `ta · TA(Luft) ·· TA · · · TAAA`. Das sind ein Block, ein Ausweichen, ein Konter, eine Pause und der Finisher.

| Bild | Grau | Schwarz | Effekte |
|---|---|---|---|
| 1–16 | Deckung, wippt ruhig | Deckung, wippt gegenläufig, macht einen kleinen Schritt rein | Staub am Fuß von Schwarz |
| 17–28 | blockt den Jab: Unterarme werden ans Gesicht gedrückt, kurzer Ruck | Jab mit der vorderen Hand, 1–2 Bilder Ausholen, sofort zurück | kleiner Wisch, 1 Bild Halt, kein Blitz |
| 29–44 | taucht ab, der Kopf geht unter der Faust durch | hintere Gerade, weit ausgeholt, trifft nur Luft, überstreckt sich und kippt nach vorn | großer Wisch ins Leere, kein Treffereffekt |
| 45–60 | Konter: Haken zum Körper aus der Hocke, die Hüfte führt | klappt ein, Ellbogen fällt, Kopf kommt runter und nach vorn, Knie zeigen nach vorn | flacher Wisch, Druckwelle am Körper, 3 Bilder Halt |
| 61–72 | Pause: setzt den Fuß um, lädt aus der Hocke | taumelt einen halben Schritt zurück, Deckung hängt tief | nichts, bewusste Ruhe |
| 73–96 | Finisher: Aufwärtshaken ans Kinn, Arm 1 Bild über das Ziel hinaus | wird auf die Zehen gehoben, Rücken biegt sich, Arme fliegen auseinander, fliegt im Bogen nach hinten | senkrechter Wisch, Impact-Frame (2 Bilder), Blitz am Kinn, 6 Bilder Halt, Zoom-Puls, Bildwackeln |
| 97–120 | landet zurück in der Deckung, federt aus | schlägt auf dem Rücken auf, rutscht, bleibt liegen | Staubwolke beim Aufprall, legt sich langsam |
| 121–144 | lässt die Deckung sinken, steht ruhig | liegt, ein Arm zuckt einmal | Ausklang, kein Rücksprung an den Anfang |

## Ablauf
1. Plan (dieses Dokument) – abgenommen
2. Key-Blatt: `keyblatt.png`, Posen in `posen.js`
3. Blocking-Video
4. Alle 144 Bilder auf Einsern
5. Feinschliff: Effekte, Kamera, Schatten

## Dateien
- `rig.js`: Rig aus Studie 01 (feste Knochen, Bein-IK, Zeichenstil)
- `posen.js`: Keys und Breakdowns. Schwarz wird gespiegelt notiert (als würde er nach rechts schauen) und beim Laden zurückgespiegelt. Kontakte (Jab, Haken, Aufwärtshaken) zielen per Arm-IK auf die echte Stelle des Gegners.
- `keyblatt.html`: zeichnet das Key-Blatt
- `render.js`: `node render.js` schreibt `keyblatt.png`
- `animation.html`: Abspielseite
- `video.js`: rendert alle Bilder und baut mit ffmpeg die Videos (`node video.js einser`)
- `einser.js`: Zwischenbilder aus Keys
- `pruefen.js`: automatische Prüfung aller Bilder

## Stand
- Key-Blatt fertig: `keyblatt.png` mit 23 Posen (Keys und Breakdowns). Neu rendern mit `node render.js`, mit Rig-Linien: `node render.js --bones`.
- Kontakte per Arm-IK: Jab (21) auf die Deckung, Leberhaken (48), Aufwärtshaken ans Kinn (74).
- Bei Treffern von Grau (Bild 39–100) liegt Grau vorn, damit Faust und Arm sichtbar sind.
- Key-Blatt abgenommen.
- Blocking fertig: `blocking.mp4` (24 fps) und `blocking-langsam.mp4` (6 fps). Jede Pose steht, bis die nächste kommt.
- Abspielseite: `animation.html` (Play, Regler, 24/12/6 fps, Rig an/aus). Videos neu rendern mit `node video.js blocking`.
- Blocking abgenommen.
- Keys verschoben, damit der Halt beim Treffer die Bewegung danach nicht frisst: 52→56, 78→84, 86→90. Key-Blatt und Blocking sind neu gerendert.
- Einser fertig: `einser.mp4` (24 fps) und `einser-langsam.mp4` (6 fps). Engine in `einser.js`:
  - Spacing-Kurve und Halt pro Abschnitt (`SEG`)
  - Overlap (`LAG`, `LAG_AT`): Körpertreffer = Rumpf zuerst, Kopf hängt nach; Kopftreffer = Kopf zuerst
  - Moving Hold (`BREATH`)
  - Flugbogen (Hüfte x linear, y bremst bzw. beschleunigt), Beine drehen im Flug mit dem Körper
  - Knie folgen der Bewegung von Bild zu Bild
- `node pruefen.js` prüft alle 144 Bilder: Boden, Bildrand, Sprünge, Knie, Köpfe, Seiten, Kontakte. Stand: alles in Ordnung.
- Kandidaten für Wisch-Bilder (Hand fliegt > 60 px pro Bild): 35, 82, 95.
- Nächster Schritt: Feinschliff mit Effekten (Wisch, Blitz, Impact-Frame, Druckwelle, Staub, Zoom-Puls, Wackeln).
