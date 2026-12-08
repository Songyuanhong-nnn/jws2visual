<div align="center">

<img src="docs/banner.svg" alt="jws2visual" width="100%">

# jws2visual

**JASCO の `.jws` バイナリを、見て・動かして・投稿できる曲線に。**

[简体中文](README.md) ｜ [繁體中文](README.zh-TW.md) ｜ [English](README.en.md) ｜ [日本語](README.ja.md) ｜ [한국어](README.ko.md) ｜ [Deutsch](README.de.md) ｜ [Français](README.fr.md) ｜ [Español](README.es.md) ｜ [Русский](README.ru.md)

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6?style=flat-square&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-3DA639?style=flat-square)
![Portable](https://img.shields.io/badge/Portable-インストール不要-FF6F61?style=flat-square)

</div>

<br>

> ### 🧬 たった 3,548 バイトのファイルが、解析全体を止めていた
>
> 円二色性装置はデータを `.jws` —— **独自バイナリ** で保存します。
> Excel では開けません。Origin でも開けません。「万能コンバーター」と称するものも、ほとんど開けません。
>
> そこで形式を分解しました：先頭 `0x740` バイトの固定ヘッダー、その後にチャンネル単位で並ぶ `float32`。
> 開いてしまえば、あとは単純です。

<br>

<div align="center">
<img src="docs/flow.svg" alt="from binary to curve" width="100%">
</div>

<br>

## 🎯 解決する課題

|  | 課題 | 本ツールの方法 |
|:--:|---|---|
| 🧱 | **形式がブラックボックス** | バイトを直接読む：`0x82` チャンネル数、`0x84` 点数、`0x88/0x90/0x98` 範囲と刻み、`0xC8` データ長 |
| 🧪 | **データの信頼性** | 三重の自己検証：`データ長 == ch × pts × 4`、`0x740 + データ長 == ファイル長`、終点波長の再確認 |
| 📉 | **作図をやり直す必要がある** | 300 dpi 出力を内蔵、Times New Roman 目盛、そのまま論文へ |

---

## ✨ 機能

| | 機能 | 説明 |
|:--:|---|---|
| 🖱️ | **ドラッグ＆ドロップ** | `.jws` を放り込むだけで読み込み。フォルダーを落とせば中の全ファイルを読み込み |
| 📈 | **インタラクティブなグラフ** | ドラッグで移動 · ホイールで拡大 · クリックで点を固定し各チャンネルの値を表示 |
| 📊 | **グラフ / 表の 2 ビュー** | 表は CSV / Excel の中身そのもの。書き出す前に確認できる |
| 🎯 | **チャンネル自動判定** | ヘッダーの軸範囲から CD / HT / Abs を判定。固定値ではない |
| 🖼️ | **300 dpi 出力** | 幅 2720 px、**現在の表示範囲**で出力 |
| 📤 | **3 種類の書き出し** | PNG · CSV（Origin 向け）· Excel（先頭行固定） |
| 📦 | **インストール不要** | 同梱ランタイム入り。解凍してダブルクリック |
| 🪶 | **依存は最小限** | ソースは 1 ファイル、依存は `Pillow` と `openpyxl` のみ |

---

## 📸 実データからの出力

<div align="center">
<img src="docs/spectrum.svg" alt="CD spectrum" width="94%">
</div>

<div align="center"><sub>J-820 · 270 → 200 nm · 0.5 nm 刻み · 141 点 · (a) CD スペクトル　(b) HT 電圧と Abs の 2 軸表示</sub></div>

<br>

---

## 🚀 クイックスタート

### 🅰️ ポータブル版 · プログラミング不要

```text
1. フォルダーを解凍
2. JWSReader.exe をダブルクリック
3. .jws をウィンドウへドラッグ
```

```text
JWSReader/
├── JWSReader.exe      <- 実行ファイルは外側
├── python314.dll など      <- Windows の読み込み仕様上ここに必要
├── python314._pth
├── runtime/                <- インタープリターと依存はここに収納
├── docs/
└── samples/
```

### 🅱️ ソースから · Python を使える人向け

```bash
git clone https://github.com/Songyuanhong-nnn/jws2visual.git
cd jws2visual

python -m pip install pillow openpyxl
python src/jws_viewer.py
```

<sub>UI は標準ライブラリの `tkinter`。PyQt もブラウザエンジンも不要です。</sub>

---

## 🖱️ 操作

| 操作 | 動作 |
|:--|:--|
| ファイル / フォルダーをドロップ | 読み込んでプレビュー |
| マウス移動 | 最寄りのデータ点を追従表示 |
| **左クリック** | その点を固定（橙色の線と値ボックス、最大 6 個） |
| もう一度クリック | その固定を解除 |
| **ドラッグ** | 左右に移動 |
| **ホイール** | カーソル位置を中心に波長軸を拡大縮小 |
| 右クリック / ダブルクリック | 固定を全解除 / 表示をリセット |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> · <kbd>F5</kbd> · <kbd>Esc</kbd> | 開く · 再描画 · ダイアログを閉じる |

---

## 📤 書き出し

| 形式 | 説明 |
|:--|:--|
| 🖼️ **PNG** | 300 dpi、幅 2720 px、現在の表示範囲で出力 |
| 📄 **CSV** | タブ区切り、UTF-8 BOM。Excel でそのまま、Origin でも文字化けなし |
| 📊 **Excel** | Times New Roman、先頭行固定、数値書式設定済み |
| 📦 **一括 CSV** | リスト内の全ファイルをまとめて出力 |

> [!IMPORTANT]
> 「最短波長」で下限を決めます。**HT が 700 V を超えるとデータは不確実**なので、論文用は `205` を推奨。

---

## 🧬 対応形式

**JWS 1.50 生形式**のみ（マジック `4C 7E 53 20` = `L~S `）：

| オフセット | 型 | 意味 |
|:--|:--|:--|
| `0x00` | 4 bytes | マジック `L~S ` |
| `0x82` | `uint16` | チャンネル数 |
| `0x84` | `int32` | 1 チャンネルあたりの点数 |
| `0x88` | `double` | 開始波長 |
| `0x90` | `double` | 終了波長 |
| `0x98` | `double` | 刻み |
| `0xC8` | `int64` | データ長 = チャンネル数 × 点数 × 4 |
| `0xE0` | 24 B × n | 各チャンネルの軸範囲 `(xmin, ymax, xmax, ymin)` float32 |
| `0x740` | float32 × n | データ本体、チャンネル単位 |

検証は `0x740 + データ長 == ファイル長` かつ `データ長 == チャンネル数 × 点数 × 4`。

> [!NOTE]
> ヘッダーが `D0 CF 11 E0`（OLE 複合文書の系統）の場合、本アプリは明示的に非対応を伝えます。
> SpectraManager でテキスト保存するか、[`jws2txt`](https://pypi.org/project/jws2txt/) をご利用ください。
> 形式の参考：[`vhernandez/jwsProcessor`](https://github.com/vhernandez/jwsProcessor) の `jwslib.py`。

---

## 🗂️ 構成

```text
jws2visual/
├── README.md / README.en.md / README.ja.md
├── LICENSE
├── src/
│   └── jws_viewer.py        # 単一ファイル、コメントなし
├── packaging/
│   ├── build_portable.py
│   └── sitecustomize.py
└── docs/
    ├── banner.svg
    ├── flow.svg
    └── spectrum.svg
```

---

## ❓ よくある質問

<details>
<summary><b>手持ちのコンバーターで開けないのはなぜ？</b></summary>

<br>

`.jws` には互換性のない 2 系統があり、先頭 4 バイトで区別します：

| 先頭 4 バイト | 系統 | 読み方 |
|:--|:--|:--|
| `D0 CF 11 E0` | OLE 複合文書 | `olefile` で `DataInfo` / `Y-Data` ストリーム |
| `4C 7E 53 20` | 1.50 生形式 | `0x740` ヘッダー + チャンネルデータ |

GUI 付きの変換ツールの多くは前者のみ対応で、後者では `not an OLE compound file` で止まります。
本プロジェクトは後者を扱います。

</details>

<details>
<summary><b>200 nm 付近でノイズが大きいのはなぜ？</b></summary>

<br>

検出器の飽和であり、ファイル破損ではありません。(b) パネルでは HT が 202 nm で 874 V、
200 nm で 974 V に達し、1000 V の上限に近づきます。そのとき Abs は見かけ上 2.66 → 1.64 に下がり、
CD も 1 点だけ跳ねます。**205 nm で切ってください。**

</details>

<details>
<summary><b>チャンネル名は固定ですか？</b></summary>

<br>

いいえ。`0xE0` 以降の軸範囲で判定します。下限が負なら `CD (mdeg)`、上限が 150 超なら `HT (V)`、
上限が 10 以下なら `Abs` です。

</details>

---

## 🛠️ ポータブル版を自分で作る

```bash
python packaging/build_portable.py --python "C:\Python314" --out "dist\JWSReader"
```

ランタイムをコピーし、`pythonw.exe` をアプリ名に改名し、`python3xx._pth` を生成して
`Lib` / `DLLs` / `tcl` を `runtime/` にまとめます。

---

<div align="center">

### 📄 ライセンス

[MIT](LICENSE) © 2026 Banana

<br>

**Made by Banana**

<sub>時間はデータに使い、形式には使わない。</sub>

</div>
