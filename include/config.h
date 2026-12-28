#pragma once
// Hier stellst du die Box ein.

constexpr uint8_t PIN_BEWEGUNG = 2;    // OUT vom HC-SR501
constexpr uint8_t PIN_MP3_RX = 10;     // <- TX vom DFPlayer
constexpr uint8_t PIN_MP3_TX = 11;     // -> RX vom DFPlayer (über 1 kOhm)

constexpr uint8_t LAUTSTAERKE = 15;    // 0 bis 30
constexpr unsigned long NACHLAUF_MS = 30000;  // so lange zwitschert es nach der letzten Bewegung
constexpr bool ZUFALL = true;          // false: Titel der Reihe nach
