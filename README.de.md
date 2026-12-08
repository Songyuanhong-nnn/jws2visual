<div align="center">

<img src="docs/banner.svg" alt="jws2visual" width="100%">

# jws2visual

**Aus einer JASCO-`.jws`-Binärdatei wird eine Kurve, die man ansehen, ziehen und veröffentlichen kann.**

[简体中文](README.md) ｜ [繁體中文](README.zh-TW.md) ｜ [English](README.en.md) ｜ [日本語](README.ja.md) ｜ [한국어](README.ko.md) ｜ [Deutsch](README.de.md) ｜ [Français](README.fr.md) ｜ [Español](README.es.md) ｜ [Русский](README.ru.md)

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6?style=flat-square&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-3DA639?style=flat-square)
![Portable](https://img.shields.io/badge/Portable-ohne%20Installation-FF6F61?style=flat-square)

</div>

<br>

> ### 🧬 Eine Datei mit 3.548 Bytes blockierte die gesamte Auswertung
>
> Ein CD-Spektropolarimeter speichert als `.jws` — ein **proprietäres Binärformat**.
> Excel öffnet es nicht. Origin nicht. Die meisten „Universal-Konverter" auch nicht.
>
> Also habe ich das Format zerlegt: fester Header von `0x740` Bytes, danach kanalweise
> angeordnete `float32`-Werte. Einmal offen, ist alles einfach.

<br>

<div align="center">
<img src="docs/flow.svg" alt="from binary to curve" width="100%">
</div>

<br>

## 🎯 Das Problem

|  | Problem | Lösung hier |
|:--:|---|---|
| 🧱 | **Das Format ist eine Blackbox** | Bytes direkt lesen: `0x82` Kanäle, `0x84` Punkte, `0x88/0x90/0x98` Bereich und Schritt, `0xC8` Datengröße |
| 🧪 | **Sind die Daten verlässlich?** | Dreifache Selbstprüfung: `Daten == Kanäle × Punkte × 4`, `0x740 + Daten == Dateigröße`, Prüfung der letzten Wellenlänge |
| 📉 | **Abbildungen müssen neu erstellt werden** | 300-dpi-Export integriert, Times-New Roman-Skalen, publikationsfertig |

---

## ✨ Funktionen

| | Funktion | Details |
|:--:|---|---|
| 🖱️ | **Drag & Drop** | Datei ins Fenster ziehen, fertig; Ordner ziehen lädt alle enthaltenen `.jws` |
| 📈 | **Interaktives Diagramm** | Ziehen zum Verschieben · Mausrad zum Zoomen · Klick zum Verankern eines Punktes mit Werten |
| 📊 | **Diagramm- und Tabellenansicht** | Die Tabelle ist genau der Inhalt von CSV / Excel |
| 🎯 | **Automatische Kanalerkennung** | Achsenbereiche aus dem Header entscheiden CD / HT / Abs — nichts fest verdrahtet |
| 🖼️ | **300-dpi-Abbildungen** | 2720 px breit, exportiert für den **aktuellen Ansichtsbereich** |
| 📤 | **Drei Exporte** | PNG · CSV (Origin-freundlich) · Excel (fixierte Kopfzeile) |

---

## 📸 Aus echten Daten erzeugt

<div align="center">
<img src="docs/spectrum.svg" alt="CD spectrum" width="94%">
</div>

<div align="center"><sub>J-820 · 270 → 200 nm · 0,5 nm Schritt · 141 Punkte · (a) CD-Spektrum　(b) HT-Spannung und Abs auf zwei Achsen</sub></div>

<br>

---

## 🚀 Schnellstart

### 🅰️ Portable Version · ohne Programmierkenntnisse

```text
1. Ordner entpacken
2. JWSReader.exe doppelklicken
3. .jws ins Fenster ziehen
```

```text
JWSReader/
├── JWSReader.exe          <- das Programm liegt außen
├── python314.dll + deps   <- vom Windows-Loader benötigt
├── python314._pth
├── runtime/               <- Interpreter und Abhängigkeiten, gebündelt
├── docs/
└── samples/
```

### 🅱️ Aus dem Quellcode · für Python-Nutzer

```bash
git clone https://github.com/Songyuanhong-nnn/jws2visual.git
cd jws2visual

python -m pip install pillow openpyxl
python src/jws_viewer.py
```

<sub>Die Oberfläche nutzt das Standardmodul `tkinter` — kein PyQt, keine Browser-Engine.</sub>

---

## 🖱️ Bedienung

| Aktion | Wirkung |
|:--|:--|
| Datei / Ordner ziehen | Laden und Vorschau |
| Maus bewegen | Zeigt den nächsten Datenpunkt mit allen Werten |
| **Linksklick** | Punkt verankern (orange Linie + Wertebox, max. 6) |
| Erneut klicken | Verankerung lösen |
| **Ziehen** | Horizontal verschieben |
| **Mausrad** | Wellenachse um den Cursor zoomen |
| Rechtsklick / Doppelklick | Verankerungen löschen / Ansicht zurücksetzen |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> · <kbd>F5</kbd> · <kbd>Esc</kbd> | Öffnen · Neu zeichnen · Dialog schließen |

---

## 📤 Export

| Format | Details |
|:--|:--|
| 🖼️ **PNG** | 300 dpi, 2720 px breit, aktueller Ansichtsbereich |
| 📄 **CSV** | Tabulatorgetrennt, UTF-8 BOM — direkt in Excel, ohne Zeichensalat in Origin |
| 📊 **Excel** | Times New Roman, fixierte Kopfzeile, Zahlenformate gesetzt |

> [!IMPORTANT]
> „Minimale Wellenlänge" begrenzt nach unten. **Über 700 V HT sind die Daten unzuverlässig** — für Abbildungen `205` verwenden.

---

## 🧬 Unterstütztes Format

Nur das **JWS-1.50-Rohformat** (Magic `4C 7E 53 20` = `L~S `):

| Offset | Typ | Bedeutung |
|:--|:--|:--|
| `0x82` | `uint16` | Kanalzahl |
| `0x84` | `int32` | Punkte pro Kanal |
| `0x88` | `double` | Startwellenlänge |
| `0x90` | `double` | Endwellenlänge |
| `0x98` | `double` | Schrittweite |
| `0xC8` | `int64` | Datengröße = Kanäle × Punkte × 4 |
| `0x740` | float32 × n | Daten, kanalweise |

> [!NOTE]
> Beginnt der Header mit `D0 CF 11 E0` (OLE-Compound-Document), meldet das Programm
> dies ausdrücklich. Dann mit SpectraManager als Text speichern oder
> [`jws2txt`](https://pypi.org/project/jws2txt/) verwenden.

---

<div align="center">

### 📄 Lizenz

[MIT](LICENSE) © 2026 Banana

<br>

**Made by Banana**

</div>
