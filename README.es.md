<div align="center">

<img src="docs/banner.svg" alt="jws2visual" width="100%">

# jws2visual

**Convertir un binario JASCO `.jws` en una curva que se puede mirar, arrastrar y publicar.**

[简体中文](README.md) ｜ [繁體中文](README.zh-TW.md) ｜ [English](README.en.md) ｜ [日本語](README.ja.md) ｜ [한국어](README.ko.md) ｜ [Deutsch](README.de.md) ｜ [Français](README.fr.md) ｜ [Español](README.es.md) ｜ [Русский](README.ru.md)

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6?style=flat-square&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-3DA639?style=flat-square)
![Portable](https://img.shields.io/badge/Portable-sin%20instalaci%C3%B3n-FF6F61?style=flat-square)

</div>

<br>

> ### 🧬 Un archivo de 3.548 bytes bloqueaba todo el análisis
>
> Un espectropolarímetro de dicroísmo circular guarda en `.jws` — un **binario propietario**.
> Excel no lo abre. Origin tampoco. La mayoría de los «conversores universales» fallan igual.
>
> Así que desarmé el formato: cabecera fija de `0x740` bytes y luego `float32`
> ordenados por canal. Una vez abierto, todo es simple.

<br>

<div align="center">
<img src="docs/flow.svg" alt="from binary to curve" width="100%">
</div>

<br>

## 🎯 Qué resuelve

|  | Problema | La solución |
|:--:|---|---|
| 🧱 | **El formato es una caja negra** | Lectura directa de bytes: `0x82` canales, `0x84` puntos, `0x88/0x90/0x98` rango y paso, `0xC8` tamaño de datos |
| 🧪 | **¿Los datos son fiables?** | Triple autovalidación: `datos == canales × puntos × 4`, `0x740 + datos == tamaño del archivo`, comprobación de la última longitud de onda |
| 📉 | **Hay que rehacer las figuras** | Exportación 300 dpi integrada, escalas Times New Roman, lista para publicar |

---

## ✨ Funciones

| | Función | Detalles |
|:--:|---|---|
| 🖱️ | **Arrastrar y soltar** | Suelta un `.jws` en la ventana; suelta una carpeta para cargar todos los archivos |
| 📈 | **Gráfico interactivo** | Arrastrar para desplazar · rueda para ampliar · clic para anclar un punto y leer sus valores |
| 📊 | **Vista de gráfico y de tabla** | La tabla es exactamente el contenido de CSV / Excel |
| 🎯 | **Detección automática de canales** | Los rangos de los ejes de la cabecera deciden CD / HT / Abs — nada está fijado |
| 🖼️ | **Figuras de 300 dpi** | 2720 px de ancho, exportadas para el **rango visible** |
| 📤 | **Tres exportaciones** | PNG · CSV (compatible con Origin) · Excel (cabecera fija) |

---

## 📸 Generado con datos reales

<div align="center">
<img src="docs/spectrum.svg" alt="CD spectrum" width="94%">
</div>

<div align="center"><sub>J-820 · 270 → 200 nm · paso de 0,5 nm · 141 puntos · (a) espectro de DC　(b) tensión HT y Abs en doble eje</sub></div>

<br>

---

## 🚀 Inicio rápido

### 🅰️ Versión portable · sin programar

```text
1. Descomprimir la carpeta
2. Doble clic en JWSReader.exe
3. Arrastrar un .jws a la ventana
```

```text
JWSReader/
├── JWSReader.exe          <- el programa está fuera
├── python314.dll + deps   <- requerido por el cargador de Windows
├── python314._pth
├── runtime/               <- intérprete y dependencias, agrupados
├── docs/
└── samples/
```

### 🅱️ Desde el código · para usuarios de Python

```bash
git clone https://github.com/Songyuanhong-nnn/jws2visual.git
cd jws2visual

python -m pip install pillow openpyxl
python src/jws_viewer.py
```

<sub>La interfaz usa `tkinter` de la biblioteca estándar — sin PyQt ni motor de navegador.</sub>

---

## 🖱️ Controles

| Acción | Efecto |
|:--|:--|
| Soltar archivo / carpeta | Cargar y previsualizar |
| Mover el ratón | Muestra el punto más cercano con todos sus valores |
| **Clic izquierdo** | Anclar ese punto (línea naranja + caja de valores, máx. 6) |
| Clic de nuevo | Quitar el anclaje |
| **Arrastrar** | Desplazar horizontalmente |
| **Rueda** | Ampliar el eje de longitudes de onda alrededor del cursor |
| Clic derecho / doble clic | Borrar anclajes / restablecer vista |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> · <kbd>F5</kbd> · <kbd>Esc</kbd> | Abrir · Redibujar · Cerrar diálogo |

---

## 📤 Exportación

| Formato | Detalles |
|:--|:--|
| 🖼️ **PNG** | 300 dpi, 2720 px de ancho, rango visible |
| 📄 **CSV** | Separado por tabuladores, UTF-8 BOM — se abre en Excel y se importa en Origin sin caracteres corruptos |
| 📊 **Excel** | Times New Roman, cabecera fija, formatos numéricos definidos |

> [!IMPORTANT]
> «Longitud de onda mínima» fija el límite inferior. **Por encima de 700 V de HT los datos no son fiables** — usa `205` para figuras.

---

## 🧬 Formato compatible

Solo el **formato bruto JWS 1.50** (magic `4C 7E 53 20` = `L~S `):

| Offset | Tipo | Significado |
|:--|:--|:--|
| `0x82` | `uint16` | número de canales |
| `0x84` | `int32` | puntos por canal |
| `0x88` | `double` | longitud de onda inicial |
| `0x90` | `double` | longitud de onda final |
| `0x98` | `double` | paso |
| `0xC8` | `int64` | tamaño = canales × puntos × 4 |
| `0x740` | float32 × n | datos, por canal |

> [!NOTE]
> Si la cabecera empieza por `D0 CF 11 E0` (documento compuesto OLE), el programa lo indica
> explícitamente. Guarda como texto con SpectraManager o usa
> [`jws2txt`](https://pypi.org/project/jws2txt/).

---

<div align="center">

### 📄 Licencia

[MIT](LICENSE) © 2026 Banana

<br>

**Made by Banana**

</div>
