# CAMT.053 & MT940: Synthetic Bank Statement Examples

[![CAMT.053 & MT940 Prüfung](https://github.com/pmultkor/camt053-mt940-beispiele/actions/workflows/pruefen.yml/badge.svg)](https://github.com/pmultkor/camt053-mt940-beispiele/actions/workflows/pruefen.yml)

[Deutsch](README.md)

German banks are retiring MT940 in favour of ISO 20022 CAMT.053 (`camt.053.001.08`). Teams updating statement parsers, accounting imports or ERP connectors need test files that represent the exact same bookings in both formats.

This repository provides:
- six synthetic bank statement scenarios under `beispiele/<slug>/`, each paired as `camt053.xml` (`camt.053.001.08`) and `mt940.sta` with identical bookings, dates and balances;
- a German field mapping ([`FELDER.md`](FELDER.md)) between MT940 tags (`:20:`, `:25:`, `:28C:`, `:60F:`, `:61:`, `:86:` subfields, `:62F:`) and `camt.053.001.08` XPaths, including common migration pitfalls;
- an independent check script ([`werkzeuge/pruefen.py`](werkzeuge/pruefen.py)) that validates every CAMT.053 file against the ISO 20022 XSD and verifies balances and cross-format parity using exact `Decimal` arithmetic.

Schema versions and SHA-256 checksums are listed in [VERSIONEN.md](VERSIONEN.md).

All companies, IBANs, BICs, creditor IDs, amounts and references are made up. `DE89370400440532013000` is a widely used sample IBAN with a valid check digit: please do not send money to it. This repository contains no real bank statements.

## Scenarios

| Scenario | What it tests | Opening | Closing | Entries |
|---|---|---:|---:|---:|
| [01-standard-geschaeftskonto](beispiele/01-standard-geschaeftskonto/) | SEPA credit transfers, core direct debit, POS card payment, bank fee | `+12,450.00 EUR` | `+13,481.45 EUR` | 5 |
| [02-sollsaldo-und-vorzeichenwechsel](beispiele/02-sollsaldo-und-vorzeichenwechsel/) | Debit opening balance (`DBIT` / `D`), zero crossing, credit closing balance (`CRDT` / `C`) | `-1,250.40 EUR` | `+1,900.40 EUR` | 4 |
| [03-ruecklastschrift-und-storno](beispiele/03-ruecklastschrift-und-storno/) | Direct debit return (`AM04`) and reversals in both directions (`RvslInd=true` ↔ `RC` / `RD`) | `+5,000.00 EUR` | `+4,995.50 EUR` | 5 |
| [04-sepa-lastschrift-mit-mandat](beispiele/04-sepa-lastschrift-mit-mandat/) | SEPA Core and B2B direct debits with structured `EREF`, `MREF` and `CRED` | `+8,200.00 EUR` | `+4,173.00 EUR` | 3 |
| [05-umlaute-und-langer-verwendungszweck](beispiele/05-umlaute-und-langer-verwendungszweck/) | German umlauts `äöüß` (UTF-8 vs. SWIFT-x), purpose > 140 chars, foreign currency (`USD`) | `+6,400.00 EUR` | `+6,704.30 EUR` | 3 |
| [06-monatswechsel-folgesaldo](beispiele/06-monatswechsel-folgesaldo/) | Multi-statement file across month end, `CLBD` → `OPBD` carry-over, value date next month | `+4,100.00 EUR` | `+5,200.00 EUR` | 4 (2 statements) |

Each scenario directory contains `camt053.xml`, `mt940.sta` and a German `README.md`.

## Run the checks yourself

The ISO 20022 XSD (`camt.053.001.08.xsd`) is not committed to git. Download URL and SHA-256 verification commands are in [VERSIONEN.md](VERSIONEN.md). Then run from the repository root:

```sh
pip install lxml
python werkzeuge/pruefen.py camt.053.001.08.xsd
```

Requires Python 3.10 or newer and `lxml`. GitHub Actions runs the same check on every push, pull request and weekly.

Background on the format and migration: [CAMT.053 overview](https://auszugkonverter.com/en/bank-statement/camt-053/) and [MT940 to CAMT.053 migration](https://auszugkonverter.com/en/bank-statement/mt940-camt-053/).

## Not covered

- Not tax or accounting advice: ledger account mapping and VAT coding depend on the underlying transaction.
- No ISO 20022 XSD file is stored in this repository; CI downloads and SHA-256-verifies it on each run.
- No batch detail notifications (`camt.054`) or intraday reports (`camt.052`): examples cover booked end-of-day/monthly `camt.053.001.08` statements only.

## Related

- [German e-invoices: KoSIT validator error codes with examples](https://github.com/pmultkor/e-rechnung-fehlercodes)
- [German e-invoices: XRechnung and ZUGFeRD code lists explained](https://github.com/pmultkor/e-rechnung-codelisten)
- [CAMT.053 format guide](https://auszugkonverter.com/en/bank-statement/camt-053/)
- [Migrating from MT940 to CAMT.053](https://auszugkonverter.com/en/bank-statement/mt940-camt-053/)

## License

[MIT](LICENSE). Published by [Rechpost](https://rechpost.com/) ([Auszugkonverter](https://auszugkonverter.com/)).
