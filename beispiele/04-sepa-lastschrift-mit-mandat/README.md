# 04: SEPA-Lastschrift mit Mandat

SEPA-Basislastschriften (`CORE`, `PMNT/RDDT/ESDD`, GVC `105`) und eine SEPA-Firmenlastschrift (`B2B`, `PMNT/RDDT/BBDD`, GVC `104`) mit allen drei strukturierten SEPA-Referenzen:

- **End-to-End-Referenz:** `EREF+...` in MT940 `:86:?20..` ↔ `<Refs><EndToEndId>` in CAMT.053;
- **Mandatsreferenz:** `MREF+...` in MT940 `:86:?20..` ↔ `<Refs><MndtId>` in CAMT.053;
- **Gläubiger-Identifikationsnummer:** `CRED+...` in MT940 `:86:?20..` ↔ `<RltdPties><Cdtr><Pty><Id><PrvtId><Othr><Id>` (mit `<SchmeNm><Prtry>SEPA</Prtry></SchmeNm>`) in `camt.053.001.08`.

Alle Gläubiger-IDs (`DE98ZZZ09999999999`, `DE2800109999999998`) sind erfundene Muster-IDs mit gültiger Prüfziffer.

Dateien: [`camt053.xml`](camt053.xml), [`mt940.sta`](mt940.sta).

## Salden

- **Konto:** `DE89370400440532013000` (EUR)
- **Anfangssaldo (`OPBD` / `:60F:`):** `8.200,00 EUR` (Haben, 01.11.2026)
- **Endsaldo (`CLBD` / `:62F:`):** `4.173,00 EUR` (Haben, 20.11.2026)

## Buchungen

| Buchungstag | Wertstellung | Betrag (EUR) | Verfahren | EREF | MREF | CRED |
|---|---|---:|---|---|---|---|
| 2026-11-03 | 2026-11-03 | `-1.190,00` | CORE (`105`) | `MIETE-2026-11-0042` | `MANDAT-GP-2023-00881` | `DE98ZZZ09999999999` |
| 2026-11-10 | 2026-11-10 | `-357,00` | CORE (`105`) | `TB-202611-771204` | `MNDT-TB-99012345` | `DE2800109999999998` |
| 2026-11-17 | 2026-11-17 | `-2.480,00` | B2B (`104`) | `NG-B2B-2026-11-09` | `B2B-MNDT-2025-00412` | `DE98ZZZ09999999999` |
