// Zwitscherbox: Bewegung erkannt -> Vogelgezwitscher.
// Einstellungen stehen in include/config.h.
//
// Entstanden aus dem DFPlayer-Beispiel von Angelo Qiao (DFRobot, LGPL),
// <https://www.dfrobot.com/product-1121.html>

#include <Arduino.h>
#include <DFRobotDFPlayerMini.h>
#include <SoftwareSerial.h>

#include "config.h"

SoftwareSerial mp3Serial(PIN_MP3_RX, PIN_MP3_TX);
DFRobotDFPlayerMini mp3;

unsigned long letzteBewegung = 0;
unsigned long titelStart = 0;
bool spielt = false;
bool pausiert = false;  // ein angefangener Titel wartet
int anzahlTitel = 0;
int titel = 0;

void naechsterTitel() {
  if (anzahlTitel > 1 && ZUFALL) {
    // zufällig, aber nie zweimal derselbe hintereinander
    int neu = random(1, anzahlTitel);
    titel = (neu >= titel && titel > 0) ? neu + 1 : neu;
  } else {
    titel = (anzahlTitel > 0) ? titel % anzahlTitel + 1 : 1;
  }
  Serial.print(F("Titel "));
  Serial.println(titel);
  mp3.play(titel);
  titelStart = millis();
}

void starten() {
  if (pausiert) {
    mp3.start();  // dort weiter, wo es aufgehört hat
    pausiert = false;
  } else {
    naechsterTitel();
  }
  spielt = true;
}

void anhalten() {
  Serial.println(F("Ruhe, Pause."));
  mp3.pause();
  spielt = false;
  pausiert = true;
}

void setup() {
  pinMode(PIN_BEWEGUNG, INPUT);
  Serial.begin(9600);
  mp3Serial.begin(9600);
  randomSeed(analogRead(A0));

  Serial.println(F("Zwitscherbox startet ..."));
  while (!mp3.begin(mp3Serial, true, true)) {
    Serial.println(F("Kein DFPlayer: Kabel und SD-Karte prüfen."));
    delay(1000);
  }
  mp3.volume(LAUTSTAERKE);
  anzahlTitel = mp3.readFileCounts();  // -1, wenn keine Antwort kommt
  Serial.print(F("Bereit, Titel auf der Karte: "));
  Serial.println(anzahlTitel);
}

void loop() {
  if (digitalRead(PIN_BEWEGUNG) == HIGH) {
    letzteBewegung = millis();
    if (!spielt) {
      Serial.println(F("Bewegung!"));
      starten();
    }
  } else if (spielt && millis() - letzteBewegung >= NACHLAUF_MS) {
    anhalten();
  }

  if (mp3.available()) {
    uint8_t typ = mp3.readType();
    int wert = mp3.read();
    if (typ == DFPlayerPlayFinished) {
      // Der DFPlayer meldet das Ende gern doppelt, deshalb die Sperre.
      if (spielt && millis() - titelStart > 1000) {
        naechsterTitel();
      } else if (!spielt) {
        pausiert = false;
      }
    } else if (typ == DFPlayerError) {
      Serial.print(F("DFPlayer-Fehler "));
      Serial.println(wert);
    }
  }
}
