# Zwitscherbox

Ein kleines Haus, das losträllert, sobald jemand vorbeikommt. Bewegungsmelder,
MP3-Modul, Lautsprecher und ein Arduino, mehr steckt nicht drin.

**Website:** https://reggaeulli.github.io/zwitscherbox/

| Aus Sperrholz gebaut | Zum Ausdrucken |
|---|---|
| ![Die selbstgebaute Box aus Sperrholz von vorne](site/img/bau-front.jpg) | ![3D-Modell des druckbaren Gehäuses](site/img/haus.png) |

## Was sie macht

Jemand läuft vorbei, die Box spielt einen zufälligen Titel von der SD-Karte.
30 Sekunden nach der letzten Bewegung pausiert sie. Beim nächsten Mal geht es an
derselben Stelle weiter.

## Nachbauen

1. **Teile besorgen:** [Teileliste](doc/teileliste.md)
2. **Gehäuse drucken:** [front.stl](cad/stl/front.stl) und [rueckwand.stl](cad/stl/rueckwand.stl), beide ohne Stützmaterial
3. **Verkabeln und zusammenbauen:** [Bauanleitung](doc/bauanleitung.md)
4. **Firmware aufspielen:** `pio run -t upload` mit [PlatformIO](https://platformio.org/)
5. **Vogelstimmen auf die SD-Karte kopieren**, fertig

![Schaltplan](site/img/schaltplan.svg)

Das gedruckte Gehäuse ist am Computer auf Kollisionen geprüft, aber noch nicht
probegedruckt. Miss deine Bauteile vorher nach, vor allem den Lautsprecher.

## Einstellen

Lautstärke, Nachlaufzeit und Zufallswiedergabe stehen in [include/config.h](include/config.h).

## Gehäuse anpassen

Alle Maße stehen oben in [cad/gehaeuse.py](cad/gehaeuse.py). Das Skript prüft nach
jeder Änderung, ob noch alles hineinpasst, und exportiert STL und STEP neu.

```
pip install -r cad/requirements.txt
python cad/gehaeuse.py
```

## Wie es weitergeht

Version 2 soll billiger werden, ohne Arduino auskommen und mit Batterien laufen:
[Plan für V2](doc/v2.md).

## In English

A small house that plays birdsong when someone walks by: Arduino Uno, HC-SR501
motion sensor, DFPlayer Mini and a 3" speaker. STL files are in [cad/stl](cad/stl),
wiring is shown above, settings live in [include/config.h](include/config.h).

## Lizenz

[GPL-3.0](LICENSE). Die Firmware geht auf das DFPlayer-Beispiel von DFRobot (LGPL) zurück.
Schrift der Website: Bricolage Grotesque ([OFL](site/fonts/OFL.txt)).

Privates Bastelprojekt. „Zwitscherbox“ ist eine Marke der Relaxound GmbH, zu der
keine Verbindung besteht.
