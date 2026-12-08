<div align="center">

<img src="docs/banner.svg" alt="jws2visual" width="100%">

# jws2visual

**把 JASCO 的 `.jws` 二進位檔，變成能看、能拖、能出圖的曲線。**

[简体中文](README.md) ｜ [繁體中文](README.zh-TW.md) ｜ [English](README.en.md) ｜ [日本語](README.ja.md) ｜ [한국어](README.ko.md) ｜ [Deutsch](README.de.md) ｜ [Français](README.fr.md) ｜ [Español](README.es.md) ｜ [Русский](README.ru.md)

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6?style=flat-square&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-3DA639?style=flat-square)
![Portable](https://img.shields.io/badge/Portable-免安裝-FF6F61?style=flat-square)

</div>

<br>

> ### 🧬 一個 3,548 位元組的檔案，卡住了整條分析流程
>
> 圓二色光譜儀把資料存成 `.jws` —— **私有二進位格式**。
> Excel 打不開，Origin 打不開，網路上那些「萬用轉檔器」也打不開。
>
> 於是我把它的結構拆開了：標頭 `0x740` 位元組定長，後面跟著按通道排列的 `float32`。
> 拆開之後，一切都很簡單。

<br>

<div align="center">
<img src="docs/flow.svg" alt="from binary to curve" width="100%">
</div>

<br>

## 🎯 它解決什麼問題

|  | 問題 | 這裡的做法 |
|:--:|---|---|
| 🧱 | **格式是黑盒** | 直接按位元組解：`0x82` 通道數、`0x84` 點數、`0x88/0x90/0x98` 起止與步長、`0xC8` 資料區長度 |
| 🧪 | **資料可信度不明** | 三重自檢：`資料區 == 通道 × 點數 × 4`、`0x740 + 資料區 == 檔案長度`、末點波長複核 |
| 📉 | **出圖要重做一遍** | 內建 300 dpi 出圖，Times New Roman 刻度，直接進論文 |

---

## ✨ 功能

| | 能力 | 說明 |
|:--:|---|---|
| 🖱️ | **拖曳即讀** | 檔案拖進視窗放開即載入；拖資料夾自動掃出裡面全部 `.jws` |
| 📈 | **互動式圖表** | 拖曳平移 · 滾輪縮放 · 單擊錨定資料點並顯示各通道數值 |
| 📊 | **圖表 / 資料表雙檢視** | 表格就是 CSV / Excel 的內容，匯出前先核對 |
| 🎯 | **通道自動識別** | 讀檔頭的縱軸範圍，自動判定 CD / HT / Abs，不寫死 |
| 🖼️ | **300 dpi 出圖** | 2720 px 寬，按**目前檢視範圍**出圖 |
| 📤 | **三種匯出** | PNG · CSV（Origin 友善）· Excel（凍結首列） |

---

## 📸 真實資料出圖

<div align="center">
<img src="docs/spectrum.svg" alt="CD spectrum" width="94%">
</div>

<div align="center"><sub>J-820 · 270 → 200 nm · 0.5 nm 步長 · 141 點 · (a) CD 譜　(b) HT 電壓與 Abs 雙縱軸</sub></div>

<br>

---

## 🚀 快速開始

### 🅰️ 免安裝版 · 給不寫程式的人

```text
① 解壓整個資料夾
② 雙擊 JWSReader.exe
③ 把 .jws 拖進去
```

```text
JWSReader/
├── JWSReader.exe          <- 程式在外面
├── python314.dll + deps   <- Windows 載入機制要求
├── python314._pth
├── runtime/               <- 直譯器與相依套件，全部收進來
├── docs/
└── samples/
```

### 🅱️ 原始碼版 · 給會 Python 的人

```bash
git clone https://github.com/Songyuanhong-nnn/jws2visual.git
cd jws2visual

python -m pip install pillow openpyxl
python src/jws_viewer.py
```

<sub>介面用標準庫 `tkinter`，不需要 PyQt 或瀏覽器核心。</sub>

---

## 🖱️ 操作速查

| 操作 | 效果 |
|:--|:--|
| 拖入檔案 / 資料夾 | 載入並預覽 |
| 滑鼠移動 | 跟隨顯示最近資料點的讀數 |
| **左鍵單擊** | 錨定該點（橘色豎線 + 數值框，最多 6 個） |
| 再次單擊 | 取消該錨點 |
| **按住拖曳** | 左右平移檢視 |
| **滾輪** | 以滑鼠位置為中心縮放橫軸 |
| 右鍵 / 雙擊 | 清除錨點 / 復位檢視 |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> · <kbd>F5</kbd> · <kbd>Esc</kbd> | 開啟檔案 · 重繪 · 關閉彈窗 |

---

## 📤 匯出

| 格式 | 說明 |
|:--|:--|
| 🖼️ **PNG** | 300 dpi、2720 px 寬，按目前檢視範圍出圖 |
| 📄 **CSV** | 定位點分隔、UTF-8 BOM，雙擊進 Excel，拖進 Origin 不亂碼 |
| 📊 **Excel** | Times New Roman、凍結首列、數值格式已設好 |

> [!IMPORTANT]
> 「最短波長」控制下限。**HT 超過 700 V 之後資料不可靠**，正式作圖建議填 `205`。

---

## 🧬 支援的檔案格式

僅支援 **JWS 1.50 原生格式**（魔數 `4C 7E 53 20` = `L~S `）：

| 偏移 | 類型 | 含義 |
|:--|:--|:--|
| `0x82` | `uint16` | 通道數 |
| `0x84` | `int32` | 每通道點數 |
| `0x88` | `double` | 起始波長 |
| `0x90` | `double` | 終止波長 |
| `0x98` | `double` | 步長 |
| `0xC8` | `int64` | 資料區位元組數 = 通道數 × 點數 × 4 |
| `0x740` | float32 × n | 資料區，按通道整塊排列 |

> [!NOTE]
> 若檔頭是 `D0 CF 11 E0`（OLE 複合文件分支），本程式會明確提示不支援，
> 需改用 SpectraManager 另存文字，或使用 [`jws2txt`](https://pypi.org/project/jws2txt/)。

---

<div align="center">

### 📄 授權

[MIT](LICENSE) © 2026 Banana

<br>

**Made by Banana**

</div>
