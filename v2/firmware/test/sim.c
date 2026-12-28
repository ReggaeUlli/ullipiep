// Lässt die echte Firmware auf einem simulierten ATtiny85 laufen. Der DFPlayer
// ist nachgebildet: Er liest die Bits vom Pin mit, antwortet und "spielt" Titel.
#include <simavr/avr_ioport.h>
#include <simavr/sim_avr.h>
#include <simavr/sim_elf.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MHZ 8000000.0
enum { TX, STROM, PIR, BUSY, RX };

typedef struct { const char *name; int karte, titel, mv; double laenge, tempo, ende; double pir[8][2]; } Szene;

static avr_t *avr;
static avr_irq_t *pin[5];
static Szene sz;
static int an, schlecht, gespielt, lauter, fremd, letzter, doppelt;
static double t_an, t_aus, t_titel, an_gesamt, bereit, start_verzug, t_pir;
static uint8_t txq[64]; static int txn, txp, txbit; static double txt;
static uint8_t rx[10]; static int rxn, rxbit = -1; static uint8_t rxb; static double rxt; static int tx_pegel;

static double jetzt(void) { return avr->cycle / MHZ; }
static void setze(int p, int v) { avr_raise_irq(pin[p], v); }

static void antwort(uint8_t cmd, int w) {
  uint8_t p[10] = {0x7E, 0xFF, 6, cmd, 0, w >> 8, w}; uint16_t s = 0;
  for (int i = 1; i < 7; i++) s -= p[i];
  p[7] = s >> 8; p[8] = s; p[9] = 0xEF;
  if (txp >= txn) { txp = txn = 0; txbit = 0; txt = jetzt() + 0.02; }
  memcpy(txq + txn, p, 10); txn += 10;
}
static void paket(void) {
  uint16_t s = 0; for (int i = 1; i < 7; i++) s -= rx[i];
  if (rx[1] != 0xFF || rx[2] != 6 || rx[9] != 0xEF || s != (uint16_t)(rx[7] << 8 | rx[8])) { schlecht++; return; }
  int w = rx[5] << 8 | rx[6];
  if (jetzt() < bereit || !sz.karte) return;
  if (rx[3] == 0x48) antwort(0x48, sz.titel);
  else if (rx[3] == 0x06) lauter = w;
  else if (rx[3] == 0x03) {
    if (w < 1 || w > sz.titel) fremd++;
    if (w == letzter && sz.titel > 1) doppelt++;
    if (!gespielt) start_verzug = jetzt() - t_pir;
    letzter = w; gespielt++; t_titel = jetzt() + 0.1;
  }
}
static void tx_hook(avr_irq_t *i, uint32_t v, void *p) {
  (void)i; (void)p;
  if (an && !v && tx_pegel && rxbit < 0) { rxbit = 0; rxb = 0; rxt = jetzt() + 1.5 / 9600; }
  tx_pegel = v;
}
static void strom_hook(avr_irq_t *i, uint32_t v, void *p) {
  (void)i; (void)p;
  int neu = !v; if (neu == an) return; an = neu;
  if (an) { t_an = jetzt(); bereit = t_an + 1.8; t_titel = -1; rxn = 0; rxbit = -1; setze(BUSY, 1); setze(RX, 1); }
  else { t_aus = jetzt(); an_gesamt += t_aus - t_an; setze(BUSY, 0); setze(RX, 0); txn = txp = 0; }
}
static void schlaf(avr_t *a, avr_cycle_count_t n) { (void)a; (void)n; }

static int lauf(const char *elf, Szene s) {
  sz = s; an = schlecht = gespielt = lauter = fremd = letzter = doppelt = 0; an_gesamt = t_aus = start_verzug = 0;
  txn = txp = 0; rxn = 0; rxbit = -1; tx_pegel = 0; t_pir = s.pir[0][0];
  elf_firmware_t f; memset(&f, 0, sizeof f); elf_read_firmware(elf, &f);
  avr = avr_make_mcu_by_name("attiny85"); avr_init(avr); avr->log = 1;
  f.frequency = MHZ; avr_load_firmware(avr, &f); avr->frequency = MHZ;
  avr->vcc = avr->avcc = avr->aref = s.mv; avr->sleep = schlaf;
  for (int i = 0; i < 5; i++) pin[i] = avr_io_getirq(avr, AVR_IOCTL_IOPORT_GETIRQ('B'), i);
  an = 0; avr_irq_register_notify(pin[TX], tx_hook, 0); avr_irq_register_notify(pin[STROM], strom_hook, 0);
  double wach = 0, bit = 1 / (9600.0 * s.tempo); int pir = 0, gemeldet = 0; double wach_ruhe = 0;
  setze(PIR, 0); setze(BUSY, 0); setze(RX, 0);
  while (jetzt() < s.ende) {
    double t0 = jetzt(); int st = avr_run(avr); double t = jetzt();
    if (st == cpu_Done || st == cpu_Crashed) { printf("ABSTURZ\n"); return 1; }
    if (st != cpu_Sleeping) { wach += t - t0; if (!an) wach_ruhe += t - t0; }
    int p = 0; for (int i = 0; i < 8; i++) if (s.pir[i][1] > 0 && t >= s.pir[i][0] && t < s.pir[i][1]) p = 1;
    if (p != pir) { pir = p; setze(PIR, p); }
    if (!an) { gemeldet = 0; continue; }
    if (!gemeldet && s.karte && t >= bereit) { gemeldet = 1; antwort(0x3F, 2); }
    if (t_titel > 0) setze(BUSY, !(t >= t_titel && t < t_titel + s.laenge));
    if (rxbit >= 0 && t >= rxt) {
      if (rxbit < 8) { rxb = rxb >> 1 | (tx_pegel ? 0x80 : 0); rxbit++; rxt += bit; }
      else { rxbit = -1; if (!tx_pegel) schlecht++; if (rxn || rxb == 0x7E) rx[rxn++] = rxb; if (rxn == 10) { rxn = 0; paket(); } }
    }
    if (txp < txn && t >= txt) {
      uint8_t b = txq[txp]; int v = txbit == 0 ? 0 : txbit <= 8 ? b >> (txbit - 1) & 1 : 1;
      setze(RX, v); txt += bit; if (++txbit > 10) { txbit = 0; txp++; }
    }
  }
  if (an) an_gesamt += jetzt() - t_an;
  printf("  %-34s an %6.1f s, Titel %2d, wach ohne Musik %4.1f s, Start nach %.1f s\n", s.name, an_gesamt, gespielt, wach_ruhe, start_verzug);
  return schlecht || fremd || doppelt;
}
static int fehler;
static void pruefe(int ok, const char *was) { if (!ok) { printf("    FEHLER: %s\n", was); fehler++; } }

int main(int c, char **v) {
  const char *e = c > 1 ? v[1] : "ullipiep-v2.elf";
  Szene n = {"eine Bewegung", 1, 12, 4500, 8, 1.0, 60, {{5, 8}}};
  int k = lauf(e, n);
  pruefe(!k, "Protokoll"); pruefe(gespielt >= 2 && gespielt <= 4, "spielt weiter"); pruefe(!an, "geht aus");
  pruefe(an_gesamt > 20 && an_gesamt < 30, "Nachlaufzeit"); pruefe(lauter == 2, "blendet aus"); pruefe(start_verzug < 2.5, "startet zügig");
  Szene s;
  s = n; s.name = "DFPlayer-Takt 3 % zu schnell"; s.tempo = 1.03; k = lauf(e, s); pruefe(!k && gespielt >= 2, "Protokoll");
  s = n; s.name = "DFPlayer-Takt 3 % zu langsam"; s.tempo = 0.97; k = lauf(e, s); pruefe(!k && gespielt >= 2, "Protokoll");
  s = n; s.name = "nur ein Lied auf der Karte"; s.titel = 1; k = lauf(e, s); pruefe(!k && gespielt >= 2, "wiederholt");
  s = n; s.name = "keine SD-Karte"; s.karte = 0; k = lauf(e, s); pruefe(!k && !gespielt && !an && an_gesamt < 6, "gibt schnell auf");
  s = n; s.name = "Batterie leer (3,3 V)"; s.mv = 3300; k = lauf(e, s); pruefe(an_gesamt == 0, "bleibt aus");
  s = n; s.name = "jemand bleibt stehen"; s.pir[0][1] = 400; s.ende = 230; k = lauf(e, s); pruefe(!k && !an && an_gesamt > 175 && an_gesamt < 190, "Höchstdauer");
  s = n; s.name = "Fehlauslösung beim Abschalten"; s.ende = 70; s.pir[1][0] = 30.5; s.pir[1][1] = 33; k = lauf(e, s); pruefe(!k && an_gesamt < 30, "weckt sich nicht selbst");
  s = n; s.name = "zweimal vorbeigelaufen"; s.ende = 90; s.pir[1][0] = 50; s.pir[1][1] = 53; k = lauf(e, s); pruefe(!k && an_gesamt > 40 && !an, "geht wieder an");
  s = n; s.name = "niemand da"; s.pir[0][1] = 0; k = lauf(e, s); pruefe(!an_gesamt, "bleibt aus");
  puts(fehler ? "FEHLGESCHLAGEN" : "Alle Szenen ok"); return fehler != 0;
}
