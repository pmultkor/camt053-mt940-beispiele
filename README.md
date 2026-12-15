# CAMT.053 & MT940: Synthetische Beispiel-Kontoauszüge

[![CAMT.053 & MT940 Prüfung](https://github.com/pmultkor/camt053-mt940-beispiele/actions/workflows/pruefen.yml/badge.svg)](https://github.com/pmultkor/camt053-mt940-beispiele/actions/workflows/pruefen.yml)

[English](README.en.md)

Deutsche Banken stellen elektronische Kontoauszüge von MT940 auf ISO 20022 CAMT.053 (`camt.053.001.08`) um. Wer Parser, Buchhaltungs-Importe oder ERP-Schnittstellen anpasst, braucht Testdateien, die beide Formate mit exakt denselben Buchungen abbilden.

Dieses Repository enthält:
- sechs synthetische Kontoauszugs-Szenarien jeweils paarweise als `camt053.xml` (`camt.053.001.08`) und `mt940.sta` mit identischen Buchungen, Daten und Salden;
- eine [Feldzuordnung CAMT.053 ↔ MT940](FELDER.md) auf Deutsch mit den häufigsten Fallstricken der Umstellung;
- ein unabhängiges Prüfskript ([`werkzeuge/pruefen.py`](werkzeuge/pruefen.py)), das jede CAMT.053-Datei gegen das ISO-20022-XSD validiert sowie Salden und Formatparität mit `Decimal` prüft.

Die verwendeten Schemaversionen und Prüfsummen stehen in [VERSIONEN.md](VERSIONEN.md).

Alle Firmen, IBANs, BICs, Gläubiger-IDs, Beträge und Verwendungszwecke sind erfunden. `DE89370400440532013000` ist eine verbreitete Muster-IBAN mit gültiger Prüfziffer: bitte nichts überweisen. Echte Kontoauszüge enthält dieses Repository nicht.

## Die Szenarien

| Szenario | Was geprüft wird | Anfangssaldo | Endsaldo | Buchungen |
|---|---|---:|---:|---:|
| [01-standard-geschaeftskonto](beispiele/01-standard-geschaeftskonto/) | SEPA-Überweisung (Haben/Soll), Basislastschrift, Kartenzahlung, Bankentgelt | `+12.450,00 EUR` | `+13.481,45 EUR` | 5 |
| [02-sollsaldo-und-vorzeichenwechsel](beispiele/02-sollsaldo-und-vorzeichenwechsel/) | Sollsaldo (`DBIT` / `D`), Nulldurchgang und Wechsel in Habensaldo (`CRDT` / `C`) | `-1.250,40 EUR` | `+1.900,40 EUR` | 4 |
| [03-ruecklastschrift-und-storno](beispiele/03-ruecklastschrift-und-storno/) | Rücklastschrift (`AM04`) und Storno in beiden Richtungen (`RvslInd=true` ↔ `RC` / `RD`) | `+5.000,00 EUR` | `+4.995,50 EUR` | 5 |
| [04-sepa-lastschrift-mit-mandat](beispiele/04-sepa-lastschrift-mit-mandat/) | SEPA-Basis- und Firmenlastschrift (`CORE`/`B2B`) mit `EREF`, `MREF` und `CRED` | `+8.200,00 EUR` | `+4.173,00 EUR` | 3 |
| [05-umlaute-und-langer-verwendungszweck](beispiele/05-umlaute-und-langer-verwendungszweck/) | Umlaute `äöüß` (UTF-8 vs. SWIFT-x), Verwendungszweck > 140 Zeichen, Fremdwährung (`USD`) | `+6.400,00 EUR` | `+6.704,30 EUR` | 3 |
| [06-monatswechsel-folgesaldo](beispiele/06-monatswechsel-folgesaldo/) | Zwei Folgeauszüge in einer Datei, Saldenübertrag `CLBD` → `OPBD`, Valuta über Monatsende | `+4.100,00 EUR` | `+5.200,00 EUR` | 4 (2 Auszüge) |

Jeder Ordner enthält `camt053.xml`, `mt940.sta` und eine `README.md` mit Salden- und Buchungstabelle.

## Feldzuordnung

[`FELDER.md`](FELDER.md) ordnet die MT940-Tags (`:20:`, `:25:`, `:28C:`, `:60F:`, `:61:`, `:86:` mit `?00` bis `?34`, `:62F:`) den Elementen von `camt.053.001.08` zu und fasst typische Fehler bei der Umstellung zusammen (Zeichensatz, 27-/140-Zeichen-Grenzen, GVC vs. ISO-BTC, Storno-Vorzeichen, `camt.053.001.02` vs. `.08`).

## Selbst prüfen

Das ISO-20022-Schema `camt.053.001.08.xsd` ist nicht eingecheckt; Download-URL und SHA-256 stehen in [VERSIONEN.md](VERSIONEN.md). Danach im Wurzelverzeichnis dieses Repositorys:

```sh
pip install lxml
python werkzeuge/pruefen.py camt.053.001.08.xsd
```

Das Skript benötigt Python 3.10 oder neuer und `lxml`. Es prüft bei jedem Commit, jedem Pull Request und wöchentlich per GitHub Actions:
- XSD-Validität aller `camt053.xml`-Dateien gegen `camt.053.001.08.xsd`;
- gültige IBAN-Prüfziffern und identische Kontodaten;
- exakte Saldenrechnung (`Anfangssaldo + Buchungen == Endsaldo`) in beiden Formaten;
- identische Buchungsanzahl, Buchungs- und Wertstellungsdaten, Vorzeichen und Storno-Kennzeichen zwischen CAMT.053 und MT940 sowie lückenlosen Saldenübertrag bei Folgeauszügen.

Mehr zum Format und zur Umstellung von Kontoauszügen: [CAMT.053 erklärt](https://auszugkonverter.com/kontoauszug/camt-053/) und [MT940-Abschaltung und Umstellung auf CAMT.053](https://auszugkonverter.com/kontoauszug/mt940-camt-053/).

## Was hier nicht steht

- Keine steuerliche oder buchhalterische Beratung: Kontierung, Steuerschlüssel und DATEV-Zuordnung hängen vom jeweiligen Geschäftsfall ab.
- Kein ISO-20022-XSD im Repository: Das Schema wird beim Prüfen extern geladen und über seine SHA-256-Prüfsumme verifiziert.
- Keine Sammlerauflösungen (`camt.054`) und keine untertägigen Vormerkposten (`camt.052`): Die Beispiele decken Tages- und Monatsauszüge in `camt.053.001.08` ab.

## Verwandt

- [E-Rechnung: Fehlercodes des KoSIT-Validators mit Beispielen](https://github.com/pmultkor/e-rechnung-fehlercodes)
- [E-Rechnung: Codelisten für XRechnung und ZUGFeRD auf Deutsch](https://github.com/pmultkor/e-rechnung-codelisten)
- [CAMT.053 im Überblick](https://auszugkonverter.com/kontoauszug/camt-053/)
- [Umstellung von MT940 auf CAMT.053](https://auszugkonverter.com/kontoauszug/mt940-camt-053/)

## Mitmachen

Fehler in einer Beispieldatei oder ein fehlender Sonderfall aus der Praxis? Bitte ein Issue anlegen. Echte Kontoauszüge oder personenbezogene Kontodaten bitte nicht hochladen.

## Lizenz

[MIT](LICENSE). Herausgegeben von [Rechpost](https://rechpost.com/) ([Auszugkonverter](https://auszugkonverter.com/)).
