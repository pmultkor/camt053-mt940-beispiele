# 05: Umlaute, langer Verwendungszweck und Fremdwährungshinweis

Prüft drei typische Text- und Kodierungsunterschiede zwischen CAMT.053 und MT940:

1. **Umlaute und Sonderzeichen (`äöüßÄÖÜ`, `&`):** `camt053.xml` nutzt UTF-8 (`Bäckerei Müller & Söhne GmbH`, `Überprüfung Ölbrenner und Lüftungsanlage Straße 14`). Im strengen SWIFT-x-Zeichensatz von MT940 fehlen Umlaute und `&`; `mt940.sta` bildet daher die übliche Transliteration (`Baeckerei Mueller u. Soehne GmbH`, `Strasse 14`) ab. Manche deutsche Banken liefern in MT940 stattdessen ISO-8859-1-Bytes aus, was bei UTF-8-Parsern zu Zeichenfehlern führt.
2. **Verwendungszweck über 140 Zeichen:** In `camt053.xml` ist `<Ustrd>` nach XSD auf 140 Zeichen begrenzt (`Max140Text`), darf aber wiederholt werden (hier zwei `<Ustrd>`-Elemente mit zusammen 203 Zeichen). In `mt940.sta` bricht derselbe Text über die Subfelder `?20` bis `?27` (je maximal 27 Zeichen) mitten im Wort um und schöpft alle 6 SWIFT-Zeilen à 65 Zeichen von `:86:` aus.
3. **Fremdwährungshinweis:** Eine Kartenzahlung über `250,00 USD` zum Kurs `0,9240` (`231,00 EUR` Buchungsbetrag) steht in CAMT.053 strukturiert in `<AmtDtls><InstdAmt>` + `<CcyXchg>` und in MT940 als Textzusatz `OCMT/USD250,00/` in `:86:`.

Dateien: [`camt053.xml`](camt053.xml), [`mt940.sta`](mt940.sta).

## Salden

- **Konto:** `DE89370400440532013000` (EUR)
- **Anfangssaldo (`OPBD` / `:60F:`):** `6.400,00 EUR` (Haben, 01.11.2026)
- **Endsaldo (`CLBD` / `:62F:`):** `6.704,30 EUR` (Haben, 25.11.2026)

## Buchungen

| Buchungstag | Wertstellung | Betrag (EUR) | Besonderheit | Gegenpartei |
|---|---|---:|---|---|
| 2026-11-04 | 2026-11-04 | `+1.520,80` | Umlaute `äöüßÄÖÜ`, `&` (`&amp;`) | Bäckerei Müller & Söhne GmbH |
| 2026-11-11 | 2026-11-11 | `-985,50` | Verwendungszweck > 140 Zeichen (2× `<Ustrd>` vs. `?20`–`?27`) | Süddeutsche Baustoffe & Böden AG |
| 2026-11-19 | 2026-11-20 | `-231,00` | Fremdwährung `250,00 USD` @ `0,9240` (`AmtDtls` vs. `OCMT/`) | Cloud Hosting Example Inc |
