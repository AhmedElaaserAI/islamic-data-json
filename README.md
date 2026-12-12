# `islamic-data-json` — All-in-One Islamic Datasets & CDN API

[![Validate Islamic Data JSON](https://github.com/AhmedElaaserAI/islamic-data-json/actions/workflows/validate.yml/badge.svg)](https://github.com/AhmedElaaserAI/islamic-data-json/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![UTF-8 Verified](https://img.shields.io/badge/Encoding-UTF--8%20No%20BOM-blue.svg)](#)
[![Mushaf Pages](https://img.shields.io/badge/Madinah%20Mushaf-604%20Pages-amber.svg)](mushaf/pages-map.json)
[![Audio Reciters](https://img.shields.io/badge/Audio%20Reciters-56%20Verified-teal.svg)](audio/RECITERS.md)
[![Hisn al-Muslim](https://img.shields.io/badge/Hisn%20al--Muslim-132%20Chapters-green.svg)](adhkar/hisn-almuslim.json)
[![jsDelivr CDN](https://img.shields.io/badge/CDN-jsDelivr%20Ready-orange.svg)](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/manifest.json)

A comprehensive, clean, normalized, **UTF-8 (no BOM)** open-source Islamic developer dataset—ready for web, mobile (Flutter / React Native / iOS / Android), and AI applications with **zero API keys** via **jsDelivr CDN**.

- **Interactive Live Explorer:** https://AhmedElaaserAI.github.io/islamic-data-json/
- **Root Manifest:** [`manifest.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/manifest.json)
- **AI Discovery Spec:** [`llms.txt`](llms.txt) &bull; [`llms-full.txt`](llms-full.txt)

---

## Included Datasets

| Dataset | Scope | Location | jsDelivr CDN Entry Point |
| :--- | :--- | :--- | :--- |
| **Arabic Quran Tafsirs** | 6 Essential Books (114 surahs, 6,236 ayahs each; full + per-surah) | `tafsir/` | [`tafsir/surah/ar_mukhtasar/1.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/surah/ar_mukhtasar/1.json) |
| **Ayah-by-Ayah Quran Audio** | 56 Verified Reciters (Hafs & Warsh, HTTP 200 verified for all 6,236 ayahs) | `audio/` | [`audio/reciters.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/audio/reciters.json) |
| **Madinah Mushaf Pages** | 604 PNG Pages (`1200x1941`) + Surah/Ayah/Juz Map | `mushaf/` | [`mushaf/pages-map.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/mushaf/pages-map.json) |
| **Hisn al-Muslim Adhkar** | 132 Chapters, 267 Adhkar with repetition counts & references | `adhkar/` | [`adhkar/hisn-almuslim.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/adhkar/hisn-almuslim.json) |

---

## jsDelivr CDN Endpoints Catalog

### 1. Arabic Quran Tafsirs (6 Books)

| ID | Arabic Title | English Title | Author / Institution | Per-Surah CDN | Full Book CDN |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ar_mukhtasar` | المختصر في التفسير | Al-Mukhtasar fi Tafsir al-Quran | مركز تفسير للدراسات القرآنية | [`.../surah/ar_mukhtasar/{1..114}.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/surah/ar_mukhtasar/1.json) | [`.../full/ar_mukhtasar.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/full/ar_mukhtasar.json) |
| `ar_muyassar` | التفسير الميسر | Al-Tafsir al-Muyassar | مجمع الملك فهد لطباعة المصحف الشريف | [`.../surah/ar_muyassar/{1..114}.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/surah/ar_muyassar/1.json) | [`.../full/ar_muyassar.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/full/ar_muyassar.json) |
| `ar_saadi` | تفسير السعدي | Tafsir al-Sa'di | الشيخ عبد الرحمن بن ناصر السعدي | [`.../surah/ar_saadi/{1..114}.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/surah/ar_saadi/1.json) | [`.../full/ar_saadi.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/full/ar_saadi.json) |
| `ar_jalalayn` | تفسير الجلالين | Tafsir al-Jalalayn | المحلي والسيوطي | [`.../surah/ar_jalalayn/{1..114}.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/surah/ar_jalalayn/1.json) | [`.../full/ar_jalalayn.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/full/ar_jalalayn.json) |
| `ar_ibn_kathir` | تفسير ابن كثير | Tafsir Ibn Kathir | الحافظ ابن كثير | [`.../surah/ar_ibn_kathir/{1..114}.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/surah/ar_ibn_kathir/1.json) | [`.../full/ar_ibn_kathir.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/full/ar_ibn_kathir.json) |
| `ar_wasit` | التفسير الوسيط | Al-Tafsir al-Wasit | الشيخ محمد سيد طنطاوي | [`.../surah/ar_wasit/{1..114}.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/surah/ar_wasit/1.json) | [`.../full/ar_wasit.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/full/ar_wasit.json) |
| `ar_shaarawy` | تفسير الشعراوي (خواطر الشعراوي) | Tafsir Al-Shaarawy (Khawatir) | الشيخ محمد متولي الشعراوي | [`.../surah/ar_shaarawy/{surah}.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/surah/ar_shaarawy/1.json) | [`.../full/ar_shaarawy.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/tafsir/full/ar_shaarawy.json) |

### 2. Ayah-by-Ayah Quran Audio & Al-Shaarawy Audio Tafsir (`audio/`)
- **Master Reciters Catalog:** `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/audio/reciters.json`
- **Per-Reciter 6,236-Ayah Map:** `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/audio/reciters/{reciter_id}.json`
- **Full Verified Directory (56 Reciters):** See [`audio/RECITERS.md`](audio/RECITERS.md) (includes Alafasy, Abdul Basit Murattal/Mujawwad/Warsh, Minshawi Murattal/Mujawwad/Muallim, Husary Murattal/Mujawwad/Muallim, Maher Al-Muaiqly, Sudais, Shuraym, Yasser Al-Dosari, Nasser Al-Qatami, Saad Al-Ghamdi, Shatri, Ajmy, Hani Ar-Rifai, Muhammad Ayyub, Muhammad Jibreel, Ali Jaber, Hudhaify, Fares Abbad, Basfar, Juhany, Bukhatir, Ayman Sowaid, and Warsh reciters).
- **Al-Shaarawy Audio Episodes Catalog (`87` Surahs, `1,117` Episodes):** `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/audio/tafsir/ar_shaarawy_episodes.json`
- **Al-Shaarawy AI-Aligned Ayah Timestamps (`start_sec` / `end_sec`):** `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/audio/tafsir/ar_shaarawy_timestamps.json` (reproducible & extendable via [`scripts/build_shaarawy_timestamps.py`](scripts/build_shaarawy_timestamps.py))

### 3. Madinah Mushaf (`mushaf/`)
- **Page Image (`1`..`604`):** `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/mushaf/madinah-pages/{1..604}.png`
- **Pages Metadata Map:** `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/mushaf/pages-map.json`

### 4. Hisn al-Muslim (`adhkar/`)
- **Complete Book:** `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/adhkar/hisn-almuslim.json`
- **Categories Index:** `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/adhkar/categories.json`

---

## Unified TypeScript Interfaces

```ts
export interface TafsirDocument {
  metadata: {
    id: string;
    name_ar: string;
    name_en: string;
    author_ar: string;
    author_en: string;
    level: "concise" | "intermediate" | "comprehensive";
    total_surahs: 114;
    total_ayahs: number;
    surah?: number;
  };
  ayahs: Array<{ id: number; surah: number; ayah: number; text: string }>;
}

export interface HisnAlMuslimDocument {
  metadata: {
    id: "hisn_almuslim";
    name_ar: string;
    name_en: string;
    author_ar: string;
    author_en: string;
    total_categories: number;
    total_items: number;
  };
  categories: Array<{
    id: number;
    title_ar: string;
    items: Array<{ id: number; text_ar: string; count: number; reference: string }>;
  }>;
}
```

---

## Quick Integration Snippets

### JavaScript / TypeScript
```ts
const CDN = "https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main";

const tafsir = await fetch(`${CDN}/tafsir/surah/ar_mukhtasar/1.json`).then(r => r.json());
const reciters = await fetch(`${CDN}/audio/reciters.json`).then(r => r.json());
const mushafMap = await fetch(`${CDN}/mushaf/pages-map.json`).then(r => r.json());
const hisn = await fetch(`${CDN}/adhkar/hisn-almuslim.json`).then(r => r.json());
```

### Flutter / Dart
```dart
import 'dart:convert';
import 'package:http/http.dart' as http;

const cdn = 'https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main';

Future<Map<String, dynamic>> fetchSurahTafsir(String bookId, int surah) async {
  final res = await http.get(Uri.parse('$cdn/tafsir/surah/$bookId/$surah.json'));
  return jsonDecode(utf8.decode(res.bodyBytes));
}

String madinahPageImageUrl(int page) => '$cdn/mushaf/madinah-pages/$page.png';
```

### Python
```python
import requests

CDN = "https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main"
tafsir = requests.get(f"{CDN}/tafsir/surah/ar_muyassar/1.json", timeout=15).json()
alafasy = requests.get(f"{CDN}/audio/reciters/ar_alafasy.json", timeout=15).json()
adhkar = requests.get(f"{CDN}/adhkar/hisn-almuslim.json", timeout=15).json()
```

---

## Scholarly Attribution & Upstream Credits

- **King Fahd Glorious Quran Printing Complex** (مجمع الملك فهد لطباعة المصحف الشريف) — *Al-Tafsir al-Muyassar* & Madinah Mushaf edition.
- **Tafsir Center for Quranic Studies** (مركز تفسير للدراسات القرآنية) — *Al-Mukhtasar fi Tafsir al-Quran*.
- **Sheikh Sa'id bin Ali bin Wahf Al-Qahtani** — *Hisn al-Muslim*.
- **Upstream Open-Source Datasets:** `meibassam/Quran-Data-JSON`, `abdalrhmanreda/islamic-data-assets`, `rn0x/Adhkar-json`, `GovarJabbar/Quran-PNG`, `alquran.cloud`, and `everyayah.com`.

---

<div dir="rtl">

## موسوعة البيانات الإسلامية الموحدة للمطورين (`islamic-data-json`)

مستودع مفتوح المصدر وموحّد بترميز (`UTF-8` بدون `BOM`) يجمع أهم البيانات الإسلامية للمطورين عبر شبكة (`jsDelivr CDN`) مجاناً وبدون مفاتيح (`API Keys`):

1. **7 كتب تفسير عربية (`tafsir/`):** المختصر في التفسير، التفسير الميسر، تفسير السعدي، تفسير الجلالين، تفسير ابن كثير، التفسير الوسيط لطنطاوي (`6,236` آية لكل كتاب)، بالإضافة إلى **تفسير الشعراوي (خواطر الشعراوي)** (`61` سورة و`4,610` آية) — متوفرة ككتب كاملة ومقسمة بالسور.
2. **تلاوات القرآن آية بآية لـ 56 قارئاً + خواطر الشعراوي الصوتية (`audio/`):** تلاوات حفص وورش مع فهرس حلقات تفسير الشعراوي (`87` سورة و`1,117` حلقة من `archive.org`) وفهرس التوقيتات الزمنية بالآية (`start_sec` / `end_sec`) عبر (`faster-whisper` + `rapidfuzz`).
3. **صفحات مصحف المدينة النبوية (`mushaf/`):** جميع الصفحات الـ `604` بصيغة (`PNG`) محسّنة مع ملف فهرسة (`pages-map.json`) يربط كل صفحة بالسورة والآية والجزء.
4. **كتاب حصن المسلم كاملاً (`adhkar/`):** `132` باباً و`267` ذكراً بالتشكيل وعدد التكرار والمصدر.

- **واجهة التجربة الحية:** https://AhmedElaaserAI.github.io/islamic-data-json/
- **ملف الفهرس الشامل:** [`manifest.json`](https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/manifest.json)

</div>


## Preachers & Islamic Audio Series (Mustafa Hosny - v1.2.0)
- **Preachers Index**: `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/audio/preachers/index.json`
- **Mustafa Hosny Categorized Series (1,479 episodes across 5 categories & 17 series)**: `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/audio/preachers/mustafa_hosny.json`
- **Mustafa Hosny Ayah-Mapped Quran Reflections (?????? ?? ???? ????)**: `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/audio/tafsir/mustafa_hosny_taammulat.json`
