# Lernen aus Korrekturen

## Der Kreislauf

1. Claude stellt die Posen für einen Abschnitt vor (`posen-*.js`).
2. Im Editor im Modus **„Fehler markieren“** tippst du die falschen Glieder an (sie werden rot) und zeichnest einen roten Strich, wo sie hin sollen. Wenn nötig, schreibst du eine Notiz dazu. Danach drückst du **„Markierungen kopieren“** und schickst das Ergebnis an Claude.
3. `apply_marks` in `posefit.py` dreht nur die markierten Glieder auf deinen Strich, der Rest der Pose bleibt.
4. Jede so korrigierte Pose wird Lernmaterial für den Pose-Finder.

## Pose-Finder (`posefit.py`)

Der Pose-Finder rastert das Rig als Silhouette und passt die Pose an die Figur im Originalbild an. Was dabei „plausibel“ ist, lernt er aus den korrigierten Posen: Winkel und Streuung jedes Gelenks, wie weit ein Bild vom vorigen springen darf, und dass Füße stehen bleiben.

```
python3 posefit.py test --daten daten.json --bilder <ordner mit fNNN.png>
```

`test` prüft ehrlich: Der Finder rät die Bilder 80–89 und lernt dabei nur aus 90–98, dann umgekehrt. Danach misst er den Abstand zu den Posen des Animators.

Stand mit 38 korrigierten Posen (Bild 80–98):

| Ansatz | mittlerer Gelenkfehler |
|---|---|
| Claudes Vorschläge | 9,2 px |
| Pose-Finder | 11,2 px |
| gelernte Dauer-Korrektur | 9,2 px (es gibt keinen Dauerfehler) |

Den Kopf trifft der Finder besser (4,7 statt 9,0 px). Bei Händen und Füßen ist er schlechter, weil Arme vor Kopf und Körper in derselben Farbe verschwinden. Mit mehr Korrekturen wird das Vorwissen genauer. Den Test führen wir nach jedem Abschnitt erneut aus.

Die Originalbilder liegen nicht im Repo. Der Ordner wird zur Laufzeit angegeben.

## Abschnitt 99–117 (erste Markier-Runde)

Markiert wurden 10 von 19 Bildern, insgesamt 15 Glieder. Bis auf einen Kopf waren das alles Arme. Rumpf, Beine und Köpfe der übrigen Bilder hast du so übernommen.

Umgesetzt mit `apply_frame`:
- Jedes markierte Glied bekommt den Strich, der am besten passt, und jeder Strich wird nur einmal vergeben.
- Arme werden ganz gesucht (Oberarm, Unterarm, Dehnung bis 2,6×). Ist nur der Unterarm markiert, darf der Oberarm mitgehen, das kostet aber etwas.

Zwei Stellen von Hand nachgezogen: der Kopf von Schwarz in Bild 110 (Strichwinkel übernommen) und die Armzuordnung in Bild 111 (getauscht, damit wie in Bild 110 der hintere Arm schlägt).

```
python3 posefit.py abschnitt --daten daten.json --bilder <ordner> --von 99 --bis 117
```

Gelernt wurde nur aus 80–98, gemessen an deiner Freigabe von 99–117:

| | gesamt | Hand vorn | Hand hinten |
|---|---|---|---|
| Claudes Vorschlag | 4,8 px | 8,5 px | 22,9 px |
| Pose-Finder | 13,6 px | 26,3 px | 39,5 px |

Claudes Wert ist zu günstig: Nicht markierte Gelenke zählen als exakt richtig.

**Gelernte Regel:** Der hintere Arm von Grau war in 7 von 10 markierten Bildern falsch. Claude hatte ihn nach hinten gelegt (Oberarm 125–170°), richtig war er vorn am Körper oder beim Gegner (Oberarm −24 bis 75°). Für die nächsten Abschnitte heißt das: Der hintere Arm hängt nicht hinten, er arbeitet mit.

## Selbstprüfung per Pixelvergleich (`armpix.py`, `bodypix.py`)

Nach der ersten Markier-Runde war in 99–117 noch einiges falsch. Deshalb vergleicht Claude jetzt jedes Bild selbst mit dem Original, Pixel für Pixel:
- Wo ist im Original Figur, bei mir aber nicht?
- Wo male ich Figur, wo im Original Hintergrund ist?

- `armpix.py` sucht jeden Arm einzeln neu, der Rest der Figur bleibt fest. Ein Arm, der über Hintergrund liegt, kostet. Ein Arm, der eine sonst leere Stelle der Figur im Original füllt, bringt Punkte. Ist ein Arm im Original verdeckt, kostet er nichts. Von dir markierte Arme bleiben unangetastet.
- `bodypix.py` zieht danach Hüfte, Rumpf, Kopf, Füße und Knie in kleinen Schritten nach.

Ergebnis für 99–117: 32 % weniger falsche Pixel. Der Rest kommt vor allem von Effekten (Nebel, Wisch, Blitz) und vom Linienstil.

Bekannte Fallen, die Claude danach von Hand prüft:
- Die Hand verschwindet im eigenen Kopf. Dort ist ja „Figur“, deshalb kostet das nichts.
- Im Treffer-Nebel (99–105) wird Schwarz grau. Dort zählt Grau rechts von Schwarz als Schwarz.
- Vorderer und hinterer Arm werden vertauscht. Die Zuordnung muss über die Bilder hinweg gleich bleiben.
