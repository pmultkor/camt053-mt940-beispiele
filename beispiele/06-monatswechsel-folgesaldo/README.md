# 06: Monatswechsel und Folgesaldo

Mehrere Auszüge in einer Datei über den Monatswechsel November/Dezember 2026: zwei `<Stmt>`-Blöcke in `camt053.xml` und zwei mit `-` getrennte Nachrichten in `mt940.sta`.

Prüft zwei in der Praxis häufige Fehlerquellen:

1. **Lückenloser Saldenübertrag:** Der Endsaldo (`CLBD` / `:62F:`) von Auszug `2026-011` (`5.429,60 EUR`, 30.11.2026) ist identisch mit dem Anfangssaldo (`OPBD` / `:60F:`) des Folgeauszugs `2026-012`.
2. **Buchungstag und Wertstellung über den Monatswechsel:** Die zweite Buchung im November hat den Buchungstag `2026-11-30`, aber die Wertstellung `2026-12-01` (`:61:2612011130D...`). Parser, die in MT940 nur die ersten sechs Ziffern (Valuta) lesen, ordnen diese Buchung dem falschen Monat zu.

Dateien: [`camt053.xml`](camt053.xml), [`mt940.sta`](mt940.sta).

## Auszug 1 (`2026-011` / `:28C:00011/001`)

- **Anfangssaldo (`OPBD` / `:60F:`):** `4.100,00 EUR` (Haben, 01.11.2026)
- **Endsaldo (`CLBD` / `:62F:`):** `5.429,60 EUR` (Haben, 30.11.2026)

| Buchungstag | Wertstellung | Betrag (EUR) | Vorgang | Gegenpartei |
|---|---|---:|---|---|
| 2026-11-27 | 2026-11-27 | `+1.850,00` | SEPA-Überweisung | Beispielbau GmbH |
| 2026-11-30 | 2026-12-01 | `-520,40` | SEPA-Überweisung | Nordlicht Grosshandel AG |

## Auszug 2 (`2026-012` / `:28C:00012/001`)

- **Anfangssaldo (`OPBD` / `:60F:`):** `5.429,60 EUR` (Haben, 30.11.2026 — Übertrag aus Auszug 1)
- **Endsaldo (`CLBD` / `:62F:`):** `5.200,00 EUR` (Haben, 03.12.2026)

| Buchungstag | Wertstellung | Betrag (EUR) | Vorgang | Gegenpartei |
|---|---|---:|---|---|
| 2026-12-01 | 2026-12-01 | `-1.190,00` | SEPA-Basislastschrift | Muster Gewerbepark GmbH |
| 2026-12-03 | 2026-12-03 | `+960,40` | SEPA-Überweisung | Kundenservice Mitte KG |
