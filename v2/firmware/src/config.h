#pragma once
// Hier stellst du den Ullipiep V2 ein.

#define LAUTSTAERKE 18    // 0 bis 30
#define NACHLAUF_S 20     // so lange singt er nach der letzten Bewegung
#define HOECHSTENS_S 180  // danach ist Pause, auch wenn noch jemand herumläuft
#define SPERRZEIT_MS 3000 // Ruhe nach dem Abschalten, damit er sich nicht selbst weckt

// Batteriewächter für 3 x AA. Der DFPlayer braucht mindestens 3,2 V.
#define START_MV 3400     // darunter fängt er gar nicht erst an
#define STOPP_MV 3200     // darunter hört er mitten im Lied auf

// Pins am ATtiny85 (in Klammern: Beinchen am DIP-8)
#define PIN_TX PB0        // (5) -> 1 kOhm -> RX vom DFPlayer
#define PIN_STROM PB1     // (6) -> Gate vom P-MOSFET, LOW = an
#define PIN_BEWEGUNG PB2  // (7) <- OUT vom AM312
#define PIN_BUSY PB3      // (2) <- BUSY vom DFPlayer, LOW = spielt
#define PIN_RX PB4        // (3) <- 1 kOhm <- TX vom DFPlayer
