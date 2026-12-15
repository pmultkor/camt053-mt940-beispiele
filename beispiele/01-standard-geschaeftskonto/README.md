# 01: Standard-Geschäftskonto

Typischer Monatsauszug eines Geschäftskontos mit positivem Anfangs- und Endsaldo (`CRDT` / `C`) und den vier häufigsten Buchungsarten im deutschen Zahlungsverkehr:

- eingehende und ausgehende SEPA-Überweisung (`PMNT/RCDT/ESCT` und `PMNT/ICDT/ESCT`, GVC `166` / `116`);
- SEPA-Basislastschrift (`PMNT/RDDT/ESDD`, GVC `105`);
- Kartenzahlung am POS mit abweichender Wertstellung (`PMNT/CCRD/POSD`, GVC `106`);
- Kontoführungsentgelt ohne Gegenkonto (`ACMT/MDOP/CHRG`, GVC `805`).

Dateien: [`camt053.xml`](camt053.xml), [`mt940.sta`](mt940.sta).

## Salden

- **Konto:** `DE89370400440532013000` (EUR)
- **Anfangssaldo (`OPBD` / `:60F:`):** `12.450,00 EUR` (Haben, 01.11.2026)
- **Endsaldo (`CLBD` / `:62F:`):** `13.481,45 EUR` (Haben, 30.11.2026)

## Buchungen

| Buchungstag | Wertstellung | Betrag (EUR) | Vorgang | GVC / ISO-BTC | Gegenpartei |
|---|---|---:|---|---|---|
| 2026-11-02 | 2026-11-02 | `+2.380,00` | SEPA-Überweisung | `166` / `PMNT/RCDT/ESCT` | Beispielbau GmbH |
| 2026-11-05 | 2026-11-05 | `-845,20` | SEPA-Überweisung | `116` / `PMNT/ICDT/ESCT` | Nordlicht Grosshandel AG |
| 2026-11-12 | 2026-11-12 | `-420,00` | SEPA-Basislastschrift | `105` / `PMNT/RDDT/ESDD` | Stadtwerke Musterstadt GmbH |
| 2026-11-18 | 2026-11-19 | `-68,45` | Kartenzahlung | `106` / `PMNT/CCRD/POSD` | Tankstelle Ringstrasse |
| 2026-11-30 | 2026-11-30 | `-14,90` | Entgeltabschluss | `805` / `ACMT/MDOP/CHRG` | – |
