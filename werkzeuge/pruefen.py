"""Prüft alle CAMT.053- und MT940-Beispielpaare unter beispiele/.

Prüfungen je Szenario:
1. XML-Schema-Validierung von camt053.xml gegen camt.053.001.08.xsd (ISO 20022).
2. Unabhängiges Parsen von camt053.xml und mt940.sta mit exakter Decimal-Arithmetik:
   - gültige IBAN-Prüfziffer (ISO 13616) und identische Kontodaten (IBAN, Währung);
   - Anfangssaldo + Summe(Buchungen) == Endsaldo in beiden Formaten;
   - identische Anzahl Auszüge, Buchungszahl, Buchungsdaten, Wertstellungsdaten,
     vorzeichenbehaftete Beträge und Storno-Kennzeichen (RvslInd vs. RC/RD);
   - bei mehreren Auszügen in einer Datei: exakter Saldenübertrag (CLBD -> OPBD).

Aufruf aus dem Wurzelverzeichnis des Repositorys:
    python werkzeuge/pruefen.py camt.053.001.08.xsd
"""

from __future__ import annotations

import itertools
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
CAMT_NS = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
NS = {"c": CAMT_NS}

IBAN_RE = re.compile(r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$")
TAG_RE = re.compile(r"^:(\d{2}[A-Z]?):(.*)$")
BALANCE_RE = re.compile(r"^([CD])(\d{6})([A-Z]{3})(\d+,\d{0,2})$")
LINE61_RE = re.compile(
    r"^(\d{6})(\d{4})?(R?[CD])([A-Z])?(\d+,\d{0,2})([A-Z][A-Z0-9]{3})(.*)$"
)
SUBFIELD31_RE = re.compile(r"\?31([^?]+)")


@dataclass(frozen=True)
class EntryData:
    booking_date: date
    value_date: date
    amount: Decimal
    currency: str
    is_reversal: bool


@dataclass(frozen=True)
class StatementData:
    iban: str
    currency: str
    opening_date: date
    opening_balance: Decimal
    closing_date: date
    closing_balance: Decimal
    entries: list[EntryData]
    counterparty_ibans: list[str] = field(default_factory=list)


def is_valid_iban(iban: str) -> bool:
    if not IBAN_RE.match(iban):
        return False
    if iban.startswith("DE") and (len(iban) != 22 or not iban[4:].isdigit()):
        return False
    rearranged = iban[4:] + iban[:4]
    digits = "".join(str(ord(ch) - 55) if ch.isalpha() else ch for ch in rearranged)
    return int(digits) % 97 == 1


def parse_iso_date(text: str) -> date:
    return date.fromisoformat(text.strip()[:10])


def parse_mt940_yymmdd(text: str) -> date:
    return date(2000 + int(text[0:2]), int(text[2:4]), int(text[4:6]))


def resolve_entry_date(val_date: date, mmdd: str) -> date:
    month = int(mmdd[:2])
    day = int(mmdd[2:])
    candidates: list[date] = []
    for year in (val_date.year - 1, val_date.year, val_date.year + 1):
        try:
            candidates.append(date(year, month, day))
        except ValueError:
            continue
    if not candidates:
        raise ValueError(f"Ungültiges MT940-Buchungsdatum MMDD: {mmdd}")
    return min(candidates, key=lambda d: abs((d - val_date).days))


def parse_mt940_amount(text: str) -> Decimal:
    return Decimal(text.replace(",", "."))


def _require_text(el: etree._Element, xpath: str) -> str:
    node = el.find(xpath, NS)
    if node is None or not (node.text and node.text.strip()):
        raise ValueError(f"Fehlendes CAMT.053-Element: {xpath}")
    return node.text.strip()


def _signed_camt_amount(amount_text: str, cdt_dbt: str) -> Decimal:
    amt = Decimal(amount_text)
    if cdt_dbt == "CRDT":
        return amt
    if cdt_dbt == "DBIT":
        return -amt
    raise ValueError(f"Ungültiger CdtDbtInd: {cdt_dbt}")


def parse_camt053(path: Path) -> list[StatementData]:
    doc = etree.parse(str(path))
    root = doc.getroot()
    if root.tag != f"{{{CAMT_NS}}}Document":
        raise ValueError(f"Unerwartetes Wurzelelement: {root.tag}")

    statements: list[StatementData] = []
    for stmt in root.findall("c:BkToCstmrStmt/c:Stmt", NS):
        iban = _require_text(stmt, "c:Acct/c:Id/c:IBAN")
        currency = _require_text(stmt, "c:Acct/c:Ccy")

        opening: tuple[date, Decimal] | None = None
        closing: tuple[date, Decimal] | None = None
        for bal in stmt.findall("c:Bal", NS):
            code = _require_text(bal, "c:Tp/c:CdOrPrtry/c:Cd")
            amt_el = bal.find("c:Amt", NS)
            if amt_el is None or not amt_el.text:
                raise ValueError("Saldo ohne Amt-Element")
            bal_ccy = amt_el.get("Ccy", "")
            if bal_ccy != currency:
                raise ValueError(f"Saldo-Währung {bal_ccy} != Kontowährung {currency}")
            cdt_dbt = _require_text(bal, "c:CdtDbtInd")
            bal_amount = _signed_camt_amount(amt_el.text.strip(), cdt_dbt)
            dt_node = bal.find("c:Dt/c:Dt", NS)
            if dt_node is None:
                dt_node = bal.find("c:Dt/c:DtTm", NS)
            if dt_node is None or not dt_node.text:
                raise ValueError("Saldo ohne Datum")
            bal_date = parse_iso_date(dt_node.text)
            if code in ("OPBD", "PRCD") and opening is None:
                opening = (bal_date, bal_amount)
            elif code == "CLBD" and closing is None:
                closing = (bal_date, bal_amount)

        if opening is None or closing is None:
            raise ValueError("Anfangs- (OPBD) oder Endsaldo (CLBD) fehlt")

        entries: list[EntryData] = []
        counterparty_ibans: list[str] = []
        for ntry in stmt.findall("c:Ntry", NS):
            amt_el = ntry.find("c:Amt", NS)
            if amt_el is None or not amt_el.text:
                raise ValueError("Buchung ohne Amt-Element")
            ntry_ccy = amt_el.get("Ccy", "")
            if ntry_ccy != currency:
                raise ValueError(
                    f"Buchungswährung {ntry_ccy} != Kontowährung {currency}"
                )
            cdt_dbt = _require_text(ntry, "c:CdtDbtInd")
            # Nach ISO 20022 bestimmt CdtDbtInd immer die wirksame Richtung, auch bei RvslInd=true.
            signed_amt = _signed_camt_amount(amt_el.text.strip(), cdt_dbt)
            rvsl_node = ntry.find("c:RvslInd", NS)
            is_reversal = (
                rvsl_node is not None
                and (rvsl_node.text or "").strip().lower() == "true"
            )
            bookg_node = ntry.find("c:BookgDt/c:Dt", NS)
            if bookg_node is None:
                bookg_node = ntry.find("c:BookgDt/c:DtTm", NS)
            val_node = ntry.find("c:ValDt/c:Dt", NS)
            if val_node is None:
                val_node = ntry.find("c:ValDt/c:DtTm", NS)
            if bookg_node is None or not bookg_node.text:
                raise ValueError("Buchung ohne BookgDt")
            if val_node is None or not val_node.text:
                raise ValueError("Buchung ohne ValDt")

            entries.append(
                EntryData(
                    booking_date=parse_iso_date(bookg_node.text),
                    value_date=parse_iso_date(val_node.text),
                    amount=signed_amt,
                    currency=ntry_ccy,
                    is_reversal=is_reversal,
                )
            )
            for cp_xpath in (
                "c:NtryDtls/c:TxDtls/c:RltdPties/c:DbtrAcct/c:Id/c:IBAN",
                "c:NtryDtls/c:TxDtls/c:RltdPties/c:CdtrAcct/c:Id/c:IBAN",
            ):
                for cp_node in ntry.findall(cp_xpath, NS):
                    if cp_node.text and cp_node.text.strip():
                        counterparty_ibans.append(cp_node.text.strip())

        txs_summary = stmt.find("c:TxsSummry", NS)
        if txs_summary is not None:
            _check_txs_summary(txs_summary, entries)

        statements.append(
            StatementData(
                iban=iban,
                currency=currency,
                opening_date=opening[0],
                opening_balance=opening[1],
                closing_date=closing[0],
                closing_balance=closing[1],
                entries=entries,
                counterparty_ibans=counterparty_ibans,
            )
        )

    if not statements:
        raise ValueError("Keine Stmt-Elemente in camt053.xml gefunden")
    return statements


def _check_txs_summary(txs_summary: etree._Element, entries: list[EntryData]) -> None:
    ttl = txs_summary.find("c:TtlNtries", NS)
    if ttl is not None:
        nb = ttl.find("c:NbOfNtries", NS)
        if nb is not None and nb.text and int(nb.text.strip()) != len(entries):
            raise ValueError(
                f"TxsSummry/TtlNtries/NbOfNtries={nb.text} != {len(entries)}"
            )
        total_sum = ttl.find("c:Sum", NS)
        expected_abs = sum((abs(e.amount) for e in entries), Decimal(0))
        if (
            total_sum is not None
            and total_sum.text
            and Decimal(total_sum.text) != expected_abs
        ):
            raise ValueError(
                f"TxsSummry/TtlNtries/Sum={total_sum.text} != {expected_abs}"
            )

    cdt = txs_summary.find("c:TtlCdtNtries", NS)
    if cdt is not None:
        cdt_entries = [e for e in entries if e.amount >= 0]
        nb = cdt.find("c:NbOfNtries", NS)
        if nb is not None and nb.text and int(nb.text.strip()) != len(cdt_entries):
            raise ValueError("TxsSummry/TtlCdtNtries/NbOfNtries stimmt nicht")
        s = cdt.find("c:Sum", NS)
        expected_cdt = sum((e.amount for e in cdt_entries), Decimal(0))
        if s is not None and s.text and Decimal(s.text) != expected_cdt:
            raise ValueError("TxsSummry/TtlCdtNtries/Sum stimmt nicht")

    dbt = txs_summary.find("c:TtlDbtNtries", NS)
    if dbt is not None:
        dbt_entries = [e for e in entries if e.amount < 0]
        nb = dbt.find("c:NbOfNtries", NS)
        if nb is not None and nb.text and int(nb.text.strip()) != len(dbt_entries):
            raise ValueError("TxsSummry/TtlDbtNtries/NbOfNtries stimmt nicht")
        s = dbt.find("c:Sum", NS)
        expected_dbt = sum((abs(e.amount) for e in dbt_entries), Decimal(0))
        if s is not None and s.text and Decimal(s.text) != expected_dbt:
            raise ValueError("TxsSummry/TtlDbtNtries/Sum stimmt nicht")


def parse_mt940(path: Path) -> list[StatementData]:
    raw_lines = path.read_text(encoding="utf-8").splitlines()
    blocks: list[list[tuple[str, list[str]]]] = []
    current: list[tuple[str, list[str]]] = []

    for line in raw_lines:
        if line.strip() == "-":
            if current:
                blocks.append(current)
                current = []
            continue
        if not line.strip() and not current:
            continue
        match = TAG_RE.match(line)
        if match:
            tag, value = match.group(1), match.group(2)
            if tag == "20" and current:
                blocks.append(current)
                current = []
            current.append((tag, [value]))
        elif current:
            current[-1][1].append(line)
        else:
            raise ValueError(f"Unerwartete Zeile vor erstem MT940-Tag: {line!r}")

    if current:
        blocks.append(current)
    if not blocks:
        raise ValueError("Keine MT940-Auszüge gefunden")

    statements: list[StatementData] = []
    for block in blocks:
        iban: str | None = None
        currency: str | None = None
        opening: tuple[date, Decimal] | None = None
        closing: tuple[date, Decimal] | None = None
        entries: list[EntryData] = []
        counterparty_ibans: list[str] = []

        for tag, lines in block:
            if tag == "25":
                iban = lines[0].strip()
            elif tag in ("60F", "60M"):
                bal_date, bal_ccy, bal_amount = _parse_mt940_balance(lines[0].strip())
                currency = currency or bal_ccy
                if bal_ccy != currency:
                    raise ValueError(
                        f"MT940-Währungswechsel im Auszug: {bal_ccy} != {currency}"
                    )
                opening = (bal_date, bal_amount)
            elif tag in ("62F", "62M"):
                bal_date, bal_ccy, bal_amount = _parse_mt940_balance(lines[0].strip())
                if currency and bal_ccy != currency:
                    raise ValueError(f"MT940-Endsaldo-Währung {bal_ccy} != {currency}")
                closing = (bal_date, bal_amount)
            elif tag == "61":
                if currency is None:
                    raise ValueError(":61: vor :60F: gefunden")
                entries.append(_parse_mt940_line61(lines[0].strip(), currency))
            elif tag == "86":
                if len(lines) > 6:
                    raise ValueError(f":86: hat {len(lines)} Zeilen (SWIFT-Limit: 6)")
                for part in lines:
                    if len(part) > 65:
                        raise ValueError(
                            f":86:-Zeile hat {len(part)} Zeichen (SWIFT-Limit: 65): {part!r}"
                        )
                joined = "".join(lines)
                _check_dk_subfields(joined)
                match31 = SUBFIELD31_RE.search(joined)
                if match31:
                    candidate = match31.group(1).strip()
                    if IBAN_RE.match(candidate):
                        counterparty_ibans.append(candidate)

        if iban is None or currency is None or opening is None or closing is None:
            raise ValueError(
                "MT940-Auszug unvollständig (:25:, :60F: oder :62F: fehlt)"
            )

        statements.append(
            StatementData(
                iban=iban,
                currency=currency,
                opening_date=opening[0],
                opening_balance=opening[1],
                closing_date=closing[0],
                closing_balance=closing[1],
                entries=entries,
                counterparty_ibans=counterparty_ibans,
            )
        )
    return statements


def _check_dk_subfields(payload: str) -> None:
    parts = re.split(r"\?(\d{2})", payload)
    gvc = parts[0]
    if len(gvc) != 3 or not gvc.isdigit():
        raise ValueError(f"Ungültiger GVC in :86:: {gvc!r}")
    for idx in range(1, len(parts), 2):
        code, val = parts[idx], parts[idx + 1]
        limit = 10 if code == "10" else (3 if code == "34" else 27)
        if len(val) > limit:
            raise ValueError(
                f":86:?{code} überschreitet DK-Limit ({len(val)} > {limit})"
            )


def _parse_mt940_balance(value: str) -> tuple[date, str, Decimal]:
    match = BALANCE_RE.match(value)
    if not match:
        raise ValueError(f"Ungültiges MT940-Saldofeld: {value!r}")
    mark, yymmdd, ccy, amt_text = match.groups()
    amt = parse_mt940_amount(amt_text)
    signed = amt if mark == "C" else -amt
    return parse_mt940_yymmdd(yymmdd), ccy, signed


def _parse_mt940_line61(value: str, currency: str) -> EntryData:
    match = LINE61_RE.match(value)
    if not match:
        raise ValueError(f"Ungültiges MT940-Feld :61:: {value!r}")
    val_yymmdd, entry_mmdd, mark, _funds_code, amt_text, _tx_type, _rest = (
        match.groups()
    )
    val_date = parse_mt940_yymmdd(val_yymmdd)
    booking_date = resolve_entry_date(val_date, entry_mmdd) if entry_mmdd else val_date
    amt = parse_mt940_amount(amt_text)
    if mark in ("C", "RD"):
        signed = amt
    elif mark in ("D", "RC"):
        signed = -amt
    else:
        raise ValueError(f"Ungültiges Soll/Haben-Kennzeichen in :61:: {mark!r}")
    return EntryData(
        booking_date=booking_date,
        value_date=val_date,
        amount=signed,
        currency=currency,
        is_reversal=mark in ("RC", "RD"),
    )


def verify_scenario(folder: Path, schema: etree.XMLSchema) -> tuple[bool, str]:
    camt_path = folder / "camt053.xml"
    mt940_path = folder / "mt940.sta"
    errors: list[str] = []

    if not camt_path.exists():
        return False, "camt053.xml fehlt"
    if not mt940_path.exists():
        return False, "mt940.sta fehlt"

    xml_doc = etree.parse(str(camt_path))
    if not schema.validate(xml_doc):
        first_err = schema.error_log.last_error
        return False, f"XSD-Fehler: {first_err}"

    try:
        camt_stmts = parse_camt053(camt_path)
    except (ValueError, InvalidOperation, etree.XMLSyntaxError) as exc:
        return False, f"CAMT.053-Parsefehler: {exc}"

    try:
        mt940_stmts = parse_mt940(mt940_path)
    except (ValueError, InvalidOperation) as exc:
        return False, f"MT940-Parsefehler: {exc}"

    if len(camt_stmts) != len(mt940_stmts):
        errors.append(
            f"Auszugsanzahl abweichend: CAMT={len(camt_stmts)}, MT940={len(mt940_stmts)}"
        )
        return False, "; ".join(errors)

    total_entries = 0
    for idx, (c_stmt, m_stmt) in enumerate(zip(camt_stmts, mt940_stmts), start=1):
        prefix = f"Auszug {idx}" if len(camt_stmts) > 1 else "Auszug"
        if not is_valid_iban(c_stmt.iban):
            errors.append(f"{prefix}: ungültige CAMT-IBAN {c_stmt.iban}")
        if not is_valid_iban(m_stmt.iban):
            errors.append(f"{prefix}: ungültige MT940-IBAN {m_stmt.iban}")
        if c_stmt.iban != m_stmt.iban:
            errors.append(
                f"{prefix}: IBAN abweichend ({c_stmt.iban} vs. {m_stmt.iban})"
            )
        for cp_iban in c_stmt.counterparty_ibans + m_stmt.counterparty_ibans:
            if not is_valid_iban(cp_iban):
                errors.append(f"{prefix}: ungültige Gegenkonto-IBAN {cp_iban}")

        if c_stmt.currency != m_stmt.currency:
            errors.append(
                f"{prefix}: Währung abweichend ({c_stmt.currency} vs. {m_stmt.currency})"
            )
        if c_stmt.opening_balance != m_stmt.opening_balance:
            errors.append(
                f"{prefix}: Anfangssaldo abweichend "
                f"({c_stmt.opening_balance} vs. {m_stmt.opening_balance})"
            )
        if c_stmt.opening_date != m_stmt.opening_date:
            errors.append(
                f"{prefix}: Anfangssaldodatum abweichend "
                f"({c_stmt.opening_date} vs. {m_stmt.opening_date})"
            )
        if c_stmt.closing_balance != m_stmt.closing_balance:
            errors.append(
                f"{prefix}: Endsaldo abweichend "
                f"({c_stmt.closing_balance} vs. {m_stmt.closing_balance})"
            )
        if c_stmt.closing_date != m_stmt.closing_date:
            errors.append(
                f"{prefix}: Endsaldodatum abweichend "
                f"({c_stmt.closing_date} vs. {m_stmt.closing_date})"
            )

        c_calc = c_stmt.opening_balance + sum(
            (e.amount for e in c_stmt.entries), Decimal(0)
        )
        if c_calc != c_stmt.closing_balance:
            errors.append(
                f"{prefix}: CAMT-Saldenprüfung fehlgeschlagen "
                f"({c_stmt.opening_balance} + Buchungen = {c_calc} != {c_stmt.closing_balance})"
            )
        m_calc = m_stmt.opening_balance + sum(
            (e.amount for e in m_stmt.entries), Decimal(0)
        )
        if m_calc != m_stmt.closing_balance:
            errors.append(
                f"{prefix}: MT940-Saldenprüfung fehlgeschlagen "
                f"({m_stmt.opening_balance} + Buchungen = {m_calc} != {m_stmt.closing_balance})"
            )

        if len(c_stmt.entries) != len(m_stmt.entries):
            errors.append(
                f"{prefix}: Buchungszahl abweichend "
                f"(CAMT={len(c_stmt.entries)}, MT940={len(m_stmt.entries)})"
            )
            continue

        total_entries += len(c_stmt.entries)
        for pos, (c_entry, m_entry) in enumerate(
            zip(c_stmt.entries, m_stmt.entries), start=1
        ):
            if c_entry.booking_date != m_entry.booking_date:
                errors.append(
                    f"{prefix} Buchung {pos}: Buchungstag abweichend "
                    f"({c_entry.booking_date} vs. {m_entry.booking_date})"
                )
            if c_entry.value_date != m_entry.value_date:
                errors.append(
                    f"{prefix} Buchung {pos}: Wertstellung abweichend "
                    f"({c_entry.value_date} vs. {m_entry.value_date})"
                )
            if c_entry.amount != m_entry.amount:
                errors.append(
                    f"{prefix} Buchung {pos}: Betrag abweichend "
                    f"({c_entry.amount} vs. {m_entry.amount})"
                )
            if c_entry.is_reversal != m_entry.is_reversal:
                errors.append(
                    f"{prefix} Buchung {pos}: Storno-Kennzeichen abweichend "
                    f"(RvslInd={c_entry.is_reversal} vs. MT940={m_entry.is_reversal})"
                )

    for prev, nxt in itertools.pairwise(camt_stmts):
        if prev.iban != nxt.iban or prev.currency != nxt.currency:
            errors.append("Folgeauszug gehört zu anderem Konto oder anderer Währung")
        if prev.closing_balance != nxt.opening_balance:
            errors.append(
                f"Saldenübertrag gebrochen: CLBD={prev.closing_balance} != OPBD={nxt.opening_balance}"
            )

    if errors:
        return False, "; ".join(errors)

    stmt_label = "Auszug" if len(camt_stmts) == 1 else "Auszüge"
    summary = (
        f"XSD gültig, {len(camt_stmts)} {stmt_label}, {total_entries} Buchungen, "
        "Salden und Parität identisch"
    )
    return True, summary


def main() -> int:
    xsd_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "camt.053.001.08.xsd"
    if not xsd_path.is_file():
        print(f"Schema-Datei nicht gefunden: {xsd_path}", file=sys.stderr)
        print("Download und SHA-256 stehen in VERSIONEN.md.", file=sys.stderr)
        return 2

    schema = etree.XMLSchema(etree.parse(str(xsd_path)))
    examples_dir = ROOT / "beispiele"
    folders = sorted(p for p in examples_dir.iterdir() if p.is_dir())
    if not folders:
        print("Keine Beispielordner unter beispiele/ gefunden.", file=sys.stderr)
        return 2

    failures = 0
    for folder in folders:
        ok, detail = verify_scenario(folder, schema)
        failures += not ok
        print(f"{'OK  ' if ok else 'FEHL'} {folder.name}: {detail}")

    print(f"\n{failures} Fehler")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
