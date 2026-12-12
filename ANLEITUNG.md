# Anleitung: Stickman-Kampfanimationen

Das ist mein Handbuch, damit ich jede neue Kampfszene nach denselben Regeln baue. Es fasst drei Quellen zusammen:
1. die Grundlagen der klassischen Animation,
2. was ich im Netz zu Kampfanimation gefunden habe (Quellen am Ende),
3. was ich in Studie 01–03 in diesem Repo gelernt habe. Die Dateien sind gelöscht, stehen aber noch in der Git-Historie, letzter Stand `71480ec`.

**Vor jeder neuen Szene lese ich das hier ganz.**

---

## 1. Grundhaltung

- **Klarheit vor Spektakel.** Der Zuschauer muss in jedem Moment wissen, wer angreift, wer getroffen wird und wo beide stehen. Effekte kommen erst danach.
- **Jede Pose braucht eine Absicht.** Wenn ich nicht sagen kann, warum eine Pose so ist, ist sie falsch.
- **Eigenes Material.** Genre-Elemente darf ich nutzen (Aura, Teleport, Clash, Energiestrahl). Bestimmte Serien, Figuren oder Folgen baue ich nicht nach. Ich pause auch nichts ab.
- **Der Nutzer nimmt jeden Schritt ab.** Ich arbeite in Stufen und zeige jede Stufe, bevor die nächste beginnt (siehe Abschnitt 9).

---

## 2. Die Grundprinzipien, angewandt auf Strichfiguren

| Prinzip | Was es beim Kampf heißt |
|---|---|
| **Ausholen (Anticipation)** | Vor jedem Schlag kurz in die Gegenrichtung. Schon 1 Bild macht den Schlag lesbar. Schnell: 2–5 Bilder, schwer: 8–10. |
| **Timing** | Die Anzahl Bilder bestimmt das Gewicht. Wenige Bilder wirken schnell und leicht, viele wirken schwer. |
| **Spacing** | Die Abstände zwischen den Bildern bestimmen die Beschleunigung. **Gleichmäßiges Spacing wirkt wie ein Roboter.** Langsam raus, schnell durch, hart rein. |
| **Bögen** | Hände, Füße und Kopf laufen auf Kurven, nicht auf Geraden. Bei Gelenkwinkel-Interpolation entsteht das von selbst. Linear zwischen Positionen interpolieren ist verboten. |
| **Overlap / Follow-through** | Die Hüfte führt, Schulter, Arm und Hand folgen versetzt. Beim Getroffenen hängen Kopf, Unterarme, Schultern und Hüfte 1–2 Bilder nach und federn mit Überschwingen ein. |
| **Squash & Stretch** | Bei festen Knochen nur gezielt: im Trefferbild den Arm auf ×1,05–1,1 überdehnen, im Wischbild länger. |
| **Übertreibung** | Posen extremer als im echten Leben. Getroffene Reaktionen größer, sonst liest man sie nicht. Zu große Reaktionen wirken aber gestellt. |
| **Staging** | Eine Hauptaktion auf einmal. Seitenansicht, klare Silhouetten, keine Glieder, die vor dem Körper verschwinden. |
| **Pose-to-Pose** | Erst Extreme (Keys), dann Breakdowns, dann Zwischenbilder. Nie von Bild 1 bis Bild N durcharbeiten. |
| **Gewicht** | Füße stehen, solange kein Schritt kommt (keine rutschenden Füße). Der Schwerpunkt liegt über der Standfläche, außer die Figur fällt. |
| **Moving Hold** | In Ruhephasen nie komplett einfrieren: leichtes Wippen, Atmen, Gewicht verlagern, gegenphasig zum Gegner. |
| **Nichts startet gleichzeitig** | Der häufigste Anfängerfehler: alle Körperteile starten und kommen im selben Bild an. Beim Schlag führen Kopf und Rumpf, der gebeugte Arm schleift hinterher und schnappt erst kurz vor dem Treffer nach vorn. |
| **Schnell rein, langsam raus** | Ein Schlag braucht kein langsames Anlaufen am Ende, er knallt rein. Das Gewicht zeige ich im Nachlauf: starke Pose nach dem Treffer halten, dann langsam zurück. |
| **Bögen gezielt brechen** | Nur saubere Bögen wirken schwebend. Der Kopf schnappt nach einem Schlag *nach*, wenn der Körper schon steht. |
| **Silhouette ist das Hauptwerkzeug** | Bei schnellen Figuren liest man fast nur die Silhouette. Angriff und Block müssen sich als Umriss klar unterscheiden. |
| **Glieder brechen** | Für mehr Wucht darf ein Glied in 1–2 Bildern unmöglich gestreckt oder verdreht sein. Bei voller Geschwindigkeit sieht man das nicht, man spürt nur die Kraft. |

---

## 3. Anatomie eines Treffers

Jeder Angriff hat diese Phasen:

1. **Bereitschaft:** Deckung, Moving Hold.
2. **Ausholen:** Gewicht nach hinten, Schulter und Hüfte drehen zurück. Langsam raus, langsam rein.
3. **Breakdown:** Die Hüfte dreht schon nach vorn, der Arm ist noch hinten. **Die Hüfte führt.**
4. **Wischbild (Smear):** 1 Bild, in dem das Glied weit fliegt, mit Wisch.
5. **Treffer (Kontakt):** Glied voll gestreckt, leicht überdehnt, Körper in einer Linie, Gewicht vorn. **Im Trefferbild kein Wisch.** Gut wirkt auch 1 Bild *über* das Ziel hinaus (Overshoot) und dann zurück.
6. **Hitstop / Nachdruck:** Halt oder sehr kleine Bewegung. Die Zahlen aus Spiele-Ratgebern gelten für 60 fps. Umgerechnet auf 24 fps: leicht **1–2 Bilder**, schwer **3–4**, Finisher **5–7**. Nicht jeder Treffer bekommt denselben Hitstop, sonst gibt es keine Steigerung. Dazu Blitz, Impact-Frame und Bildwackeln.
7. **Rückzug:** Zurück in die Deckung, Gewicht pendelt aus.

**Muster aus dem Anime:** Nur 1–2 Bilder Ausholen bzw. Arm nach vorn, dann **viele** Bilder Reaktion. Die Kraft zeigt sich am Getroffenen und an der Umgebung, nicht am Schlag selbst. Bei *Ninja Scroll* (auf Zweiern) bröckelt schon im Bild nach dem Wischbild die Säule hinter dem Getroffenen.

**Faustregel bei 24 fps:** Jab etwa 6–8 Bilder gesamt (Treffer nach 2–3). Gerade oder Haken 10–14 Bilder. Drehtritt oder Finisher 16–24 Bilder.

**Treffer müssen das Ziel wirklich berühren.** Faust oder Fuß zielt per IK auf die *aktuelle* Position von Kopf oder Rumpf des Gegners in genau diesem Bild.

### Trefferreaktionen

| Stelle / Wucht | Reaktion |
|---|---|
| Kopf | Kopf schnappt zuerst, Schultern 1 Bild später, Hüfte 2 Bilder später. Kleiner Schritt zurück, Feder über die Ruhelage hinaus. |
| Körper / Leber | Rumpf klappt zuerst ein, Ellbogen fällt, Kopf kommt runter und **nach vorn**. **Knie zeigen nach vorn.** |
| Kinn von unten | Wird auf die Zehen gehoben, Rücken biegt sich, Arme fliegen auseinander. |
| Wucht 3 / Finisher | Fliegt in einem Bogen, Glieder hängen nach, Aufprall, Rutschen, Staubwolke, liegen bleiben. |
| Treffer auf die Deckung | Unterarme werden ins Gesicht gedrückt, kurzer Ruck, kein großer Effekt. |

**Reaktionen beginnen sofort** in einer getroffenen Pose, ohne weiches Überblenden aus der vorigen Pose. Schnell in die Richtung des Schlags, dann langsam auslaufen (Benommenheit). Die Richtung der Reaktion folgt der Richtung des Schlags.

**Steigerung:** Mit jedem Treffer wird der Getroffene langsamer, tiefer und seine Reaktionen größer. Keine zwei Reaktionen gleich.

---

## 4. Choreografie

- **Aktion → Reaktion → Aktion.** Ein Kampf ist ein Dialog. Jede Aktion braucht eine sichtbare Antwort (Treffer, Block, Ausweichen, Konter).
- **Dramaturgie in Akten:** Abtasten → einer drückt → Wende → Eskalation (Kräfte, Luft) → Finale → Ausklang. Jeder Akt braucht eine Idee, nicht nur „mehr Schläge“.
- **Rhythmus wie Musik**, z. B. `ta-ta · TA ·· TA-ta · · · TAAA`. Pausen machen die harten Schläge erst hart. Ohne Pausen wird es Brei.
- **Schicht für Schicht:** Erst die Deckung öffnen, dann den Körper, dann den Kopf, dann den Stand. Jeder Treffer öffnet die nächste Lücke.
- **Geografie halten:** Grau links, Schwarz rechts, solange kein Seitenwechsel bewusst gezeigt wird. Bildrichtung (180°-Regel) nicht brechen.
- **Abwechslung:** Schläge, Tritte, Würfe, Ausweichen, Blocks, Bodenphasen, Höhenwechsel (Abtauchen, Springen). Kein Move zweimal gleich: Ausholweite, Winkel, Höhe und Timing jedes Mal neu (Zufall mit festem Seed, also reproduzierbar).
- **Beide Figuren haben einen Charakter.** Zum Beispiel einer ruhig und präzise, der andere wild. Das zeigt sich in Haltung, Tempo und Kombos.
- **Ende ohne Rücksprung:** Die Szene endet mit einer Ausklang-Pose (Abgang, Abblende), nicht mit einem Schnitt zurück auf Bild 1.

---

## 5. Effekte

| Effekt | Regel |
|---|---|
| **Wisch (Smear)** | Nur im Beschleunigungsbild, **nie im Trefferbild, nie am Boden**. Entlang des Bogens, Speed-Streifen über und unter dem Glied, nicht darauf. Ein guter Wisch zeigt Startpose, Bewegung und Endpose zugleich. Ein Wisch pro Schlag, einen zweiten nur bei aufgeladenen Angriffen. |
| **Impact-Frame** | 1–2 Bilder Negativ oder Weiß bzw. Schwarz beim schweren Treffer. Auf eigener Ebene, damit Silhouetten lesbar bleiben. Länger als 2 Bilder wirkt es wie ein Zustand, nicht wie ein Treffer. Bildfüllende Effekte nur beim Finisher. |
| **Blitz / Stern / Ring** | Am Trefferpunkt. Je nach Treffer wechseln, nicht immer derselbe. |
| **Bildwackeln** | Ersetzt keine Animation. Bei Schlägen kurz und schnell: 2–3 Bilder bei 24 fps. Bei Explosionen eine langsame Welle mit kurzem Nachzittern: 4–7 Bilder. Stärke nach Wucht, nicht bei jedem Treffer. Senkrechtes Wackeln macht weniger schwindlig als waagerechtes. |
| **Kamera-Zoom** | Kurzer Puls rein beim schweren Treffer, dann zurück. Sonst halbtotal mit beiden Figuren im Bild. |
| **Staub / Brocken** | Bei Schritt, Landung, Aufprall, Rutschen. Legt sich langsam. Bei leichten Treffern 3–8 kleine Partikel, große Wolken nur für die schweren. |
| **Druckwelle** | Bei Körpertreffern statt Blitz. |
| **Genre-Kräfte** | Aura folgt der Pose in jedem Bild. Teleport mit Nachbild aus der echten vorigen Pose. Energiekugel fliegt zur echten Körperstelle. Clash mit Funken und Ring. |
| **Farben** | Bei Graustufen-Stil: Grau hat helle Energie, Schwarz dunkle mit hellem Rand. |

**Effekte sind Abzieh-Arbeit.** Um den Treffer herum Ruhe lassen, dann reden ein Wisch, ein Blitz und ein Ton. Wird es unübersichtlich, nehme ich Effekte weg, statt neue dazuzunehmen. Keine Partikel in jedem Bild einer Kombo, sonst geht der Rhythmus verloren.

Sound (falls je): Der „Pop“ liegt exakt auf dem Trefferbild. 2 Bilder Versatz fallen schon auf. Erster Kontakt, Beginn des Hitstops, hellstes Blitzbild und Ton dürfen höchstens 1 Bild auseinander liegen.

---

## 5b. Kamera

- **Grundeinstellung:** Seitenansicht, halbtotal, beide Figuren ganz im Bild.
- **Bildgrößen wechseln**, aber immer wieder eine **Totale** zeigen, damit der Zuschauer weiß, wo beide stehen. Nur nahe Einstellungen werden eintönig und verwirren.
- **Haken** wirken im **Profil** am glaubwürdigsten. **Fronttritte** wirken von vorn oder über die Schulter.
- **Untersicht / Obersicht** zeigen Machtwechsel: Wer gerade gewinnt, wird von unten gezeigt. Eine **schiefe Kamera** (Dutch Angle) zeigt Chaos oder Taumeln.
- **Ruhige, fließende Kamerafahrten** zeigen die Choreografie. Handkamera-Wackeln nur als Absicht, nicht als Ersatz für gute Choreografie.
- **Kamera beim Treffer:** 1 Bild Kontakt, kurze Pause, dann abrupt raus oder rein. Danach langsamer zurück in die Grundeinstellung.

---

## 6. Technik (wie ich es baue)

- **Rig:** Feste Knochenlängen, nur Gelenkwinkel werden gedreht (Prinzip Pivot / Stick Nodes). Runde Gelenke, dicke runde Striche (Breite 14,5), Kopf als Kreis, Füße.
- **Arm- und Bein-IK** zum Zielen auf den Gegner. Die Knierichtung steht fest (Knie zeigt nach vorn), damit nichts umklappt.
- **Interpolation:** Gelenkwinkel auf Bögen, Spacing-Kurve pro Zwischenbild (0 = voriger Key, 1 = nächster). Darüber eine **Overlap-Schicht** mit Feder-Nachlauf (Prinzip Overgrowth: wenige Keys und gute Interpolation).
- **Auf Einsern:** 24 fps, jedes Bild eine eigene Pose. Für Stick Nodes empfehlen manche 11–16 fps mit Extremposen. Mein Stil bleibt 24 fps auf Einsern, außer der Nutzer will es anders.
- **Override pro Bild:** Jedes Zwischenbild bleibt von Hand korrigierbar.
- **Lange Kämpfe (Minuten):** Eine Choreografie-Engine mit einem Drehbuch in Akten. Jeder Move wird beim Aufruf frisch posiert, keine Move-Bibliothek mit festen Posen.
- **Ausgabe:** HTML/Canvas zum Abspielen (Schalter: Rig an/aus, Effekte an/aus, feste Kamera). Mit Node bzw. Playwright als PNG rendern, mit ffmpeg zum MP4 (normal und verlangsamt, z. B. 6 fps zum Prüfen).
- **Prüfansichten:** Zwiebelhaut, Bahn der Faust als Linie, Key-Blatt als Bild.

### Automatische Prüfung (immer über alle Bilder)
- gültige Zahlen, nichts unter dem Boden
- niemand außerhalb des Kamerabilds
- Figuren nicht ineinander und nicht vertauscht
- keine Sprünge zwischen zwei Bildern (außer beim Teleport)
- Treffer berühren ihr Ziel
- Füße rutschen nicht, solange kein Schritt kommt

Danach schaue ich mir Stichproben als Bilder wirklich an, besonders Treffer, Stürze und Effekte.

---

## 7. Meine bekannten Fehler (aus den Korrekturen des Nutzers)

Darauf achte ich besonders, bevor ich etwas zeige:

1. **Arme gehen bei mir nach oben.** Die Deckung sitzt am Kinn, die Unterarme hängen.
2. **Der hintere Arm hängt nicht hinten, er arbeitet mit.** Er bleibt vorn am Körper oder beim Gegner. Der Oberarm-Winkel lag bei mir 125–170°, richtig war −24 bis 75°. Das war in 7 von 10 markierten Bildern falsch.
3. **Vorderen und hinteren Arm nicht vertauschen.** Die Zuordnung bleibt über alle Bilder gleich.
4. **Die Hand verschwindet im eigenen Kopf** oder Körper. Glieder müssen als Silhouette lesbar sein.
5. **Knie beim Einknicken und Taumeln zeigen nach vorn.**
6. **Ein Tritt wirkt albern**, wenn er zu nah ist und die Arme fliegen. Besser: genug Abstand, Knie waagerecht zum Ziel anziehen, Bein gerade raus, Arme eng, Blick über die Schulter.
7. **Posen ohne Absicht:** Jede Pose muss aus dem Plan begründbar sein.

---

## 8. Checkliste vor dem Zeigen

- [ ] Liest man jeden Treffer bei voller Geschwindigkeit? Auch bei ×1,25?
- [ ] Erkennt man bei jedem Treffer in unter einer Sekunde, wer getroffen hat und wie hart (leicht, mittel, Finisher)?
- [ ] Liegen Kontakt, Hitstop und Blitz auf demselben Bild?
- [ ] Gibt es vor jedem Schlag ein Ausholen und danach eine Reaktion?
- [ ] Ungleichmäßiges Spacing, Bögen, Overlap vorhanden?
- [ ] Im Trefferbild kein Wisch? Treffer berührt das Ziel?
- [ ] Füße stehen, Schwerpunkt stimmt, Knie richtig?
- [ ] Punkte aus Abschnitt 7 geprüft?
- [ ] Rhythmus mit Pausen, Steigerung, kein Move doppelt?
- [ ] Automatische Prüfung über alle Bilder grün?
- [ ] Video normal **und** verlangsamt angeschaut (Stichproben-Bilder)?

---

## 9. Ablauf mit dem Nutzer

1. **Plan** als Markdown: Ziel, Länge, Beats-Tabelle (Bild, Angreifer, Reaktion, Timing, Effekte). Abnahme.
2. **Key-Blatt:** alle Keys und Breakdowns als Bild und im Editor. Der Nutzer markiert Fehler (falsches Glied rot, roter Strich, wo es hin soll). Ich drehe nur die markierten Glieder auf den Strich.
3. **Blocking-Video:** nur Keys, hart geschnitten. Prüft Timing und Lesbarkeit.
4. **Einser:** alle Bilder mit Spacing und Overlap, als Video normal und langsam.
5. **Feinschliff:** Effekte pro Treffer, Kamera, Schatten, Korrekturen pro Bild.

Ich arbeite auf meinem Entwicklungs-Branch, committe nach jedem Schritt und pushe. Am Ende schreibe ich einen kurzen Stand in die README der Studie.

---

## Quellen

- Adobe, Key Poses: https://www.adobe.com/creativecloud/animation/discover/animation-key-poses
- Animation Mentor, Schwertkampf und Kampfsequenzen: https://www.animationmentor.com/blog/tutorial-animate-sword-fights-battle-sequences/
- Game Developer, 12 Prinzipien in Spielen: https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games
- Game Developer, Animationen bei Treffereffekten: https://gamedeveloper.com/programming/the-role-of-animations-in-hit-effects
- Gamineai, Hitstop, Smear und Impact-Timing: https://gamineai.com/blog/pixel-art-combat-fx-hitstop-smear-frames-impact-timing-2026
- 80.lv, flüssige und kraftvolle Animation: https://80.lv/articles/tips-on-making-fluid-and-powerful-animations
- Bloop Animation, zwei Figuren interagieren: https://www.bloopanimation.com/lesson/character-interacting-2
- Bloop Animation, Stickfigur-Animatoren: https://www.bloopanimation.com/6-stick-figure-animators-you-should-know/
- StudioBinder, Kampfszene im Storyboard: https://www.studiobinder.com/blog/how-to-storyboard-a-fight-scene/
- Gnomon, komplexe Kampfsequenz: https://thegnomonworkshop.com/workshops/animating-a-complex-fight-action-sequence-in-maya
- Stick-Nodes-Community: https://sticknodes.com/tutorials/
- Art 379, Anticipation & Impacts: https://sites.google.com/view/art379/lessons/anticipation-impacts
- Jonathan Cooper, *Game Anim*, Kapitel 3 (über Game Developer, 12 Prinzipien)
- Aus Studie 02 übernommen: Pixelblog 53 (Schläge und Tritte), David Rosen, GDC 2014 (Overgrowth), Skullgirls-Vortrag (GDC 2014).

Hinweis: Gelesen habe ich die Seiten von gamineai, 80.lv (Skullgirls-Vortrag), Art 379, Game Developer (zwei Artikel) und StudioBinder. Animation Mentor blockt automatische Abrufe, die Bloop-Seite ist nur Werbung für einen Kurs. Alle Zahlen sind Faustregeln, keine festen Normen. Ich teste sie an der Animation.
