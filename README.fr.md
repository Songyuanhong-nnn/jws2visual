<div align="center">

<img src="docs/banner.svg" alt="jws2visual" width="100%">

# jws2visual

**Transformer un binaire JASCO `.jws` en une courbe à regarder, à manipuler et à publier.**

[简体中文](README.md) ｜ [繁體中文](README.zh-TW.md) ｜ [English](README.en.md) ｜ [日本語](README.ja.md) ｜ [한국어](README.ko.md) ｜ [Deutsch](README.de.md) ｜ [Français](README.fr.md) ｜ [Español](README.es.md) ｜ [Русский](README.ru.md)

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6?style=flat-square&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-3DA639?style=flat-square)
![Portable](https://img.shields.io/badge/Portable-sans%20installation-FF6F61?style=flat-square)

</div>

<br>

> ### 🧬 Un fichier de 3 548 octets bloquait toute la chaîne d'analyse
>
> Un spectropolarimètre dichroïque circulaire enregistre en `.jws` — un **format binaire propriétaire**.
> Excel ne l'ouvre pas. Origin non plus. La plupart des « convertisseurs universels » échouent aussi.
>
> J'ai donc démonté le format : un en-tête fixe de `0x740` octets, puis des `float32`
> rangés canal par canal. Une fois ouvert, tout devient simple.

<br>

<div align="center">
<img src="docs/flow.svg" alt="from binary to curve" width="100%">
</div>

<br>

## 🎯 Le problème résolu

|  | Problème | La réponse |
|:--:|---|---|
| 🧱 | **Le format est une boîte noire** | Lecture directe des octets : `0x82` canaux, `0x84` points, `0x88/0x90/0x98` plage et pas, `0xC8` taille des données |
| 🧪 | **Les données sont-elles fiables ?** | Triple auto-vérification : `données == canaux × points × 4`, `0x740 + données == taille du fichier`, contrôle de la dernière longueur d'onde |
| 📉 | **Les figures sont à refaire** | Export 300 dpi intégré, graduations Times New Roman, prêt pour publication |

---

## ✨ Fonctionnalités

| | Fonction | Détails |
|:--:|---|---|
| 🖱️ | **Glisser-déposer** | Déposez un `.jws` dans la fenêtre ; déposez un dossier pour charger tous les fichiers |
| 📈 | **Graphique interactif** | Glisser pour déplacer · molette pour zoomer · clic pour ancrer un point et lire les valeurs |
| 📊 | **Vues graphique et tableau** | Le tableau est exactement le contenu de CSV / Excel |
| 🎯 | **Détection automatique des canaux** | Les plages d'axes de l'en-tête décident CD / HT / Abs — rien n'est codé en dur |
| 🖼️ | **Figures 300 dpi** | 2720 px de large, exportées pour la **zone affichée** |
| 📤 | **Trois exports** | PNG · CSV (compatible Origin) · Excel (en-tête figé) |

---

## 📸 Généré à partir de données réelles

<div align="center">
<img src="docs/spectrum.svg" alt="CD spectrum" width="94%">
</div>

<div align="center"><sub>J-820 · 270 → 200 nm · pas de 0,5 nm · 141 points · (a) spectre DC　(b) tension HT et Abs sur deux axes</sub></div>

<br>

---

## 🚀 Démarrage rapide

### 🅰️ Version portable · sans coder

```text
1. Décompresser le dossier
2. Double-cliquer sur JWSReader.exe
3. Déposer un .jws dans la fenêtre
```

```text
JWSReader/
├── JWSReader.exe          <- le programme est à l'extérieur
├── python314.dll + deps   <- exigé par le chargeur Windows
├── python314._pth
├── runtime/               <- interpréteur et dépendances, regroupés
├── docs/
└── samples/
```

### 🅱️ Depuis les sources · pour les utilisateurs Python

```bash
git clone https://github.com/Songyuanhong-nnn/jws2visual.git
cd jws2visual

python -m pip install pillow openpyxl
python src/jws_viewer.py
```

<sub>L'interface utilise `tkinter` de la bibliothèque standard — ni PyQt ni moteur de navigateur.</sub>

---

## 🖱️ Commandes

| Action | Effet |
|:--|:--|
| Déposer fichier / dossier | Charger et prévisualiser |
| Déplacer la souris | Affiche le point de données le plus proche avec toutes les valeurs |
| **Clic gauche** | Ancrer ce point (ligne orange + boîte de valeurs, 6 max.) |
| Cliquer à nouveau | Retirer l'ancrage |
| **Glisser** | Déplacer horizontalement |
| **Molette** | Zoomer l'axe des longueurs d'onde autour du curseur |
| Clic droit / double-clic | Effacer les ancrages / réinitialiser la vue |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> · <kbd>F5</kbd> · <kbd>Échap</kbd> | Ouvrir · Redessiner · Fermer la boîte |

---

## 📤 Export

| Format | Détails |
|:--|:--|
| 🖼️ **PNG** | 300 dpi, 2720 px de large, zone affichée |
| 📄 **CSV** | Séparé par tabulations, UTF-8 BOM — s'ouvre dans Excel, s'importe dans Origin sans mojibake |
| 📊 **Excel** | Times New Roman, en-tête figé, formats numériques prédéfinis |

> [!IMPORTANT]
> « Longueur d'onde minimale » fixe la borne basse. **Au-delà de 700 V de HT, les données ne sont plus fiables** — utiliser `205` pour les figures.

---

## 🧬 Format pris en charge

Uniquement le **format brut JWS 1.50** (magic `4C 7E 53 20` = `L~S `) :

| Offset | Type | Signification |
|:--|:--|:--|
| `0x82` | `uint16` | nombre de canaux |
| `0x84` | `int32` | points par canal |
| `0x88` | `double` | longueur d'onde initiale |
| `0x90` | `double` | longueur d'onde finale |
| `0x98` | `double` | pas |
| `0xC8` | `int64` | taille = canaux × points × 4 |
| `0x740` | float32 × n | données, canal par canal |

> [!NOTE]
> Si l'en-tête commence par `D0 CF 11 E0` (document composé OLE), le programme le signale
> explicitement. Enregistrez alors en texte avec SpectraManager, ou utilisez
> [`jws2txt`](https://pypi.org/project/jws2txt/).

---

<div align="center">

### 📄 Licence

[MIT](LICENSE) © 2026 Banana

<br>

**Made by Banana**

</div>
