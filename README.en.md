<div align="center">

<img src="docs/banner.svg" alt="jws2visual" width="100%">

# jws2visual

**Turn a JASCO `.jws` binary into a curve you can look at, drag and publish.**

[简体中文](README.md) ｜ [繁體中文](README.zh-TW.md) ｜ [English](README.en.md) ｜ [日本語](README.ja.md) ｜ [한국어](README.ko.md) ｜ [Deutsch](README.de.md) ｜ [Français](README.fr.md) ｜ [Español](README.es.md) ｜ [Русский](README.ru.md)

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6?style=flat-square&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-3DA639?style=flat-square)
![Portable](https://img.shields.io/badge/Portable-no%20install-FF6F61?style=flat-square)

</div>

<br>

> ### 🧬 One 3,548-byte file, blocking the whole pipeline
>
> A CD spectropolarimeter saves data as `.jws` — a **proprietary binary**.
> Excel cannot open it. Origin cannot open it. Most "universal converters" cannot either.
>
> So I took the format apart: a fixed `0x740`-byte header, followed by channel-major `float32` arrays.
> Once it is open, everything is simple.

<br>

<div align="center">
<img src="docs/flow.svg" alt="from binary to curve" width="100%">
</div>

<br>

## 🎯 What it solves

|  | Problem | What this does |
|:--:|---|---|
| 🧱 | **The format is a black box** | Reads bytes directly: `0x82` channels, `0x84` points, `0x88/0x90/0x98` range & step, `0xC8` data size |
| 🧪 | **Is the data trustworthy?** | Triple self-check: `data == ch × pts × 4`, `0x740 + data == file size`, last-point wavelength re-check |
| 📉 | **Figures have to be redone** | Built-in 300 dpi export, Times New Roman ticks, publication ready |

---

## ✨ Features

| | Capability | Notes |
|:--:|---|---|
| 🖱️ | **Drag & drop** | Drop a `.jws` and it loads; drop a folder to load every file inside |
| 📈 | **Interactive chart** | Pan by dragging · zoom with the wheel · click to anchor a point and read every channel |
| 📊 | **Chart / table views** | The table is exactly what CSV / Excel will contain |
| 🎯 | **Channel auto-detection** | Reads axis ranges from the header, decides CD / HT / Abs — nothing hard-coded |
| 🖼️ | **300 dpi figures** | 2720 px wide, exported for the **current view range** |
| 📤 | **Three exports** | PNG · CSV (Origin friendly) · Excel (frozen header) |
| 📦 | **Portable** | The packaged build ships its own runtime; unzip and double-click |
| 🪶 | **No dependency hell** | One source file; only `Pillow` + `openpyxl` |

---

## 📸 Generated from real data

<div align="center">
<img src="docs/spectrum.svg" alt="CD spectrum" width="94%">
</div>

<div align="center"><sub>J-820 · 270 → 200 nm · 0.5 nm step · 141 points · (a) CD spectrum　(b) HT voltage and Abs on a twin axis</sub></div>

<br>

---

## 🚀 Quick start

### 🅰️ Portable build · for non-programmers

```text
1. Unzip the folder
2. Double-click JWSReader.exe
3. Drop a .jws into the window
```

```text
JWSReader/
├── JWSReader.exe      <- the app lives outside
├── python314.dll etc.      <- required by the Windows loader
├── python314._pth
├── runtime/                <- interpreter and dependencies, tucked away
├── docs/
└── samples/
```

### 🅱️ From source · for Python users

```bash
git clone https://github.com/Songyuanhong-nnn/jws2visual.git
cd jws2visual

python -m pip install pillow openpyxl
python src/jws_viewer.py
```

<sub>The UI is plain `tkinter` — no PyQt, no browser engine.</sub>

---

## 🖱️ Controls

| Action | Effect |
|:--|:--|
| Drop file / folder | Load and preview |
| Move the mouse | Follows the nearest data point and shows its values |
| **Left click** | Anchor that point (orange line + value box, up to 6) |
| Click again | Remove that anchor |
| **Drag** | Pan horizontally |
| **Wheel** | Zoom the wavelength axis around the cursor |
| Right click / double click | Clear anchors / reset view |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> · <kbd>F5</kbd> · <kbd>Esc</kbd> | Open · redraw · close dialog |

---

## 📤 Export

| Format | Notes |
|:--|:--|
| 🖼️ **PNG** | 300 dpi, 2720 px wide, exported for the current view range |
| 📄 **CSV** | Tab separated, UTF-8 BOM — opens in Excel, imports into Origin without mojibake |
| 📊 **Excel** | Times New Roman, frozen header, number formats preset |
| 📦 **Batch CSV** | Export every file in the list at once |

> [!IMPORTANT]
> "Minimum wavelength" sets the lower bound. **Data above 700 V HT is unreliable** — use `205` for publication figures.

---

## 🧬 Supported format

Only the **JWS 1.50 raw** layout (magic `4C 7E 53 20` = `L~S `):

| Offset | Type | Meaning |
|:--|:--|:--|
| `0x00` | 4 bytes | magic `L~S ` |
| `0x82` | `uint16` | channel count |
| `0x84` | `int32` | points per channel |
| `0x88` | `double` | first wavelength |
| `0x90` | `double` | last wavelength |
| `0x98` | `double` | increment |
| `0xC8` | `int64` | data bytes = channels × points × 4 |
| `0xE0` | 24 B × n | per-channel axis ranges `(xmin, ymax, xmax, ymin)` as float32 |
| `0x740` | float32 × n | data, channel-major |

Validated by `0x740 + data == file size` and `data == channels × points × 4`.

> [!NOTE]
> If the header is `D0 CF 11 E0` (OLE compound document branch) the app says so explicitly.
> Convert it with SpectraManager or [`jws2txt`](https://pypi.org/project/jws2txt/) instead.
> Format reference: `jwslib.py` in [`vhernandez/jwsProcessor`](https://github.com/vhernandez/jwsProcessor).

---

## 🗂️ Layout

```text
jws2visual/
├── README.md / README.en.md / README.ja.md
├── LICENSE
├── src/
│   └── jws_viewer.py        # single file, zero comments
├── packaging/
│   ├── build_portable.py
│   └── sitecustomize.py
└── docs/
    ├── banner.svg
    ├── flow.svg
    └── spectrum.svg
```

---

## ❓ FAQ

<details>
<summary><b>Why does my converter refuse this file?</b></summary>

<br>

`.jws` has two incompatible branches, distinguished by the first 4 bytes:

| First 4 bytes | Branch | How to read |
|:--|:--|:--|
| `D0 CF 11 E0` | OLE compound document | `olefile`, streams `DataInfo` / `Y-Data` |
| `4C 7E 53 20` | 1.50 raw | `0x740` header + channel data |

Most GUI converters only handle the first one and fail with `not an OLE compound file`.
This project handles the second.

</details>

<details>
<summary><b>Why is the spectrum noisy below 200 nm?</b></summary>

<br>

Detector saturation, not corruption. Panel (b) shows HT reaching 874 V at 202 nm and
974 V at 200 nm, close to the 1000 V ceiling. Abs then drops artificially (2.66 → 1.64)
and CD shows single-point jumps. **Cut at 205 nm.**

</details>

<details>
<summary><b>Are the channel names hard-coded?</b></summary>

<br>

No. Axis ranges from `0xE0` decide it: a negative bound means `CD (mdeg)`, an upper bound
above 150 means `HT (V)`, and at most 10 means `Abs`.

</details>

---

## 🛠️ Build the portable version yourself

```bash
python packaging/build_portable.py --python "C:\Python314" --out "dist\JWSReader"
```

It copies the runtime, renames `pythonw.exe` to the app name, and writes a `python3xx._pth`
that redirects `Lib` / `DLLs` / `tcl` into `runtime/`.

---

<div align="center">

### 📄 License

[MIT](LICENSE) © 2026 Banana

<br>

**Made by Banana**

<sub>Spend time on the data, not on the format.</sub>

</div>
