# Ullipiep V2: kleiner, billiger, mit Batterien

**Stand: Entwurf.** Die Firmware läuft im Simulator, das Gehäuse ist am Computer
geprüft. Aufgebaut und gemessen ist noch nichts.

![V1 und V2 im gleichen Maßstab](../site/img/v1-v2.png)

| | V1 | V2 |
|---|---|---|
| Steuerung | Arduino Uno | ATtiny85 |
| Bewegungsmelder | HC-SR501 | AM312 |
| Strom | USB-Kabel | 3 × AA |
| Lautsprecher | 3 Zoll | 40 mm, derselbe wie in der [Ullibox](https://github.com/ReggaeUlli/ullibox) |
| Größe | 116 × 198 × 42 mm | 68 × 111 × 44 mm, etwa ein Drittel des Volumens |

## So funktioniert es

1. Alles schläft. Nur der Bewegungsmelder passt auf, der DFPlayer ist ganz vom Strom getrennt.
2. Bewegung weckt den ATtiny. Er prüft die Batterien und schaltet den DFPlayer ein.
3. Der DFPlayer meldet, wie viele Lieder auf der Karte sind. Neue Lieder brauchen also keine neue Firmware.
4. Er singt zufällige Titel, bis 20 Sekunden Ruhe ist, höchstens aber 3 Minuten.
5. Ausblenden, Strom weg, schlafen.

## Schaltplan

![Schaltplan V2](../site/img/v2-schaltplan.svg)

## Teileliste

| Anzahl | Teil | Worauf achten |
|---|---|---|
| 1 | ATtiny85-20PU mit DIP-8-Sockel | Sockel nötig, zum Programmieren kommt der Chip heraus |
| 1 | DFPlayer Mini | |
| 1 | AM312 | Linse messen: je nach Händler 12 bis 13,5 mm (`PIR_LENS` in `cad/gehaeuse.py`) |
| 1 | P-MOSFET AO3401A | SOT-23, passt auf Lochraster oder eine kleine Adapterplatine. Muss bei 2,5 V am Gate schon durchschalten |
| 1 | Lautsprecher 40 × 40 mm, 4 Ω, 3 W | höchstens 20 mm tief, Löcher 32,5 mm auseinander |
| 1 | Batteriehalter 3 × AA mit Kabel, offen | 58 × 48 × 17 mm |
| 1 | microSD-Karte bis 32 GB | FAT32 |
| 1 | Lochrasterplatine | auf 56 × 25,4 mm zuschneiden |
| 2 / 1 / 1 | Widerstände 1 kΩ / 10 kΩ / 100 kΩ | |
| 1 / 1 | Kondensatoren 100 nF / 470 µF, mind. 6,3 V | Elko liegend einbauen, höchstens 10 mm dick |
| 1 | Schraube M3 × 12, Senkkopf | |
| etwas | Heißkleber, doppelseitiges Klebeband | Klebeband hält den Batteriehalter an der Rückwand |

## Wie lange halten die Batterien?

Gerechnet, nicht gemessen. Annahmen: 2000 mAh nutzbar, 100 mA beim Singen, 21 µA im Schlaf,
24 Sekunden pro Auslösung.

| Auslösungen am Tag | Laufzeit |
|---|---|
| 5 | knapp 1½ Jahre |
| 20 | etwa 5 Monate |
| 50 | etwa 2 Monate |

Der Schlafstrom spielt kaum eine Rolle, das Singen entscheidet. Kürzerer `NACHLAUF_S` hilft am meisten.

## Firmware

Einstellungen stehen in [firmware/src/config.h](firmware/src/config.h).

```
cd v2/firmware
make         # bauen
make test    # im Simulator prüfen
```

Der Test lässt die fertige Firmware auf einem simulierten ATtiny85 laufen und spielt zehn
Szenen durch, zum Beispiel leere Batterien, fehlende SD-Karte und jemanden, der stehen bleibt.

### Aufspielen mit dem Uno aus V1

1. In der Arduino-IDE das Beispiel **ArduinoISP** auf den Uno laden.
2. Danach 10 µF zwischen RESET (+) und GND (−) am Uno stecken.
3. ATtiny verbinden, ohne den Rest der Schaltung:

   | Uno | ATtiny85 |
   |---|---|
   | D10 | 1 (RESET) |
   | D11 | 5 |
   | D12 | 6 |
   | D13 | 7 |
   | 5V | 8 |
   | GND | 4 |

4. `make flash PORT=/dev/ttyACM0` oder `pio run -t upload --upload-port /dev/ttyACM0`

Fuses müssen nicht geändert werden.

## Gehäuse

![Blick von hinten in das Gehäuse](../site/img/v2-innen.png)

[v2-front.stl](cad/stl/v2-front.stl) und [v2-rueckwand.stl](cad/stl/v2-rueckwand.stl), beide ohne
Stützmaterial und schon richtig herum. Zum Batteriewechsel eine Schraube lösen und die Rückwand nach
hinten klappen.

![Explosionsansicht](../site/img/v2-explosion.png)

## Zuerst auf dem Steckbrett testen

- [ ] **Startzeit:** Der DFPlayer braucht laut Handbuch 1,5 bis 3 Sekunden, bis er spielt. Fühlt sich das zu träge an?
- [ ] **Schlafstrom:** Ziel unter 50 µA.
- [ ] **Strom beim Singen** bei gewünschter Lautstärke, danach die Laufzeit neu rechnen.
- [ ] **Einschalten:** Bricht die Spannung ein, wenn der MOSFET schaltet?
- [ ] **Bewegungsmelder an frischen Batterien:** Der AM312 liefert rund 3 V. Bei 4,8 V braucht der ATtiny 2,9 V für ein sicheres HIGH, das ist knapp.
- [ ] **Datenleitung:** Der interne Takt des ATtiny kann bei einzelnen Chips abweichen. Im Simulator klappt es bis ±3 %.
- [ ] **DFPlayer-Nachbauten:** Manche melden sich beim Einschalten anders. Dann wartet die Firmware 3,5 Sekunden und fragt selbst nach.
