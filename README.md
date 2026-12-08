<div align="center">

<img src="docs/banner.svg" alt="jws2visual" width="100%">

# jws2visual

**把 JASCO 的 `.jws` 二进制，变成能看、能拖、能出图的曲线。**

[简体中文](README.md) ｜ [繁體中文](README.zh-TW.md) ｜ [English](README.en.md) ｜ [日本語](README.ja.md) ｜ [한국어](README.ko.md) ｜ [Deutsch](README.de.md) ｜ [Français](README.fr.md) ｜ [Español](README.es.md) ｜ [Русский](README.ru.md)

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6?style=flat-square&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-3DA639?style=flat-square)
![Portable](https://img.shields.io/badge/Portable-免安装-FF6F61?style=flat-square)

</div>

<br>

> ### 🧬 一个 3,548 字节的文件，卡住了整条分析流程
>
> 圆二色光谱仪把数据存成 `.jws`——**私有二进制**。
> Excel 打不开，Origin 打不开，网上那些「通用转换器」也打不开。
>
> 于是我把它的结构拆开了：头部 `0x740` 字节定长，后面跟着按通道排列的 `float32`。
> 拆开之后，一切都很简单。

<br>

<div align="center">
<img src="docs/flow.svg" alt="from binary to curve" width="100%">
</div>

<br>

## 🎯 它解决什么问题

|  | 问题 | 这里的做法 |
|:--:|---|---|
| 🧱 | **格式是黑盒** | 直接按字节解：`0x82` 通道数、`0x84` 点数、`0x88/0x90/0x98` 起止与步长、`0xC8` 数据区长度 |
| 🧪 | **数据可信度不明** | 三重自校验：`数据区 == 通道 × 点数 × 4`、`0x740 + 数据区 == 文件长度`、末点波长复核 |
| 📉 | **出图要重新做一遍** | 内置 300 dpi 出图，Times New Roman 刻度，直接进论文 |

---

## ✨ 特性

| | 能力 | 说明 |
|:--:|---|---|
| 🖱️ | **拖拽即读** | 文件拖进窗口松手即载入；拖文件夹自动扫出里面全部 `.jws` |
| 📈 | **交互式图表** | 拖动平移 · 滚轮缩放 · 单击锚定数据点并显示各通道数值 |
| 📊 | **图表 / 数据表双视图** | 表就是 CSV / Excel 的内容，导出前先核对 |
| 🎯 | **通道自动识别** | 读文件头的纵轴范围，自动判定 CD / HT / Abs，不写死 |
| 🖼️ | **300 dpi 出图** | 2720 px 宽，按**当前视图范围**出图 |
| 📤 | **三种导出** | PNG · CSV（Origin 友好）· Excel（冻结首行） |
| 📦 | **免安装** | 打包版自带运行时，解压双击即用 |
| 🪶 | **零依赖地狱** | 源码只有一个文件，依赖仅 `Pillow` + `openpyxl` |

---

## 📸 真实数据出图

<div align="center">
<img src="docs/spectrum.svg" alt="CD spectrum" width="94%">
</div>

<div align="center"><sub>J-820 · 270 → 200 nm · 0.5 nm 步长 · 141 点 · (a) CD 谱　(b) HT 电压与 Abs 双纵轴</sub></div>

<br>

---

## 🚀 快速开始

### 🅰️ 免安装版 · 给不写代码的人

```text
① 解压整个文件夹
② 双击 JWSReader.exe
③ 把 .jws 拖进去
```

目录看起来跟装好的软件一样：

```text
JWSReader/
├── JWSReader.exe      ← 程序在外面
├── python314.dll + deps   ← required by the Windows loader
├── python314._pth
├── runtime/                ← 解释器与依赖，全部收进来
├── docs/
└── samples/
```

### 🅱️ 源码版 · 给会 Python 的人

```bash
git clone https://github.com/Songyuanhong-nnn/jws2visual.git
cd jws2visual

python -m pip install pillow openpyxl
python src/jws_viewer.py
```

<sub>界面用标准库 `tkinter`，不需要 PyQt / 浏览器内核。</sub>

---

## 🖱️ 操作速查

| 操作 | 效果 |
|:--|:--|
| 拖入文件 / 文件夹 | 载入并预览 |
| 鼠标移动 | 跟随显示最近数据点的读数 |
| **左键单击** | 锚定该点（橙色竖线 + 数值框，最多 6 个） |
| 再次单击 | 取消该锚点 |
| **按住拖动** | 左右平移视图 |
| **滚轮** | 以鼠标位置为中心缩放横轴 |
| 右键 / 双击 | 清除锚点 / 复位视图 |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> · <kbd>F5</kbd> · <kbd>Esc</kbd> | 打开文件 · 重绘 · 关闭弹窗 |

---

## 📤 导出

| 格式 | 说明 |
|:--|:--|
| 🖼️ **PNG** | 300 dpi、2720 px 宽，按当前视图范围出图 |
| 📄 **CSV** | 制表符分隔、UTF-8 BOM，双击进 Excel，拖进 Origin 不乱码 |
| 📊 **Excel** | Times New Roman、冻结首行、数值格式已设好 |
| 📦 **批量 CSV** | 文件列表里全部文件一次性导出 |

> [!IMPORTANT]
> 「最短波长」控制下限。**HT 超过 700 V 之后数据不可靠**，正式作图建议填 `205`。

---

## 🧬 支持的文件格式

只支持 **JWS 1.50 裸格式**（魔数 `4C 7E 53 20` = `L~S `）：

| 偏移 | 类型 | 含义 |
|:--|:--|:--|
| `0x00` | 4 bytes | 魔数 `L~S ` |
| `0x82` | `uint16` | 通道数 |
| `0x84` | `int32` | 每通道点数 |
| `0x88` | `double` | 起始波长 |
| `0x90` | `double` | 终止波长 |
| `0x98` | `double` | 步长 |
| `0xC8` | `int64` | 数据区字节数 = 通道数 × 点数 × 4 |
| `0xE0` | 24 B × n | 每通道轴范围 `(xmin, ymax, xmax, ymin)` float32 |
| `0x740` | float32 × n | 数据区，按通道整块排列 |

校验：`0x740 + 数据区 == 文件长度` 且 `数据区 == 通道数 × 点数 × 4`。

> [!NOTE]
> 若文件头是 `D0 CF 11 E0`（OLE 复合文档分支），本程序会明确提示不支持，
> 需改用 SpectraManager 另存文本，或使用 [`jws2txt`](https://pypi.org/project/jws2txt/)。
> 格式定义参考 [`vhernandez/jwsProcessor`](https://github.com/vhernandez/jwsProcessor) 的 `jwslib.py`。

---

## 🗂️ 项目结构

```text
jws2visual/
├── README.md / README.en.md / README.ja.md
├── LICENSE
├── src/
│   └── jws_viewer.py        # 全部源码，单文件，零注释
├── packaging/
│   ├── build_portable.py    # 一键生成免安装版
│   └── sitecustomize.py     # 启动引导
└── docs/
    ├── banner.svg
    ├── flow.svg
    └── spectrum.svg
```

---

## ❓ 常见问题

<details>
<summary><b>为什么我的转换器打不开这个文件？</b></summary>

<br>

`.jws` 有两个互不兼容的分支，靠前 4 字节区分：

| 前 4 字节 | 分支 | 读法 |
|:--|:--|:--|
| `D0 CF 11 E0` | OLE 复合文档 | `olefile` 读 `DataInfo` / `Y-Data` 流 |
| `4C 7E 53 20` | 1.50 裸格式 | `0x740` 定长头 + 通道数据 |

市面上多数带界面的转换器只支持前者，遇到后者第一步就报 `not an OLE compound file`。
本项目走的是后者。

</details>

<details>
<summary><b>谱图跑到 200 nm 之后为什么抖得厉害？</b></summary>

<br>

探测器饱和，不是文件坏了。看 (b) 面板：HT 在 202 nm 已到 874 V，200 nm 到 974 V，
逼近 1000 V 上限；此时 Abs 会假性回落（2.66 → 1.64），CD 也会出现单点跳变。

**建议截到 205 nm。**

</details>

<details>
<summary><b>通道名字是写死的吗？</b></summary>

<br>

不是。程序读 `0xE0` 起的轴范围描述：含负值判为 `CD (mdeg)`，上限 >150 判为 `HT (V)`，
上限 ≤10 判为 `Abs`。换一种测量模式会得到不同结果。

</details>

---

## 🛠️ 自己打包成免安装版

```bash
python packaging/build_portable.py --python "C:\Python314" --out "dist\JWSReader"
```

它做三件事：复制运行时 → 把 `pythonw.exe` 改名成程序名 → 生成 `python3xx._pth` 重定向路径，
最后把 `Lib` / `DLLs` / `tcl` 收进 `runtime/`，根目录只留一个 exe。

---

<div align="center">

### 📄 License

[MIT](LICENSE) © 2026 Banana

<br>

<img src="docs/banner.svg" width="0" height="0" alt="">

**Made by Banana**

<sub>把时间花在数据上，而不是格式上。</sub>

</div>
