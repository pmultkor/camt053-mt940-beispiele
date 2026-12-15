# 02: Sollsaldo und Vorzeichenwechsel

Kontoauszug mit negativem Anfangssaldo (`DBIT` in CAMT.053, `D` in `:60F:` bei MT940), weiterer Belastung im Soll, exaktem Durchgang durch `0,00 EUR` und anschließendem Wechsel in einen positiven Habensaldo (`CRDT` / `C`).

Prüft, ob ein Parser das Soll/Haben-Kennzeichen auch auf den Anfangs- und Endsaldo anwendet und Beträge nicht ohne Vorzeichen verarbeitet.

Dateien: [`camt053.xml`](camt053.xml), [`mt940.sta`](mt940.sta).

## Salden

- **Konto:** `DE89370400440532013000` (EUR)
- **Anfangssaldo (`OPBD` / `:60F:`):** `-1.250,40 EUR` (Soll, `DBIT` / `D`, 01.11.2026)
- **Endsaldo (`CLBD` / `:62F:`):** `+1.900,40 EUR` (Haben, `CRDT` / `C`, 10.11.2026)

## Buchungen

| Buchungstag | Wertstellung | Betrag (EUR) | Zwischensaldo (EUR) | Vorgang | Gegenpartei |
|---|---|---:|---:|---|---|
| 2026-11-02 | 2026-11-02 | `-380,60` | `-1.631,00` | SEPA-Überweisung | Werkzeugwerk Nord GmbH |
| 2026-11-04 | 2026-11-04 | `+1.631,00` | `0,00` | SEPA-Überweisung | Beispielbau GmbH |
| 2026-11-06 | 2026-11-06 | `+2.150,00` | `+2.150,00` | SEPA-Überweisung | Kundenservice Mitte KG |
| 2026-11-09 | 2026-11-09 | `-249,60` | `+1.900,40` | SEPA-Basislastschrift | Bueroausstattung Beispiel GmbH |
