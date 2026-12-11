# Studie 02: ein einziger Schlag, selbst animiert

## Ziel
- **Ein Schlag**, etwa 1 Sekunde (24 Bilder bei 24 fps), **komplett auf Einsern**.
- Eigener Entwurf, nichts abgepaust. Das Original dient nur noch als Referenz für Stil und Tempo.
- **Der Stil bleibt wie in Studie 01:**
  - gleiches Rig: Knochenlängen, runde Gelenke, Linienstärke 14,5, Füße
  - gleicher Hintergrund und Schatten
  - gleiche Wische und Treffer-Effekte

## Was wir von vergleichbaren Projekten übernehmen

| Vorbild | Idee | Bei uns |
|---|---|---|
| Pivot Animator / Stick Nodes | Strichfiguren mit festen Stablängen, nur Gelenke werden gedreht | `rig.js` macht das schon |
| Klassische Animation (Pose-to-Pose, Alan Becker) | erst Extreme, dann Breakdowns, dann Zwischenbilder; ungleichmäßiges Spacing, sonst wirkt es roboterhaft | Reihenfolge der Arbeitsschritte, Spacing-Kurven |
| Pixelblog 53 (Schlitter): Schläge und Tritte | 1 Bild Ausholen reicht zum Lesen; ein Wisch-Bild für die Beschleunigung; **im Trefferbild kein Wisch** | Regeln für den Schlag unten |
| Overgrowth (David Rosen, GDC 2014) | wenige Keyposen und gute Interpolation, z. B. federnde Kurven, statt jedes Bild von Hand | Einser entstehen aus Keys, Spacing und Overlap-Federn, danach von Hand nachgebessert |
| Godot Cutout, Spine | Rig mit Kurven-Editor pro Key | Timing-Leiste im Editor |

## Der Schlag (Entwurf)

Grau schlägt eine hintere Gerade ins Gesicht von Schwarz. Schwarz wird getroffen und federt zurück.

| Bild | Grau | Schwarz | Art |
|---|---|---|---|
| 1–4 | Deckung, leichtes Wippen | Deckung, Wippen gegenphasig | Moving Hold |
| 5–9 | **Ausholen:** Gewicht nach hinten, Schulter und Hüfte drehen zurück, Faust sinkt minimal | merkt nichts | Key 5 → Key 9, langsam raus, langsam rein |
| 10 | **Breakdown:** Hüfte dreht schon nach vorn, der Arm noch nicht (Hüfte führt) | – | Breakdown |
| 11 | Arm schießt los, **Wisch-Bild** | – | Smear |
| 12 | **Treffer:** Arm voll gestreckt, etwas überdehnt (×1,1), Körper in Linie, Gewicht vorn | Kopf getroffen: Blitz, Speed-Streifen | Key (Extrem), kein Wisch |
| 13–14 | bleibt vorn und drückt nach | Kopf schnappt nach hinten, Schultern folgen 1 Bild später, Hüfte 2 Bilder später (Overlap) | Nachdruck |
| 15–24 | Arm zieht zurück in die Deckung, Gewicht pendelt aus | taumelt einen kleinen Schritt zurück, federt über die Ruhelage hinaus und fängt sich | Ausklang mit Feder |

Keys: 1, 5, 9, 12, 14, 24. Breakdowns: 10, 17, 20. Alles andere sind Zwischenbilder, aber jedes wird einzeln gezeichnet.

## Wie das technisch funktioniert

1. **Keys und Breakdowns posieren.** Ich stelle sie vor, du markierst im Editor mit dem roten Strich, was falsch ist. Es sind nur noch etwa 9 Posen statt 19 oder mehr.
2. **Timing-Leiste** (neu im Editor). Pro Figur sieht man, welches Bild Key, Breakdown oder Zwischenbild ist. Für jedes Zwischenbild gibt es einen Spacing-Wert (0 = voriger Key, 1 = nächster Key).
3. **Einser erzeugen:**
   - Gelenkwinkel werden entlang von Bögen interpoliert. Die Faust läuft auf einer Kurve, nicht auf einer Geraden.
   - Darüber kommt eine **Overlap-Schicht** (wie in Overgrowth): Kopf, Unterarme, die hintere Hand und beim Getroffenen auch Schultern und Hüfte hängen um 1–2 Bilder nach. Sie federn mit kleinem Überschwingen ein.
4. **Jedes Einzelbild bleibt änderbar.** Im Editor kann jedes der 24 Bilder als eigenes Bild korrigiert werden („Override“). So bleibt es Handarbeit, nur ohne 24 Posen bei null anzufangen.
5. **Effekt-Schicht** mit dem Code aus Studie 01: Wisch (Bild 11), Blitz und Streifen (12), Staub, Schatten.
6. **Prüfansichten:** Zwiebelhaut, Bogen der Faust als Linie, Rig ein/aus.

## Arbeitsschritte (Abnahme jeweils durch dich)

1. **Plan:** dieses Dokument.
2. **Key-Blatt:** 6 Keys und 3 Breakdowns als Bild und im Editor. Du markierst.
3. **Blocking-Video:** nur Keys und Breakdowns, hart geschnitten. Prüft Timing und Lesbarkeit.
4. **Einser:** alle 24 Bilder mit Spacing und Overlap, als Video und im Editor.
5. **Feinschliff:** Wisch, Treffer-Effekte, Schatten, letzte Korrekturen pro Bild.

## Was wir nicht mehr machen
- kein Abpausen oder Pixel-Fitting gegen ein Video
- keine Posen ohne Absicht: Jede Pose muss aus dem Plan oben begründbar sein

## Risiken
- **Posen-Lesbarkeit.** Bekannte Schwäche: Arme gehen bei mir „nach oben“. Regel: Unterarme hängen, die Deckung sitzt am Kinn, nicht über dem Kopf. Deine Markierungen fangen das ab.
- **Interpolation wirkt steif.** Gegenmittel: Bögen, ungleichmäßiges Spacing, Overlap und Breakdowns, die die Hüfte zuerst bewegen.
- **Editor-Umbau.** Timing-Leiste und Override pro Bild sind neue Arbeit, etwa ein Schritt für sich.

## Stand
- Key-Blatt: `keyblatt.png`. Die Posen stehen in `studie-01-erste-schlaege/posen-schlag.js`, neben dem Editor, damit er sie laden kann. Im Editor heißt der Abschnitt „Schlag 1–24 (Studie 02)“.
- In der Bildleiste stehen Keys mit „K“ und Breakdowns mit „B“. Zwischenbilder sind blass und zeigen bis zum Ausarbeiten die vorige Pose (Blocking).
- Einser: Alle 24 Bilder sind ausgearbeitet. Keys und Breakdowns sind von Hand gesetzt. Die Zwischenbilder entstehen aus `SPACING` und Overlap-Kurven (`LAG`, `LAG_AT`) in `posen-schlag.js`. Abspielen in `studie-01-erste-schlaege/animation-schlag.html`, Videos `schlag-einser.mp4` und `schlag-einser-langsam.mp4`.
