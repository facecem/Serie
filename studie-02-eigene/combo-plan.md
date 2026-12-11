# Studie 02b: Combo – Grau nimmt Schwarz auseinander

- Grundregeln wie beim ersten Schlag: 24 fps, **komplett auf Einsern**, Stil von Studie 01, kein Abpausen.
- **Keine Bibliothek:** Jeder Move wird neu posiert, nichts wird vom ersten Schlag kopiert. Jeder Treffer bekommt eine eigene Reaktion und eigene Effekte.
- Länge etwa 2,7 s, also 64 Bilder. Die Combo schließt an Bild 24 des ersten Schlags an: Schwarz hat sich gerade wieder in Deckung gefangen.

## Dramaturgie
Grau zerlegt Schwarz **Schicht für Schicht**: erst die Deckung, dann der Körper, dann der Kopf, dann der Stand.
- Jeder Treffer öffnet die nächste Lücke.
- Schwarz wird mit jedem Treffer langsamer und tiefer, seine Reaktionen werden größer.
- Rhythmus: `ta-ta · TA ·· TA-ta · · · TAAA` – zwei schnelle, eine Pause, zwei harte, lange Pause, Finisher.

## Beats (Bild 1–64)

| Bild | Move von Grau | Reaktion von Schwarz | Timing | Eigene Effekte |
|---|---|---|---|---|
| 1–4 | kurzer Schritt rein, Gewicht vorn | sieht es kommen, Deckung zieht hoch | Ausholen 3 Bilder | Staub am Fuß von Grau |
| 5–8 | **Jab 1** (vordere Hand) auf die Deckung | Unterarme werden zurück ins Gesicht gedrückt | Schlag 2 Bilder, sofort zurück | kleiner Wisch, kurzer Ruck |
| 9–12 | **Jab 2**, doppelt, schneller | Deckung bricht auf, Kopf zuckt, Ellbogen öffnen sich | 1 Bild Ausholen, Treffer in 11 | Funken an der Faust |
| 13–22 | **Haken zum Körper** (vordere Hand): Grau taucht ab, dreht aus der Hüfte in die Leber | klappt seitlich zusammen, Ellbogen fällt, Kopf kommt runter und vor | Abtauchen 4 Bilder, Schlag 2, Nachdruck 3 (Moving Hold) | breiter flacher Wisch auf Hüfthöhe, Druckwelle am Körper, kein Blitz |
| 23–32 | **Aufwärtshaken** (hintere Hand) durch die Lücke ans Kinn | wird auf die Zehen gehoben, Kopf und Rücken biegen sich nach hinten, Arme fliegen auseinander | Laden 4 Bilder aus der Hocke, Schlag 2, Treffer 27 | senkrechter Wisch, Blitz am Kinn, Speed-Streifen nach oben |
| 33–40 | **Haken zum Kopf** (vordere Hand), solange Schwarz noch oben hängt | Kopf peitscht zur Seite, Körper dreht sich halb weg, Beine verdrehen sich | Schlag sofort aus der Drehung, Treffer 36 | gebogener Wisch, Rauch vom Kopf |
| 41–48 | Pause: Grau setzt nach, dreht sich ein, lädt das Bein | taumelt mit dem Rücken halb zu Grau, sucht Halt | bewusste Pause, Moving Hold | – |
| 49–56 | **Finisher: Drehtritt** (hinteres Bein) in die Brust | wird ausgehoben, fliegt nach hinten, Arme und Beine hängen nach | Drehung 4 Bilder, Tritt 2, Treffer 53 | großer Bein-Wisch, Treffer-Blitz, Staub |
| 57–64 | landet aus dem Tritt wieder in der Deckung | schlägt auf dem Rücken auf, rutscht, bleibt liegen | Landung 57, Rutschen, Ausklang | Staubwolke beim Aufprall, legt sich |

## Posen
Etwa 22 Posen (Keys und Breakdowns), dazu jedes Bild auf Einsern über Spacing und Overlap. Feinkorrektur geht jetzt direkt im Editor:
- Key ändern, die Zwischenbilder rechnen sich neu.
- Spacing pro Zwischenbild per Regler.
- Einzelne Zwischenbilder von Hand überschreiben.

## Ablauf (wie beim ersten Schlag)
1. Dieser Plan.
2. Key-Blatt mit allen Posen.
3. Blocking-Video.
4. Alle 64 Bilder auf Einsern.
5. Feinschliff: Effekte pro Treffer, Schatten.

## Stand
- Key-Blatt fertig: `combo-keyblatt.png` (29 Posen, Keys und Breakdowns). Posen in `studie-01-erste-schlaege/posen-combo.js`.
- Alle Treffer berühren ihr Ziel (Faust bzw. Fuß gegen Deckung, Rumpf, Kinn, Kopf, Brust).
- Im Editor als Abschnitt „Combo 1–64 (Studie 02b)“, dort direkt korrigierbar.
- Blocking fertig: `combo-blocking.mp4` (24 fps) und `combo-blocking-langsam.mp4` (6 fps). Beim Zusammenklappen und Taumeln zeigen die Knie von Schwarz jetzt nach vorn.
- Alle 64 Bilder auf Einsern: `combo-einser.mp4` (24 fps) und `combo-einser-langsam.mp4` (6 fps). Seite: `studie-01-erste-schlaege/animation-combo.html`.
- Spacing und Overlap je Treffer in `posen-combo.js` (SPACING, LAG_AT), Effekte je Treffer und Bildwackeln in `animation-combo.html`.
- Tritt überarbeitet (wirkte albern): mehr Abstand, Knie waagerecht zum Ziel angezogen, Bein gerade raus, Arme eng, Blick über die Schulter. Speed-Streifen liegen jetzt über und unter dem Bein statt darauf.
- Nächster Schritt: Feinschliff nach Rückmeldung.
