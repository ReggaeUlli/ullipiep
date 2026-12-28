// Ullipiep V2: schläft, bis sich etwas bewegt, dann singt er.
// ATtiny85 mit internem 8-MHz-Takt. Die Fuses bleiben ab Werk, der Takt wird
// in der Software umgestellt. Einstellungen stehen in config.h.

#include <avr/eeprom.h>
#include <avr/interrupt.h>
#include <avr/io.h>
#include <avr/power.h>
#include <avr/sleep.h>
#include <stdbool.h>
#include <stdint.h>
#include <util/delay.h>

#include "config.h"

#define BIT_US 104  // 9600 Baud

static uint16_t zufall;
static uint16_t letzter_titel;

static bool ist_high(uint8_t pin) { return PINB & _BV(pin); }

// ---- Zufall --------------------------------------------------------------

static uint16_t wuerfeln(uint16_t bis) {  // 1 bis `bis`
  zufall ^= TCNT0;                        // Zählerstand hängt vom DFPlayer ab
  if (!zufall) zufall = 0xACE1;
  zufall ^= zufall << 7;
  zufall ^= zufall >> 9;
  zufall ^= zufall << 8;
  return zufall % bis + 1;
}

// ---- Serielle Leitung zum DFPlayer ---------------------------------------

static void sende_byte(uint8_t b) {
  PORTB &= ~_BV(PIN_TX);
  _delay_us(BIT_US);
  for (uint8_t i = 0; i < 8; i++) {
    if (b & 1) PORTB |= _BV(PIN_TX);
    else PORTB &= ~_BV(PIN_TX);
    b >>= 1;
    _delay_us(BIT_US - 1);
  }
  PORTB |= _BV(PIN_TX);
  _delay_us(BIT_US);
}

static void befehl(uint8_t cmd, uint16_t wert) {
  uint8_t p[6] = {0xFF, 0x06, cmd, 0x00, wert >> 8, wert & 0xFF};
  uint16_t summe = 0;
  sende_byte(0x7E);
  for (uint8_t i = 0; i < 6; i++) {
    summe -= p[i];
    sende_byte(p[i]);
  }
  sende_byte(summe >> 8);
  sende_byte(summe & 0xFF);
  sende_byte(0xEF);
}

// Wartet höchstens *rest_ms auf ein Byte. -1: nichts gekommen.
static int16_t lese_byte(uint16_t *rest_ms) {
  uint8_t takt = 0;
  while (ist_high(PIN_RX)) {
    _delay_us(9);
    if (++takt >= 100) {
      takt = 0;
      if (*rest_ms == 0) return -1;
      --*rest_ms;
    }
  }
  _delay_us(BIT_US + BIT_US / 2 - 8);
  uint8_t b = 0;
  for (uint8_t i = 0; i < 8; i++) {
    b >>= 1;
    if (ist_high(PIN_RX)) b |= 0x80;
    _delay_us(BIT_US - 1);
  }
  return b;
}

// Wartet auf eine bestimmte Meldung und gibt ihren Wert zurück, sonst -1.
static int16_t warte_auf(uint8_t cmd, uint16_t rest_ms) {
  uint8_t p[10], n = 0;
  for (;;) {
    int16_t b = lese_byte(&rest_ms);
    if (b < 0) return -1;
    if (n == 0 && b != 0x7E) continue;
    p[n++] = b;
    if (n < 10) continue;
    n = 0;
    uint16_t summe = 0;
    for (uint8_t i = 1; i < 7; i++) summe -= p[i];
    if (p[9] == 0xEF && summe == (uint16_t)(p[7] << 8 | p[8]) && p[3] == cmd)
      return (p[5] << 8 | p[6]) & 0x7FFF;
  }
}

// ---- Strom ---------------------------------------------------------------

static void strom_an(void) {
  PORTB |= _BV(PIN_TX);
  PORTB &= ~_BV(PIN_STROM);
}

static void strom_aus(void) {
  PORTB |= _BV(PIN_STROM);
  PORTB &= ~_BV(PIN_TX);  // sonst versorgt sich der DFPlayer über die Datenleitung
}

static uint16_t batterie_mv(void) {
  power_adc_enable();
  ADMUX = _BV(MUX3) | _BV(MUX2);  // interne 1,1 V gegen die Batterie messen
  ADCSRA = _BV(ADEN) | _BV(ADPS2) | _BV(ADPS1);
  _delay_ms(2);
  uint16_t wert = 0;
  for (uint8_t i = 0; i < 2; i++) {  // die erste Messung ist ungenau
    ADCSRA |= _BV(ADSC);
    while (ADCSRA & _BV(ADSC)) {}
    wert = ADC;
  }
  ADCSRA = 0;
  power_adc_disable();
  return wert ? 1126400UL / wert : 0;
}

// ---- Schlafen ------------------------------------------------------------

EMPTY_INTERRUPT(PCINT0_vect)

static void schlafen_solange(bool pegel) {
  for (;;) {
    cli();
    if (ist_high(PIN_BEWEGUNG) != pegel) break;
    sleep_enable();
    sei();
    sleep_cpu();  // eine Änderung zwischen Prüfen und Einschlafen weckt trotzdem
    sleep_disable();
  }
  sei();
}

// ---- Singen --------------------------------------------------------------

static void naechster_titel(uint16_t anzahl) {
  uint16_t t = wuerfeln(anzahl);
  if (t == letzter_titel) t = t % anzahl + 1;
  letzter_titel = t;
  befehl(0x03, t);
}

static void singen(void) {
  strom_an();
  warte_auf(0x3F, 3500);  // DFPlayer meldet sich, sobald die Karte gelesen ist

  uint16_t anzahl = 0;
  for (uint8_t versuch = 0; versuch < 3 && !anzahl; versuch++) {
    befehl(0x48, 0);
    int16_t n = warte_auf(0x48, 300);
    if (n > 0) anzahl = n;
  }
  if (!anzahl) return;  // keine Karte oder keine Lieder

  befehl(0x06, LAUTSTAERKE);
  _delay_ms(50);
  naechster_titel(anzahl);

  uint16_t still = 0, gesamt = 0;  // in 10 ms
  uint8_t fertig = 0, anlauf = 150;
  while (still < NACHLAUF_S * 100U && gesamt < HOECHSTENS_S * 100U) {
    _delay_ms(10);
    gesamt++;
    still = ist_high(PIN_BEWEGUNG) ? 0 : still + 1;

    if (anlauf) anlauf--;  // so lange darf der Start eines Titels dauern
    fertig = ist_high(PIN_BUSY) ? fertig + 1 : 0;
    if (fertig >= 30 && !anlauf) {
      naechster_titel(anzahl);
      anlauf = 150;
      fertig = 0;
    } else if (fertig > 30) {
      fertig = 30;
    }
    if (gesamt % 100 == 0 && batterie_mv() < STOPP_MV) return;
  }

  for (int8_t v = LAUTSTAERKE - 2; v > 0; v -= 2) {  // ausblenden
    befehl(0x06, v);
    _delay_ms(120);
  }
}

int main(void) {
  clock_prescale_set(clock_div_1);

  PORTB = _BV(PIN_STROM);  // erst HIGH, dann Ausgang: der DFPlayer bleibt aus
  DDRB = _BV(PIN_STROM) | _BV(PIN_TX);

  ACSR = _BV(ACD);
  power_adc_disable();
  power_usi_disable();
  power_timer1_disable();
  TCCR0B = _BV(CS00);  // läuft nur für den Zufall mit

  // Nach jedem Batteriewechsel eine andere Reihenfolge
  zufall = eeprom_read_word((uint16_t *)0) + 0x3D09;
  eeprom_update_word((uint16_t *)0, zufall);

  PCMSK = _BV(PIN_BEWEGUNG);
  GIMSK = _BV(PCIE);
  set_sleep_mode(SLEEP_MODE_PWR_DOWN);

  for (;;) {
    schlafen_solange(true);   // warten, bis die letzte Bewegung vorbei ist
    schlafen_solange(false);  // warten, bis eine neue kommt
    if (batterie_mv() < START_MV) continue;
    singen();
    strom_aus();
    _delay_ms(SPERRZEIT_MS);
  }
}
