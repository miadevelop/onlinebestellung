# 🛍️ Online-Bestellvorgang Simulator

Eine interaktive Demo-Applikation, die den vollständigen Lifecycle einer Online-Bestellung simuliert – von der Artikelauswahl bis zum abgeschlossenen Kauf. Gebaut mit **Streamlit** und **python-statemachine**.

---

## 📋 Inhaltsverzeichnis

- [Features](#-features)
- [Technologie-Stack](#-technologie-stack)
- [Voraussetzungen](#-voraussetzungen)
- [Installation & Setup](#-installation--setup)
- [App starten](#-app-starten)
- [Workflow & Zustände](#-workflow--zustände)
- [Produktkatalog](#-produktkatalog)
- [Projektstruktur](#-projektstruktur)
- [Erweiterungsideen](#-erweiterungsideen)

---

## ✨ Features

### 🏪 Produktkatalog
- 12 Artikel aus 6 Kategorien (Computer, Audio, Büro, Zubehör, Speicher, Kabel)
- Kategorie-Filter per Dropdown
- Live-Badge zeigt Anzahl im Warenkorb direkt am Artikel

### 🛒 Warenkorb
- Menge pro Artikel erhöhen ➕ und verringern ➖
- Artikel einzeln entfernen 🗑️
- Zeilengesamt (Einzelpreis × Menge) pro Artikel
- 3 Versandoptionen wählbar (Standard / Express / Same Day)
- Echtzeit-Preiszusammenfassung: Zwischensumme + Versand + **Gesamtbetrag inkl. MwSt.**

### 🔄 State Machine
- 11 Zustände (8 Hauptpfad + 3 Sonderzustände)
- 14 Übergänge (Vorwärts, Rückwärts, Fehler-Pfade)
- Geführte Navigation: aktueller Zustand, nächster Schritt und Rückwärts-Option immer sichtbar
- Aktionsverlauf in der Sidebar

### 🎨 UI
- Light Mode, responsives 2-Spalten-Layout
- Kontextsensitive Ansicht je nach Zustand (Shop → Kasse → Zahlung → …)
- Fortschrittsbalken über den gesamten Hauptpfad
- Workflow-Übersicht als ausklappbare Tabelle

---

## 🛠️ Technologie-Stack

| Paket | Version | Zweck |
|:------|:--------|:------|
| [Streamlit](https://streamlit.io) | ≥ 1.32 | Web-UI Framework |
| [python-statemachine](https://python-statemachine.readthedocs.io) | ≥ 2.3 | State Machine Engine |
| Python | ≥ 3.10 | Laufzeitumgebung |
| uv | aktuell | Paketmanager & venv |

---

## 📦 Voraussetzungen

- **Python 3.10+** installiert
- **uv** als Paketmanager ([Installation](https://docs.astral.sh/uv/))

### uv installieren

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

> Nach der Installation Terminal neu starten, damit `uv` im PATH verfügbar ist.

---

## ⚙️ Installation & Setup

### 1. Projektordner anlegen und Dateien ablegen

```bash
mkdir bestellung-app
cd bestellung-app
```

Dateien in den Ordner kopieren:

```
bestellung-app/
├── bestellung_app.py
├── requirements.txt
└── README.md
```

### 2. Virtuelle Umgebung erstellen

```bash
uv venv .venv
```

### 3. Virtuelle Umgebung aktivieren

```bash
# macOS / Linux
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Windows (CMD)
.venv\Scripts\activate.bat
```

Du erkennst die aktive venv am `(.venv)`-Präfix im Terminal-Prompt.

### 4. Abhängigkeiten installieren

```bash
uv pip install -r requirements.txt
```

---

## 🚀 App starten

```bash
streamlit run bestellung_app.py
```

Streamlit öffnet automatisch **http://localhost:8501** im Browser.

### Komplette Befehlsfolge (Copy-Paste)

```bash
# macOS / Linux
mkdir bestellung-app && cd bestellung-app
uv venv .venv
source .venv/bin/activate
uv pip install -r requirements.txt
streamlit run bestellung_app.py

# Windows (PowerShell)
mkdir bestellung-app; cd bestellung-app
uv venv .venv
.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
streamlit run bestellung_app.py
```

### App stoppen & Umgebung deaktivieren

```bash
Ctrl + C      # App stoppen
deactivate    # venv deaktivieren
```

### Nächstes Mal (venv bereits vorhanden)

```bash
cd bestellung-app
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
streamlit run bestellung_app.py
```

---

## 🔄 Workflow & Zustände

### Normaler Bestellpfad

```
🛒 Warenkorb
    │  Nutzer klickt "Zur Kasse"
    ▼
📋 Kasse geöffnet
    │  Adresse & Versand gewählt
    ▼
💳 Warte auf Zahlung
    │  Zahlung erfolgreich (Webhook)
    ▼
✅ Bezahlt
    │  Lager bestätigt Verfügbarkeit
    ▼
⚙️ In Bearbeitung
    │  Paket an Logistik übergeben
    ▼
🚚 Versendet
    │  Zustellbestätigung erhalten
    ▼
📦 Zugestellt
    │  Rücksendefrist abgelaufen
    ▼
🎉 Abgeschlossen
```

### Rückwärts-Übergänge

| Von | Zurück zu |
|:----|:----------|
| 📋 Kasse geöffnet | 🛒 Warenkorb |
| 💳 Warte auf Zahlung | 📋 Kasse geöffnet |

### Sonderzustände (Fehler-Pfade)

| Zustand | Auslöser | Erreichbar von |
|:--------|:---------|:---------------|
| ❌ Storniert | Nutzer bricht ab oder Zahlung schlägt fehl | Warenkorb, Kasse, Zahlung, On Hold |
| 💸 Erstattet | Rücksendung eingeleitet | In Bearbeitung, Zugestellt |
| ⏸️ Zurückgestellt | Artikel nicht auf Lager | Bezahlt, In Bearbeitung |

> Aus dem Zustand **Zurückgestellt** kann der Support die Bestellung wieder freigeben (`→ In Bearbeitung`) oder endgültig stornieren (`→ Storniert`).

### Übersicht aller Transitionen

| Trigger | Von → Nach |
|:--------|:-----------|
| `zur_kasse` | Warenkorb → Kasse geöffnet |
| `adresse_gewaehlt` | Kasse geöffnet → Warte auf Zahlung |
| `zahlung_erfolgt` | Warte auf Zahlung → Bezahlt |
| `lager_bestaetigt` | Bezahlt → In Bearbeitung |
| `an_logistik` | In Bearbeitung → Versendet |
| `zugestellt` | Versendet → Zugestellt |
| `frist_abgelaufen` | Zugestellt → Abgeschlossen |
| `zurueck_warenkorb` | Kasse geöffnet → Warenkorb |
| `zurueck_checkout` | Warte auf Zahlung → Kasse geöffnet |
| `stornieren` | Warenkorb / Kasse / Zahlung / On Hold → Storniert |
| `zahlung_fehlgeschlagen` | Warte auf Zahlung → Storniert |
| `nicht_verfuegbar` | Bezahlt / In Bearbeitung → Zurückgestellt |
| `support_freigegeben` | Zurückgestellt → In Bearbeitung |
| `ruecksendung` | In Bearbeitung / Zugestellt → Erstattet |

---

## 🏪 Produktkatalog

| # | Artikel | Kategorie | Preis |
|:--|:--------|:----------|------:|
| p01 | ⌨️ Mechanical Keyboard TKL | Computer | 129,99 € |
| p02 | 🖱️ Wireless Mouse Pro | Computer | 59,99 € |
| p03 | 🖥️ 27 Zoll 4K Monitor | Computer | 349,99 € |
| p04 | 🔌 USB-C Hub 7-in-1 | Zubehör | 39,99 € |
| p05 | 🎧 Noise Cancelling Headset | Audio | 89,99 € |
| p06 | 📷 Webcam Full HD 1080p | Computer | 49,99 € |
| p07 | 💻 Laptop-Ständer Aluminium | Zubehör | 34,99 € |
| p08 | 💡 LED Schreibtischlampe | Büro | 29,99 € |
| p09 | 🪑 Ergonomischer Bürostuhl | Büro | 299,99 € |
| p10 | 🎮 Mousepad XL Gaming | Zubehör | 19,99 € |
| p11 | 💾 SSD 1TB extern | Speicher | 79,99 € |
| p12 | 🔗 HDMI Kabel 2m | Kabel | 9,99 € |

### Versandoptionen

| Option | Lieferzeit | Preis |
|:-------|:-----------|------:|
| Standard | 3–5 Werktage | 3,99 € |
| Express | 1–2 Werktage | 7,99 € |
| Same Day | Heute | 14,99 € |

---

## 📁 Projektstruktur

```
bestellung-app/
│
├── bestellung_app.py     # Hauptanwendung
├── requirements.txt      # Python-Abhängigkeiten
├── README.md             # Diese Datei
│
└── .venv/                # Virtuelle Umgebung (nicht einchecken)
```

> **Tipp:** Füge `.venv/` zu deiner `.gitignore` hinzu, bevor du das Projekt in Git eincheckst.

```bash
# .gitignore
.venv/
__pycache__/
*.pyc
.streamlit/secrets.toml
```

---

## 💡 Erweiterungsideen

- **Datenbank-Anbindung** – Bestellungen in SQLite oder PostgreSQL persistieren
- **Benutzer-Login** – Mehrere Kunden mit eigenen Warenkörben via `st.session_state`
- **Admin-Ansicht** – Zweite Seite mit Übersicht aller Bestellungen und deren Zustände
- **E-Mail-Benachrichtigung** – Zustandswechsel per SMTP oder SendGrid melden
- **Lager-Simulation** – Zufällige Verfügbarkeit beim Übergang `paid → processing`
- **Rabattcodes** – Eingabefeld für Gutscheine mit prozentualer Reduktion
- **Mehrsprachigkeit** – Sprachumschaltung DE/EN via `st.selectbox`
- **Docker-Container** – App in einem Container deployen für einfaches Hosting

---

## 📄 Lizenz

Dieses Projekt ist eine Demo-Applikation zu Lernzwecken und steht unter der [MIT License](https://opensource.org/licenses/MIT).

---

*Gebaut mit ❤️ und Python · Streamlit · python-statemachine*