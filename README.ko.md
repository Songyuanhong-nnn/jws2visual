<div align="center">

<img src="docs/banner.svg" alt="jws2visual" width="100%">

# jws2visual

**JASCO `.jws` 바이너리를 보고, 끌고, 논문에 넣을 수 있는 곡선으로.**

[简体中文](README.md) ｜ [繁體中文](README.zh-TW.md) ｜ [English](README.en.md) ｜ [日本語](README.ja.md) ｜ [한국어](README.ko.md) ｜ [Deutsch](README.de.md) ｜ [Français](README.fr.md) ｜ [Español](README.es.md) ｜ [Русский](README.ru.md)

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6?style=flat-square&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-3DA639?style=flat-square)
![Portable](https://img.shields.io/badge/Portable-설치%20불필요-FF6F61?style=flat-square)

</div>

<br>

> ### 🧬 3,548 바이트짜리 파일 하나가 전체 분석을 막고 있었다
>
> 원편광이색성 분광기는 데이터를 `.jws` —— **독자 바이너리**로 저장합니다.
> Excel로도, Origin으로도, 흔한 "만능 변환기"로도 열리지 않습니다.
>
> 그래서 형식을 분해했습니다: 앞 `0x740` 바이트 고정 헤더, 그 뒤에 채널 단위로 이어지는 `float32`.
> 열어 놓고 보면 아주 단순합니다.

<br>

<div align="center">
<img src="docs/flow.svg" alt="from binary to curve" width="100%">
</div>

<br>

## 🎯 해결하는 문제

|  | 문제 | 이 프로그램의 방식 |
|:--:|---|---|
| 🧱 | **형식이 블랙박스** | 바이트를 직접 읽음: `0x82` 채널 수, `0x84` 포인트 수, `0x88/0x90/0x98` 범위와 간격, `0xC8` 데이터 크기 |
| 🧪 | **데이터 신뢰성** | 삼중 자기 검증: `데이터 크기 == 채널 × 포인트 × 4`, `0x740 + 데이터 == 파일 크기`, 마지막 파장 재확인 |
| 📉 | **그래프를 다시 그려야 함** | 300 dpi 출력 내장, Times New Roman 눈금, 논문에 바로 사용 |

---

## ✨ 기능

| | 기능 | 설명 |
|:--:|---|---|
| 🖱️ | **드래그 앤 드롭** | 파일을 창에 떨어뜨리면 바로 로드, 폴더를 떨어뜨리면 내부 전체 스캔 |
| 📈 | **인터랙티브 차트** | 드래그 이동 · 휠 확대 · 클릭으로 데이터 포인트 고정 및 값 표시 |
| 📊 | **차트 / 표 두 가지 보기** | 표가 곧 CSV / Excel의 내용, 내보내기 전에 확인 |
| 🎯 | **채널 자동 인식** | 헤더의 축 범위를 읽어 CD / HT / Abs 자동 판별, 하드코딩 아님 |
| 🖼️ | **300 dpi 출력** | 2720 px 폭, **현재 보기 범위** 기준 |
| 📤 | **세 가지 내보내기** | PNG · CSV(Origin 친화) · Excel(첫 행 고정) |

---

## 📸 실제 데이터 출력

<div align="center">
<img src="docs/spectrum.svg" alt="CD spectrum" width="94%">
</div>

<div align="center"><sub>J-820 · 270 → 200 nm · 0.5 nm 간격 · 141 포인트 · (a) CD 스펙트럼　(b) HT 전압과 Abs 이중 축</sub></div>

<br>

---

## 🚀 빠른 시작

### 🅰️ 포터블 버전 · 코딩하지 않는 사용자용

```text
① 폴더 압축 해제
② JWSReader.exe 더블클릭
③ .jws 파일을 창에 드래그
```

```text
JWSReader/
├── JWSReader.exe          <- 실행 파일은 바깥에
├── python314.dll + deps   <- Windows 로더 요구 사항
├── python314._pth
├── runtime/               <- 인터프리터와 의존성은 여기에
├── docs/
└── samples/
```

### 🅱️ 소스 실행 · Python 사용자용

```bash
git clone https://github.com/Songyuanhong-nnn/jws2visual.git
cd jws2visual

python -m pip install pillow openpyxl
python src/jws_viewer.py
```

<sub>UI는 표준 라이브러리 `tkinter`. PyQt도 브라우저 엔진도 필요 없습니다.</sub>

---

## 🖱️ 조작

| 동작 | 효과 |
|:--|:--|
| 파일 / 폴더 드롭 | 로드 후 미리보기 |
| 마우스 이동 | 가장 가까운 데이터 포인트 값 표시 |
| **왼쪽 클릭** | 해당 포인트 고정 (주황 세로선 + 값 상자, 최대 6개) |
| 다시 클릭 | 해당 고정 해제 |
| **드래그** | 좌우 이동 |
| **휠** | 커서 위치를 중심으로 파장축 확대/축소 |
| 오른쪽 클릭 / 더블클릭 | 고정 해제 / 보기 초기화 |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> · <kbd>F5</kbd> · <kbd>Esc</kbd> | 열기 · 다시 그리기 · 창 닫기 |

---

## 📤 내보내기

| 형식 | 설명 |
|:--|:--|
| 🖼️ **PNG** | 300 dpi, 2720 px 폭, 현재 보기 범위 기준 |
| 📄 **CSV** | 탭 구분, UTF-8 BOM. Excel에서 바로, Origin에서 깨짐 없음 |
| 📊 **Excel** | Times New Roman, 첫 행 고정, 숫자 서식 지정됨 |

> [!IMPORTANT]
> "최소 파장"이 하한을 정합니다. **HT가 700 V를 넘으면 데이터를 신뢰할 수 없습니다** — 논문용은 `205`를 권장합니다.

---

## 🧬 지원 형식

**JWS 1.50 원시 형식**만 지원합니다 (매직 `4C 7E 53 20` = `L~S `):

| 오프셋 | 형식 | 의미 |
|:--|:--|:--|
| `0x82` | `uint16` | 채널 수 |
| `0x84` | `int32` | 채널당 포인트 수 |
| `0x88` | `double` | 시작 파장 |
| `0x90` | `double` | 종료 파장 |
| `0x98` | `double` | 간격 |
| `0xC8` | `int64` | 데이터 크기 = 채널 × 포인트 × 4 |
| `0x740` | float32 × n | 데이터, 채널 단위로 연속 |

> [!NOTE]
> 헤더가 `D0 CF 11 E0`(OLE 복합 문서 계열)이면 지원하지 않는다고 명시적으로 알립니다.
> SpectraManager에서 텍스트로 저장하거나 [`jws2txt`](https://pypi.org/project/jws2txt/)를 사용하세요.

---

<div align="center">

### 📄 라이선스

[MIT](LICENSE) © 2026 Banana

<br>

**Made by Banana**

</div>
