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
