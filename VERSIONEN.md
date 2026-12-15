# Versionen

Alle Beispiele in diesem Repository wurden am 15.12.2026 gegen das offizielle ISO-20022-Schema für `camt.053.001.08` geprüft:

| Bestandteil | Version / Stand | Quelle |
|---|---|---|
| ISO-20022-Schema | `camt.053.001.08` (`urn:iso:std:iso:20022:tech:xsd:camt.053.001.08`, Standards Editor R1.6.15 vom 06.02.2019) | https://raw.githubusercontent.com/genkgo/camt/15f3d03f60ac88a0e49feec611d8343cd5aed4f9/assets/camt.053.001.08.xsd |
| Prüfskript | Python 3.10+, `lxml` 6.1.3 | [`werkzeuge/pruefen.py`](werkzeuge/pruefen.py) |

Die XSD-Datei liegt aus lizenz- und urheberrechtlichen Gründen nicht in diesem Repository. Da `iso20022.org` automatisierte Abrufe blockiert, lädt die CI-Prüfung die unveränderte XSD-Datei von einem auf den Commit gepinnten öffentlichen Spiegel und prüft die SHA-256-Prüfsumme:

- **Dateigröße:** `106100` Bytes
- **SHA-256:** `c3cfac080dc31476bde7444b05d00e1b23558d5e44529e58d0ad562e6013873d`

## Schema laden und lokal prüfen

Linux / macOS:

```sh
curl -fsSL -o camt.053.001.08.xsd \
  https://raw.githubusercontent.com/genkgo/camt/15f3d03f60ac88a0e49feec611d8343cd5aed4f9/assets/camt.053.001.08.xsd
echo "c3cfac080dc31476bde7444b05d00e1b23558d5e44529e58d0ad562e6013873d  camt.053.001.08.xsd" | sha256sum -c -
pip install lxml
python werkzeuge/pruefen.py camt.053.001.08.xsd
```

Windows (PowerShell):

```powershell
Invoke-WebRequest -Uri https://raw.githubusercontent.com/genkgo/camt/15f3d03f60ac88a0e49feec611d8343cd5aed4f9/assets/camt.053.001.08.xsd -OutFile camt.053.001.08.xsd
(Get-FileHash camt.053.001.08.xsd -Algorithm SHA256).Hash.ToLower()
# Erwartet: c3cfac080dc31476bde7444b05d00e1b23558d5e44529e58d0ad562e6013873d
pip install lxml
python werkzeuge/pruefen.py camt.053.001.08.xsd
```
