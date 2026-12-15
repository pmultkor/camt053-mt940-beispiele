# 03: Rücklastschrift und Storno

Bildet beide Storno-Richtungen ab, die in Parsern häufig falsch mit Vorzeichen versehen werden:

- **Storno Haben (`RC` in MT940 ↔ `CdtDbtInd=DBIT` mit `RvslInd=true` in CAMT.053):** Eine zuvor gutgeschriebene Lastschrift über `640,00 EUR` platzt mangels Deckung (`AM04`) und mindert den Saldo um `-640,00 EUR`, zzgl. `4,50 EUR` Rücklastschriftentgelt.
- **Storno Soll (`RD` in MT940 ↔ `CdtDbtInd=CRDT` mit `RvslInd=true` in CAMT.053):** Eine doppelt abgebuchte Lastschrift über `195,00 EUR` (`DUPL`) wird storniert und erhöht den Saldo um `+195,00 EUR`.

Wichtige Regel nach ISO 20022: In CAMT.053 gibt `<CdtDbtInd>` stets die wirksame Saldorichtung an. `<RvslInd>true</RvslInd>` dreht das Vorzeichen **nicht** noch einmal um. In MT940 bedeutet `RC` (Reversal of Credit) dagegen `-` und `RD` (Reversal of Debit) `+`.

Dateien: [`camt053.xml`](camt053.xml), [`mt940.sta`](mt940.sta).

## Salden

- **Konto:** `DE89370400440532013000` (EUR)
- **Anfangssaldo (`OPBD` / `:60F:`):** `5.000,00 EUR` (Haben, 01.11.2026)
- **Endsaldo (`CLBD` / `:62F:`):** `4.995,50 EUR` (Haben, 12.11.2026)

## Buchungen

| Buchungstag | Wertstellung | Betrag (EUR) | CAMT.053 | MT940 | Rückgabegrund / Vorgang |
|---|---|---:|---|---|---|
| 2026-11-03 | 2026-11-03 | `+640,00` | `CRDT` | `C` | Lastschrifteinzug (`171`) |
| 2026-11-06 | 2026-11-03 | `-640,00` | `DBIT` + `RvslInd=true` | `RC` | Rücklastschrift `AM04` (`109`) |
| 2026-11-06 | 2026-11-06 | `-4,50` | `DBIT` | `D` | Entgelt Rücklastschrift (`805`) |
| 2026-11-09 | 2026-11-09 | `-195,00` | `DBIT` | `D` | SEPA-Basislastschrift (`105`) |
| 2026-11-10 | 2026-11-09 | `+195,00` | `CRDT` + `RvslInd=true` | `RD` | Storno Doppelbuchung `DUPL` (`109`) |
