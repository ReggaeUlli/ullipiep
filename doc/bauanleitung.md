# Bauanleitung V1

## 1. Drucken

- Front mit der Vorderseite nach unten, Rückwand mit der Außenseite nach unten. So liegen die STL-Dateien schon.
- Kein Stützmaterial, 0,2 mm Schichthöhe, 3 Wandlinien, 15 % Füllung. PLA reicht.
- Druckbett: mindestens 120 × 200 mm.
- Der Vogel ist 0,6 mm tief eingelassen. Mit einem Farbwechsel oder etwas Acrylfarbe kommt er gut heraus.

## 2. SD-Karte vorbereiten

Karte in FAT32 formatieren und die MP3-Dateien `0001.mp3`, `0002.mp3` … nacheinander
ins Hauptverzeichnis kopieren. Der DFPlayer zählt nach Kopierreihenfolge, nicht nach Namen.

Aufnahmen gibt es zum Beispiel bei [xeno-canto](https://xeno-canto.org/). Die Lizenz
steht bei jeder Aufnahme dabei.

## 3. Verkabeln

![Schaltplan](../site/img/schaltplan.svg)

| Von | Nach |
|---|---|
| HC-SR501 VCC | Uno 5V |
| HC-SR501 GND | Uno GND |
| HC-SR501 OUT | Uno D2 |
| DFPlayer VCC | Uno 5V |
| DFPlayer GND | Uno GND |
| DFPlayer TX | Uno D10 |
| DFPlayer RX | Uno D11, über 1 kΩ |
| DFPlayer SPK_1, SPK_2 | Lautsprecher |

- Der Uno hat 5V nur einmal auf der Buchsenleiste. Zwei Kabel zusammenlöten und mit Schrumpfschlauch isolieren.
- Den Lautsprecher nie mit GND verbinden, der DFPlayer treibt beide Leitungen.
- Beschriftung auf den eigenen Modulen prüfen. Beim HC-SR501 verdeckt die Linse die Pin-Namen.

## 4. Firmware und Test

`pio run -t upload`, dann `pio device monitor`. Nach etwa einer Minute hat sich der
Bewegungsmelder eingemessen. Erst einbauen, wenn auf dem Tisch alles läuft.

Am HC-SR501 die Verzögerung (Tx) ganz nach links drehen. Die Nachlaufzeit regelt die Firmware.

## 5. Einbauen

![Blick von hinten in die Box mit allen Bauteilen](../site/img/innen.png)

1. Lautsprecher auf die vier Zapfen setzen und mit Heißkleber sichern.
2. Bewegungsmelder mit der Linse durch das runde Loch stecken, auf die Zapfen drücken, sichern.
3. Arduino mit der USB-Buchse zum Ausschnitt anschrauben.
4. DFPlayer mit dem Kartenschacht zum Schlitz in den Rahmen legen, die Pins zeigen nach hinten. Mit einem Tropfen Heißkleber sichern.
5. Kabel stecken, kurz testen, Rückwand mit fünf Schrauben schließen.

![Explosionsansicht: Front, Bauteile, Rückwand](../site/img/explosion.png)

Aufhängen geht am Schlüsselloch in der Rückwand, hinstellen auch.

## Fotos vom Original

| | |
|---|---|
| ![Werkbank mit Werkzeug und Bauteilen](../site/img/bau-werkbank.jpg) | ![USB-Kabel in der Seitenwand, daneben der Ausschnitt für die SD-Karte](../site/img/bau-usb.jpg) |

## Wenn etwas klemmt

| Problem | Lösung |
|---|---|
| Monitor meldet „Kein DFPlayer“ | TX und RX vertauscht, Karte fehlt oder nicht FAT32 |
| Rauschen oder Brummen | 1 kΩ in der RX-Leitung, kürzere Kabel, anderes Netzteil |
| Löst ständig aus | Empfindlichkeit (Sx) kleiner drehen, nicht auf Heizung oder Fenster richten |
| Geht an der Powerbank aus | Die Box braucht zu wenig Strom, die Powerbank schaltet ab. Netzteil nehmen |
