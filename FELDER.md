# Feldzuordnung: CAMT.053 (`camt.053.001.08`) ↔ MT940

Gegenüberstellung der wichtigsten Felder eines deutschen elektronischen Kontoauszugs nach ISO 20022 (`camt.053.001.08`, Anlage 3 zum DFÜ-Abkommen der Deutschen Kreditwirtschaft) und SWIFT MT940 (FinTS/EBICS). Alle XPaths beziehen sich auf `<Document><BkToCstmrStmt>`.

## Kopfangaben und Salden

| Bedeutung | MT940-Tag | CAMT.053 (`camt.053.001.08`) | Hinweise |
|---|---|---|---|
| Nachrichten- / Auftragsreferenz | `:20:` (max. 16 Zeichen) | `GrpHdr/MsgId` bzw. `Stmt/Id` (max. 35 Zeichen) | In MT940 oft fest `STARTUMS` oder eine kurze Auszugsreferenz. |
| Konto | `:25:` (max. 35 Zeichen) | `Stmt/Acct/Id/IBAN` | Ältere MT940-Exporte liefern `BLZ/Kontonummer` (z. B. `37040044/0532013000`), neuere direkt die IBAN. |
| Kontowährung | 3-stellig in `:60F:` / `:62F:` | `Stmt/Acct/Ccy` und Attribut `Ccy` an `Amt` | Nach ISO 4217 (z. B. `EUR`). |
| Auszugsnummer / Blattnummer | `:28C:` (`NNNNN/NNN`) | `Stmt/ElctrncSeqNb`, `Stmt/LglSeqNb`, `Stmt/StmtPgntn/PgNb` | In MT940 Trennung durch `/`; Blatt `001` bei einseitigen Auszügen. |
| Anfangssaldo (gebucht) | `:60F:` (erster Auszug) / `:60M:` (Zwischensaldo) | `Stmt/Bal[Tp/CdOrPrtry/Cd='OPBD']` (`Amt`, `CdtDbtInd`, `Dt/Dt`) | `C`/`D` in `:60F:` entspricht `CRDT`/`DBIT`. Zwischensalden (`:60M:`) entsprechen `ITBD`. |
| Endsaldo (gebucht) | `:62F:` (abschließend) / `:62M:` (Zwischensaldo) | `Stmt/Bal[Tp/CdOrPrtry/Cd='CLBD']` (`Amt`, `CdtDbtInd`, `Dt/Dt`) | Muss bei Folgeauszügen mit dem nächsten `OPBD` / `:60F:` übereinstimmen (siehe [Szenario 06](beispiele/06-monatswechsel-folgesaldo/)). |
| Valutensaldo (verfügbar) | `:64:` (optional) | `Stmt/Bal[Tp/CdOrPrtry/Cd='CLAV']` | Optionaler Saldo ohne noch nicht valutierte Posten. |
| Umsatzsummen | nicht standardisiert | `Stmt/TxsSummry` (`TtlNtries`, `TtlCdtNtries`, `TtlDbtNtries`) | Optionaler Prüfblock in CAMT.053. |

## Einzelbuchung (`:61:` und `:86:`)

Alle CAMT.053-Pfade in dieser Tabelle liegen unterhalb von `Stmt/Ntry` (bzw. `Stmt/Ntry/NtryDtls/TxDtls`).

| Bedeutung | MT940-Feld / Subfeld | CAMT.053 (`camt.053.001.08`) | Hinweise |
|---|---|---|---|
| Wertstellungsdatum (Valuta) | `:61:` Stellen 1–6 (`JJMMTT`) | `ValDt/Dt` (`JJJJ-MM-TT`) | Enthält in MT940 das zweistellige Jahr. |
| Buchungstag | `:61:` Stellen 7–10 (`MMTT`, optional) | `BookgDt/Dt` (`JJJJ-MM-TT`) | In MT940 ohne Jahr; beim Jahreswechsel gegen die Valuta auflösen. |
| Soll / Haben / Storno | `:61:` `C`, `D`, `RC`, `RD` | `CdtDbtInd` (`CRDT`/`DBIT`) + optional `RvslInd` (`true`) | Vorzeichenregeln siehe unten und [Szenario 03](beispiele/03-ruecklastschrift-und-storno/). |
| Betrag | `:61:` mit Dezimalkomma (`1234,56`) | `Amt` mit Dezimalpunkt (`1234.56`, Attribut `Ccy`) | Beide Formate übertragen Beträge positiv; das Vorzeichen folgt aus dem Kennzeichen. |
| SWIFT-Buchungsschlüssel | `:61:` `N` + 3 Zeichen (`NTRF`, `NDDT`, `NMSC`, `NCHG`) | `BkTxCd/Prtry/Cd` (Präfix vor erstem `+`) | In CAMT.053 durch den ISO-BTC (`BkTxCd/Domn`) abgelöst. |
| Bankreferenz | `:61:` nach `//` (max. 16 Zeichen) | `AcctSvcrRef` (max. 35 Zeichen) | Eindeutige Referenz des kontoführenden Instituts. |
| Geschäftsvorfallcode (GVC) | `:86:` erste 3 Ziffern (z. B. `166`, `105`, `109`) | `BkTxCd/Domn` (ISO-BTC) + optional `BkTxCd/Prtry/Cd` (`Issr=DK`) | Z. B. `NTRF+166+9101+000` mit `<Issr>DK</Issr>`. |
| Buchungstext | `:86:` Subfeld `?00` (max. 27 Zeichen) | `AddtlNtryInf` (max. 500 Zeichen) | Lesbarer Vorgangsname wie `SEPA-UEBERWEISUNG`. |
| Primanotennummer | `:86:` Subfeld `?10` (max. 10 Zeichen) | `BkTxCd/Prtry/Cd` (3. Segment) | Nur bei DK-proprietärem Code erhalten. |
| Verwendungszweck & SEPA-Tags | `:86:` Subfelder `?20`–`?29` (und `?60`–`?63`, je max. 27 Zeichen) | `NtryDtls/TxDtls/RmtInf/Ustrd` (je max. 140 Zeichen, wiederholbar) + eigene Referenzfelder | In MT940 stehen `EREF+`, `MREF+`, `CRED+`, `SVWZ+` gemischt im Text. |
| BIC / BLZ der Gegenpartei | `:86:` Subfeld `?30` (max. 27 Zeichen) | `RltdAgts/DbtrAgt/FinInstnId/BICFI` (Haben) bzw. `CdtrAgt/.../BICFI` (Soll) | In `camt.053.001.08` heißt das Element `BICFI`, nicht mehr `BIC`. |
| IBAN / Konto der Gegenpartei | `:86:` Subfeld `?31` (max. 27 Zeichen) | `RltdPties/DbtrAcct/Id/IBAN` (Haben) bzw. `CdtrAcct/Id/IBAN` (Soll) | Bei Entgelten oder Kartenzahlungen häufig leer. |
| Name der Gegenpartei | `:86:` Subfelder `?32`–`?33` (2 × 27 = 54 Zeichen) | `RltdPties/Dbtr/Pty/Nm` (Haben) bzw. `Cdtr/Pty/Nm` (Soll) (max. 140 Zeichen) | In `camt.053.001.08` liegt `Nm` unterhalb von `Pty`. |
| Textschlüsselergänzung | `:86:` Subfeld `?34` (3 Ziffern) | `BkTxCd/Prtry/Cd` (4. Segment) | Z. B. `000` Standard, `997` Rücklastschrift/Storno. |
| Fremdwährungsbetrag & Kurs | `:86:` Textzusatz `OCMT/<CCY><Betrag>/` | `AmtDtls/InstdAmt` (`Amt`, `CcyXchg/SrcCcy`, `TrgtCcy`, `XchgRate`) | Siehe [Szenario 05](beispiele/05-umlaute-und-langer-verwendungszweck/). |
| Rückgabegrund (R-Transaktion) | `:86:` Freitext oder Textschlüssel | `NtryDtls/TxDtls/RtrInf/Rsn/Cd` (z. B. `AM04`, `DUPL`, `MD01`) | Standardisierte ISO-20022-Return-Reason-Codes (siehe [Szenario 03](beispiele/03-ruecklastschrift-und-storno/)). |

## SEPA-Referenzen in `:86:` vs. CAMT.053

Deutsche Banken kodieren SEPA-Referenzen in MT940 als vierstellige Kürzel mit `+` in den Subfeldern `?20`–`?29`. In CAMT.053 stehen sie in eigenen XML-Elementen (siehe [Szenario 04](beispiele/04-sepa-lastschrift-mit-mandat/)):

| MT940-Kürzel | Bedeutung | CAMT.053 (`camt.053.001.08`, ab `NtryDtls/TxDtls`) |
|---|---|---|
| `EREF+` | Ende-zu-Ende-Referenz | `Refs/EndToEndId` |
| `MREF+` | SEPA-Mandatsreferenz | `Refs/MndtId` |
| `CRED+` | Gläubiger-Identifikationsnummer | `RltdPties/Cdtr/Pty/Id/PrvtId/Othr/Id` (`SchmeNm/Prtry` = `SEPA`) |
| `SVWZ+` | SEPA-Verwendungszweck | `RmtInf/Ustrd` |
| `KREF+` | Kundenreferenz | `Refs/PmtInfId` oder `Refs/InstrId` |
| `ABWA+` | Abweichender Auftraggeber | `RltdPties/UltmtDbtr/Pty/Nm` |
| `ABWE+` | Abweichender Empfänger | `RltdPties/UltmtCdtr/Pty/Nm` |
| `OAMT+` / `COAM+` | Ursprungsbetrag / Auslagen bei Rücklastschrift | `AmtDtls` / `Chrgs` |

## Häufige GVC-Codes ↔ ISO-BTC (`BkTxCd`)

| GVC | Vorgang (DK) | ISO Domain | ISO Family | ISO Sub-Family | Richtung |
|---|---|---|---|---|---|
| `166` | SEPA-Überweisung (Gutschrift) | `PMNT` | `RCDT` | `ESCT` | Haben (`CRDT`) |
| `116` | SEPA-Überweisung (Belastung) | `PMNT` | `ICDT` | `ESCT` | Soll (`DBIT`) |
| `105` | SEPA-Basislastschrift (CORE, Belastung) | `PMNT` | `RDDT` | `ESDD` | Soll (`DBIT`) |
| `104` | SEPA-Firmenlastschrift (B2B, Belastung) | `PMNT` | `RDDT` | `BBDD` | Soll (`DBIT`) |
| `171` | SEPA-Basislastschrift (Einreichung Gutschrift) | `PMNT` | `IDDT` | `ESDD` | Haben (`CRDT`) |
| `106` | SEPA-Kartenzahlung (POS / girocard) | `PMNT` | `CCRD` | `POSD` | Soll (`DBIT`) |
| `109` | SEPA-Rücklastschrift / Storno (CORE) | `PMNT` | `IDDT` / `RDDT` | `UPDD` / `RCDD` | Soll oder Haben (`RvslInd=true`) |
| `108` | SEPA-Rücklastschrift (B2B) | `PMNT` | `IDDT` / `RDDT` | `UPDD` / `RCDD` | Soll oder Haben (`RvslInd=true`) |
| `805` / `808` | Entgelte, Gebühren, Abschluss | `ACMT` | `MDOP` | `CHRG` | Soll (`DBIT`) |

## Typische Fallstricke bei der Abschaltung von MT940

### 1. Vorzeichen bei Stornos und Rücklastschriften (`DBIT`/`CRDT` + `RvslInd` vs. `D`/`C`/`RD`/`RC`)

Die häufigste Fehlerquelle bei der Umstellung:

| Buchungsart | MT940 (`:61:`) | CAMT.053 (`CdtDbtInd` + `RvslInd`) | Wirkung auf Kontostand |
|---|---|---|---|
| Gutschrift | `C` | `CRDT` (kein `RvslInd`) | `+ Betrag` |
| Belastung | `D` | `DBIT` (kein `RvslInd`) | `- Betrag` |
| Storno Soll (Belastung rückgängig) | `RD` | `CRDT` + `RvslInd=true` | `+ Betrag` |
| Storno Haben (Gutschrift rückgängig) | `RC` | `DBIT` + `RvslInd=true` | `- Betrag` |

Nach ISO 20022 gibt `CdtDbtInd` immer die **tatsächliche** Wirkung auf den Saldo an. Wer bei `RvslInd=true` das Vorzeichen noch einmal umkehrt, verletzt die Saldenprüfung. Umgekehrt darf ein MT940-Parser bei `RD` und `RC` nicht einfach das letzte Zeichen auswerten (`D` vs. `C`), weil `RD` positiv und `RC` negativ wirkt. Beispiel: [03-ruecklastschrift-und-storno](beispiele/03-ruecklastschrift-und-storno/).

### 2. Zeichensatz: UTF-8 vs. SWIFT-x (und ISO-8859-1)

- **CAMT.053** ist UTF-8-XML. Deutsche Umlaute (`äöüßÄÖÜ`) stehen direkt im Text; XML-Sonderzeichen wie `&` werden als `&amp;` maskiert.
- **MT940** erlaubt nach SWIFT-Spezifikation nur den SWIFT-x-Zeichensatz ohne Umlaute und ohne `&`. Banken transliterieren daher oft (`ä` → `ae`, `ß` → `ss`), andere FinTS-Exporte liefern stattdessen ISO-8859-1- oder CP1252-Bytes aus. Wer MT940-Dateien pauschal als UTF-8 liest, erhält kaputte Umlaute oder Dekodierfehler. Beispiel: [05-umlaute-und-langer-verwendungszweck](beispiele/05-umlaute-und-langer-verwendungszweck/).

### 3. Längenbegrenzungen und Wortumbrüche

- **MT940 `:86:`** ist auf **6 Zeilen à 65 Zeichen (390 Zeichen gesamt)** begrenzt; die Verwendungszweck-Subfelder `?20`–`?29` auf je **27 Zeichen**. Wörter und SEPA-Referenzen (`EREF+...`, `MREF+...`) brechen mitten im Zeichenstrom an der 27-Zeichen-Grenze um. Beim Zusammensetzen darf zwischen `?20` und `?21` kein pauschales Leerzeichen eingefügt werden, sonst werden Rechnungs- und Mandatsnummern zerlegt.
- **CAMT.053** trennt Referenzen (`EndToEndId`, `MndtId`) und Gegenpartei (`Nm`, `IBAN`, `BICFI`) sauber vom Verwendungszweck. `<Ustrd>` ist nach XSD auf 140 Zeichen (`Max140Text`) begrenzt, kann aber mehrfach vorkommen — Parser müssen alle `<Ustrd>`-Elemente einsammeln, nicht nur das erste.

### 4. GVC-Codes vs. ISO Bank Transaction Codes (`BkTxCd`)

Viele bestehende Buchhaltungsregeln schalten direkt auf dreistellige GVC-Nummern (`105`, `109`, `166`). In CAMT.053 ist das Element `<Prtry>` mit `<Issr>DK</Issr>` optional; verbindlich ist der dreistufige ISO-Code `<Domn>/<Fmly>/<SubFmlyCd>`. Neue Import-Routinen sollten primär auf ISO-BTC (und `RtrInf/Rsn/Cd` für Rücklastschriften) auswerten und `<Prtry>` höchstens als Rückfall nutzen.

### 5. SEPA-Mandatsdaten (`EREF`, `MREF`, `CRED`) in `camt.053.001.08`

In MT940 stehen `EREF+`, `MREF+` und `CRED+` nacheinander im Freitextfeld `:86:`. In `camt.053.001.08` liegen sie an drei verschiedenen Stellen:
- `EndToEndId` und `MndtId` unter `NtryDtls/TxDtls/Refs`;
- die Gläubiger-ID (`CRED`) dagegen **nicht** unter `Refs` (anders als `CdtrSchmeId` in `pain.008`), sondern unter `RltdPties/Cdtr/Pty/Id/PrvtId/Othr/Id` mit `<SchmeNm><Prtry>SEPA</Prtry></SchmeNm>`.

### 6. Buchungstag über Monats- und Jahreswechsel in MT940 `:61:`

In MT940 trägt nur die Valuta das Jahr (`JJMMTT`), der Buchungstag lediglich `MMTT`. Bei Buchungen Ende Dezember mit Valuta Anfang Januar (oder umgekehrt) gehört der Buchungstag zu einem anderen Kalenderjahr als die Valuta. In CAMT.053 tragen sowohl `BookgDt/Dt` als auch `ValDt/Dt` immer ein vollständiges ISO-Datum (`JJJJ-MM-TT`). Siehe [06-monatswechsel-folgesaldo](beispiele/06-monatswechsel-folgesaldo/).

### 7. Unterschiede zwischen `camt.053.001.02` und `camt.053.001.08`

Seit November 2025 stellen deutsche Banken schrittweise von `camt.053.001.02` auf `camt.053.001.08` um. Bestehende XML-Parser scheitern dabei häufig an drei strukturellen Änderungen im Schema:
- Buchungsstatus: `<Sts>BOOK</Sts>` (v02) → `<Sts><Cd>BOOK</Cd></Sts>` (v08);
- Gegenpartei: `<Dbtr><Nm>...</Nm></Dbtr>` (v02) → `<Dbtr><Pty><Nm>...</Nm></Pty></Dbtr>` (v08);
- BIC: `<FinInstnId><BIC>...</BIC></FinInstnId>` (v02) → `<FinInstnId><BICFI>...</BICFI></FinInstnId>` (v08).

---

Hintergrund zur MT940-Abschaltung und zur Umstellung auf CAMT.053: [MT940 und CAMT.053 im Vergleich](https://auszugkonverter.com/kontoauszug/mt940-camt-053/) und [CAMT.053 erklärt](https://auszugkonverter.com/kontoauszug/camt-053/).
