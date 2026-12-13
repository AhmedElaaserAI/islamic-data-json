import os
import re
import json
import requests
import xml.etree.ElementTree as ET
from urllib.parse import quote, urlparse, unquote
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

PREACHER_ID = "mustafa_hosny"
PREACHER_NAME_AR = "مصطفى حسني"
PREACHER_NAME_EN = "Mustafa Hosny"

SURAHS = [
    (1, "الفاتحة"), (2, "البقرة"), (3, "آل عمران"), (4, "النساء"), (5, "المائدة"),
    (6, "الأنعام"), (7, "الأعراف"), (8, "الأنفال"), (9, "التوبة"), (10, "يونس"),
    (11, "هود"), (12, "يوسف"), (13, "الرعد"), (14, "إبراهيم"), (15, "الحجر"),
    (16, "النحل"), (17, "الإسراء"), (18, "الكهف"), (19, "مريم"), (20, "طه"),
    (21, "الأنبياء"), (22, "الحج"), (23, "المؤمنون"), (24, "النور"), (25, "الفرقان"),
    (26, "الشعراء"), (27, "النمل"), (28, "القصص"), (29, "العنكبوت"), (30, "الروم"),
    (31, "لقمان"), (32, "السجدة"), (33, "الأحزاب"), (34, "سبأ"), (35, "فاطر"),
    (36, "يس"), (37, "الصافات"), (38, "ص"), (39, "الزمر"), (40, "غافر"),
    (41, "فصلت"), (42, "الشورى"), (43, "الزخرف"), (44, "الدخان"), (45, "الجاثية"),
    (46, "الأحقاف"), (47, "محمد"), (48, "الفتح"), (49, "الحجرات"), (50, "ق"),
    (51, "الذاريات"), (52, "الطور"), (53, "النجم"), (54, "القمر"), (55, "الرحمن"),
    (56, "الواقعة"), (57, "الحديد"), (58, "المجادلة"), (59, "الحشر"), (60, "الممتحنة"),
    (61, "الصف"), (62, "الجمعة"), (63, "المنافقون"), (64, "التغابن"), (65, "الطلاق"),
    (66, "التحريم"), (67, "الملك"), (68, "القلم"), (69, "الحاقة"), (70, "المعارج"),
    (71, "نوح"), (72, "الجن"), (73, "المزمل"), (74, "المدثر"), (75, "القيامة"),
    (76, "الإنسان"), (77, "المرسلات"), (78, "النبأ"), (79, "النازعات"), (80, "عبس"),
    (81, "التكوير"), (82, "الانفطار"), (83, "المطففين"), (84, "الانشقاق"), (85, "البروج"),
    (86, "الطارق"), (87, "الأعلى"), (88, "الغاشية"), (89, "الفجر"), (90, "البلد"),
    (91, "الشمس"), (92, "الليل"), (93, "الضحى"), (94, "الشرح"), (95, "التين"),
    (96, "العلق"), (97, "القدر"), (98, "البينة"), (99, "الزلزلة"), (100, "العاديات"),
    (101, "القارعة"), (102, "التكاثر"), (103, "العصر"), (104, "الهمزة"), (105, "الفيل"),
    (106, "قريش"), (107, "الماعون"), (108, "الكوثر"), (109, "الكافرون"), (110, "النصر"),
    (111, "المسد"), (112, "الإخلاص"), (113, "الفلق"), (114, "الناس")
]

CATEGORIES_META = {
    "quran_reflections": ("سلاسل قرآنية", "Quranic Reflections"),
    "seerah_companions": ("السيرة والصحابة", "Seerah & Companions"),
    "scientific_building": ("بناء علمي", "Scientific & Knowledge Building"),
    "tazkiyah_behavior": ("تزكية وسلوك", "Tazkiyah & Behavior"),
    "classic_series": ("سلاسل كلاسيكية", "Classic Series")
}

SERIES_RULES = [
    ("taammulat_fi_kitab_allah", "تأملات في كتاب الله", "Reflections on the Book of Allah", "quran_reflections",
     ["تأملات في كتاب الله", "تأملات فى كتاب الله", "تأملات قرآنية", "تفسير الآية", "تفسير الاية", "تفسير الآيات", "تفسير الايات", "تفسير سورة"]),
    ("al_hisn", "الحصن", "Al-Hisn", "quran_reflections", ["برنامج الحصن", "سلسلة الحصن", "الحصن -", "الحصن |", "الحصن"]),
    ("kalam_rabbi", "كلام ربي", "Kalam Rabbi", "quran_reflections", ["كلام ربي", "كلام ربى"]),
    ("risalah_min_allah", "رسالة من الله", "A Message from Allah", "quran_reflections", ["رسالة من الله", "رساله من الله"]),

    ("noor_seerah", "نور (السيرة النبوية)", "Noor (Prophetic Biography)", "seerah_companions",
     ["سلسلة نور", "برنامج نور", "نور -", "نور |", "السيرة النبوية", "السيره النبويه"]),
    ("aswiya", "أسوياء", "Aswiya", "seerah_companions", ["أسوياء", "اسوياء"]),
    ("law_kana_baynana", "لو كان بيننا", "If He Were Among Us", "seerah_companions", ["لو كان بيننا"]),
    ("khadaook_faqaloo", "خدعوك فقالوا", "They Deceived You Saying", "seerah_companions", ["خدعوك فقالوا"]),
    ("madrasat_al_hubb", "مدرسة الحب", "School of Love", "seerah_companions", ["مدرسة الحب", "مدرسه الحب", "أحببتك", "احببتك"]),

    ("al_tareeq_asma", "الطريق - شرح أسماء الله الحسنى", "Al-Tareeq: Names of Allah", "scientific_building",
     ["أسماء الله الحسنى", "اسماء الله الحسنى"]),
    ("al_tareeq_riyad", "الطريق - شرح رياض الصالحين", "Al-Tareeq: Riyad as-Salihin", "scientific_building",
     ["رياض الصالحين"]),
    ("al_tareeq_fiqh", "الطريق - الفقه الواضح", "Al-Tareeq: Clear Fiqh", "scientific_building",
     ["الفقه الواضح"]),
    ("al_tareeq_bayan", "الطريق - عنوان البيان", "Al-Tareeq: Unwan Al-Bayan", "scientific_building",
     ["عنوان البيان", "سلسلة الطريق", "مجلس الطريق", "الطريق -"]),

    ("rameem", "رميم", "Rameem", "tazkiyah_behavior", ["رميم"]),
    ("baseer", "بصير", "Baseer", "tazkiyah_behavior", ["بصير"]),
    ("nufoos", "نفوس", "Nufoos", "tazkiyah_behavior", ["نفوس"]),
    ("fiker", "فكر", "Fiker (Think)", "tazkiyah_behavior", ["برنامج فكر", "سلسلة فكر", "فكر -", "فكر |", "فكر مع مصطفى"]),
    ("konoz", "كنوز", "Konoz", "tazkiyah_behavior", ["كنوز"]),
    ("sehr_al_dunya", "سحر الدنيا", "Magic of the World", "tazkiyah_behavior", ["سحر الدنيا"]),
    ("fann_al_hayah", "فن الحياة", "Art of Life", "tazkiyah_behavior", ["فن الحياة", "فن الحياه"]),
    ("al_kanz_al_mafqood", "الكنز المفقود", "The Lost Treasure", "tazkiyah_behavior", ["الكنز المفقود"]),
    ("hayah_bila_tawattur", "حياة بلا توتر", "Life Without Stress", "tazkiyah_behavior", ["حياة بلا توتر", "حياه بلا توتر"]),
    ("thaman_al_rihlah", "ثمن الرحلة", "Price of the Journey", "tazkiyah_behavior", ["ثمن الرحلة", "ثمن الرحله"]),
    ("tareeq_al_tawbah", "طريق التوبة", "Path of Repentance", "tazkiyah_behavior", ["طريق التوبة", "طريق التوبه"]),

    ("ala_abwab_al_fitan", "على أبواب الفتن", "At the Gates of Tribulations", "classic_series",
     ["على أبواب الفتن", "على ابواب الفتن", "أبواب الفتن", "ابواب الفتن"]),
    ("insan_jadeed", "إنسان جديد", "A New Human", "classic_series", ["إنسان جديد", "انسان جديد"]),
    ("ahl_al_jannah", "أهل الجنة", "People of Paradise", "classic_series", ["أهل الجنة", "اهل الجنة", "أهل الجنه", "اهل الجنه"]),
    ("eish_al_lahza", "عيش اللحظة", "Live the Moment", "classic_series", ["عيش اللحظة", "عيش اللحظه"]),
    ("uhibbuka_rabbi", "أحبك ربي", "I Love You My Lord", "classic_series", ["أحبك ربي", "احبك ربي", "أحبك ربى"]),
    ("madrasat_al_hayah", "مدرسة الحياة", "School of Life", "classic_series", ["مدرسة الحياة", "مدرسه الحياه"]),
    ("ommar_al_ard", "عمار الأرض", "Builders of the Earth", "classic_series", ["عمار الأرض", "عمار الارض"]),
    ("al_hubb_fi_zaman_al_jafaf", "الحب في زمن الجفاف", "Love in Times of Drought", "classic_series", ["الحب في زمن الجفاف"]),
]

TARGET_SERIES_QUERIES = [
    "رميم", "تأملات في كتاب الله", "كنوز", "عيش اللحظة", "سحر الدنيا",
    "فن الحياة", "لو كان بيننا", "خدعوك فقالوا", "كلام ربي", "أحبك ربي",
    "الحصن", "بصير", "نفوس", "نور", "أسوياء", "الطريق", "على أبواب الفتن",
    "إنسان جديد", "أهل الجنة", "الكنز المفقود", "مدرسة الحب", "حياة بلا توتر"
]

def norm_ar(text):
    if not text:
        return ""
    text = re.sub(r"[\u064B-\u065F\u0670]", "", str(text))
    text = text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    return text.lower().strip()

NORM_SURAHS = sorted([(num, name, norm_ar(name)) for num, name in SURAHS], key=lambda x: len(x[2]), reverse=True)

def is_excluded(text):
    bad = ["همام", "الرد على", "رد على", "الرد علي", "رد علي", "نقد ", "برواية", "تلاوة "]
    return any(b in str(text) for b in bad)

def is_mustafa_hosny(text):
    t = norm_ar(text)
    return ("مصطفي حسني" in t) or ("mustafa hosny" in t) or ("mustafahosny" in t)

def parse_duration(val):
    if not val:
        return 0
    val = str(val).strip()
    if val.isdigit():
        return int(val)
    parts = [int(p) for p in val.split(":") if p.isdigit()]
    if len(parts) == 3:
        return parts[0]*3600 + parts[1]*60 + parts[2]
    if len(parts) == 2:
        return parts[0]*60 + parts[1]
    return 0

def parse_track_number(val):
    if not val:
        return None
    m = re.search(r"(\d+)", str(val))
    return int(m.group(1)) if m else None

def extract_episode_number(text, fallback_idx=None):
    if not text:
        return fallback_idx
    m = re.search(r"(?:الحلقة|الحلقه|حلقة|حلقه|مجلس|رقم|ep|episode|#)\s*\(?(\d{1,3})\)?", text, re.I)
    if m:
        return int(m.group(1))
    m2 = re.match(r"^\s*\(?(\d{1,3})\)?\s*[-–:.|_]", text)
    if m2:
        return int(m2.group(1))
    for num_str in re.findall(r"\b(\d{1,3})\b", text):
        val = int(num_str)
        if 1 <= val <= 500:
            return val
    return fallback_idx

def clean_filename_title(fname):
    if not fname:
        return ""
    base = os.path.splitext(os.path.basename(unquote(str(fname))))[0]
    base = re.sub(r"[_\-]+", " ", base)
    return re.sub(r"\s+", " ", base).strip()

def is_generic_episode_title(candidate, series_title_ar):
    if not candidate:
        return True
    cleaned = norm_ar(candidate)
    for token in [
        "مصطفي حسني", "mustafa hosny", "mustafahosny", "برنامج", "سلسله",
        "السيره النبويه", "رمضان", "mp3", "m4a", "track", "audio", "file",
        "الحلقه", "حلقه", "مجلس", "الجزء الاول", "الجزء الثاني"
    ]:
        cleaned = cleaned.replace(token, " ")
    ns = norm_ar(re.sub(r"\([^)]*\)", "", series_title_ar))
    if ns:
        cleaned = cleaned.replace(ns, " ")
    cleaned = re.sub(r"[\d\-–—_:|/\\()\[\].,]+", " ", cleaned)
    return len(re.sub(r"\s+", " ", cleaned).strip()) < 2

def resolve_best_episode_title(tag_title, base_name, subtitle, series_title_ar, ep_num):
    if not is_generic_episode_title(tag_title, series_title_ar):
        return tag_title.strip()
    if not is_generic_episode_title(base_name, series_title_ar):
        return base_name.strip()
    if subtitle and len(subtitle.strip()) <= 110 and not is_generic_episode_title(subtitle, series_title_ar):
        return subtitle.strip()
    return f"الحلقة {ep_num} - {series_title_ar}"

def match_series_from_text(text):
    nt = norm_ar(text)
    for sid, tar, ten, cid, kws in SERIES_RULES:
        for kw in kws:
            if norm_ar(kw) in nt:
                return sid, tar, ten, cid
    if "تفسير" in nt or "تاملات" in nt:
        for _, _, n_surah in NORM_SURAHS:
            if f"سوره {n_surah}" in nt:
                return "taammulat_fi_kitab_allah", "تأملات في كتاب الله", "Reflections on the Book of Allah", "quran_reflections"
    return None

def classify_episode(title, channel_or_album="", desc=""):
    for candidate in [title, channel_or_album, desc[:250]]:
        res = match_series_from_text(candidate)
        if res:
            return res
    return "general_reflections", "محاضرات وخواطر متفرقة", "Selected Lectures & Reflections", "tazkiyah_behavior"

def extract_surah_ayah(title, desc=""):
    text = f"{title} {desc[:200]}"
    ntext = norm_ar(text)
    found_surah = None
    for snum, sname, n_sname in NORM_SURAHS:
        if f"سوره {n_sname}" in ntext or f"سورة {sname}" in text:
            found_surah = snum
            break
    if not found_surah:
        return None
    m_range = re.search(r"\((\d+)\s*[-–—]\s*(\d+)\)", text) or re.search(
        r"(?:من|الآيات|الايات)\s*\(?(\d+)\)?\s*(?:إلى|الى|-|–|و)\s*\(?(\d+)\)?", text
    )
    if m_range:
        a1, a2 = int(m_range.group(1)), int(m_range.group(2))
        return found_surah, min(a1, a2), max(a1, a2)
    m_single = re.search(r"(?:الآية|الاية|آية|اية|رقم)\s*\(?(\d+)\)?", text)
    if m_single:
        a = int(m_single.group(1))
        return found_surah, a, a
    return found_surah, 1, 999

def search_itunes_term(term):
    found = []
    try:
        r = requests.get(f"https://itunes.apple.com/search?term={quote(term)}&entity=podcast&limit=20", timeout=15)
        for item in r.json().get("results", []):
            cname = f"{item.get('collectionName', '')} {item.get('artistName', '')}"
            if is_mustafa_hosny(cname) and not is_excluded(cname) and item.get("feedUrl"):
                found.append((item["feedUrl"], item.get("collectionName", "")))
    except Exception:
        pass
    return found

def fetch_all_itunes_feeds():
    terms = ["مصطفى حسني", "Mustafa Hosny"] + [f"{s} مصطفى حسني" for s in TARGET_SERIES_QUERIES]
    feeds = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for fut in as_completed([ex.submit(search_itunes_term, t) for t in terms]):
            for url, cname in fut.result():
                if url not in feeds:
                    feeds[url] = cname
    return feeds

def parse_rss_feed(feed_url, fallback_cname):
    episodes = []
    try:
        r = requests.get(feed_url, timeout=25, headers={"User-Agent": "Mozilla/5.0"})
        root = ET.fromstring(r.content)
        ns = {"itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd"}
        ch_title = (root.findtext("./channel/title") or fallback_cname or "").strip()
        ch_author = (root.findtext("./channel/itunes:author", default="", namespaces=ns) or "").strip()
        if is_excluded(f"{ch_title} {ch_author}"):
            return []
        for item in root.findall(".//item"):
            title = (item.findtext("title") or "").strip()
            if not title or is_excluded(title):
                continue
            enc = item.find("enclosure")
            audio_url = enc.attrib.get("url", "").strip() if enc is not None else ""
            if not audio_url:
                continue
            desc = re.sub(r"<[^>]+>", " ", (item.findtext("description") or "")).strip()
            subtitle = re.sub(r"<[^>]+>", " ", (item.findtext("itunes:subtitle", default="", namespaces=ns) or "")).strip()
            if not subtitle and desc:
                subtitle = desc.split(".")[0].split("\n")[0].strip()
            dur_el = item.find("itunes:duration", ns)
            dur_sec = parse_duration(dur_el.text if dur_el is not None else "")
            pub_date = (item.findtext("pubDate") or "").strip()
            episodes.append({
                "raw_title": title,
                "base_name": clean_filename_title(urlparse(audio_url).path),
                "subtitle": subtitle[:140],
                "track_num": None,
                "channel_title": ch_title,
                "desc": desc[:300],
                "audio_url": audio_url,
                "duration_sec": dur_sec,
                "published_date": pub_date
            })
    except Exception as e:
        print(f"RSS warning ({feed_url}): {e}")
    return episodes

def search_archive_docs(query):
    try:
        r = requests.get("https://archive.org/advancedsearch.php", params={
            "q": query, "fl[]": ["identifier", "title", "creator", "description"], "output": "json", "rows": 100
        }, timeout=20)
        return r.json().get("response", {}).get("docs", [])
    except Exception:
        return []

def fetch_archive_item_episodes(doc):
    ident = doc.get("identifier", "")
    item_title = str(doc.get("title", ""))
    creator = str(doc.get("creator", ""))
    item_desc = str(doc.get("description", ""))
    combined_meta = f"{item_title} {creator} {item_desc} {ident}"
    if is_excluded(combined_meta) or not is_mustafa_hosny(combined_meta):
        return []
    episodes = []
    try:
        meta = requests.get(f"https://archive.org/metadata/{ident}", timeout=18).json()
        m_meta = meta.get("metadata", {})
        full_context = f"{item_title} {m_meta.get('title', '')} {m_meta.get('subject', '')} {item_desc[:200]}"
        if is_excluded(full_context):
            return []
        files = meta.get("files", [])
        mp3s = [f for f in files if f.get("name", "").lower().endswith((".mp3", ".m4a")) and not f.get("name", "").endswith("_vbr.mp3")]
        if not mp3s:
            mp3s = [f for f in files if f.get("name", "").lower().endswith(".mp3")]
        mp3s.sort(key=lambda x: x.get("name", ""))
        for f in mp3s:
            fname = f["name"]
            base_name = clean_filename_title(fname)
            tag_title = str(f.get("title") or "").strip()
            album = str(f.get("album", ""))
            if is_excluded(f"{tag_title} {base_name} {album}"):
                continue
            episodes.append({
                "raw_title": tag_title,
                "base_name": base_name,
                "subtitle": "",
                "track_num": parse_track_number(f.get("track")),
                "channel_title": f"{item_title} {album}".strip(),
                "desc": item_desc[:300],
                "audio_url": f"https://archive.org/download/{ident}/{quote(fname)}",
                "duration_sec": int(float(f.get("length", 0) or 0)),
                "published_date": str(m_meta.get("date", ""))
            })
    except Exception:
        pass
    return episodes

def fetch_all_archive_episodes():
    queries = ['(title:("مصطفى حسني") OR creator:("مصطفى حسني") OR creator:("Mustafa Hosny")) AND mediatype:(audio)'] + [
        f'("{s}") AND ("مصطفى حسني" OR "Mustafa Hosny") AND mediatype:(audio)' for s in TARGET_SERIES_QUERIES
    ]
    docs_by_id = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for docs in ex.map(search_archive_docs, queries):
            for d in docs:
                ident = d.get("identifier")
                if ident and ident not in docs_by_id:
                    docs_by_id[ident] = d
    print(f"Archive.org unique verified candidate collections: {len(docs_by_id)}")
    episodes = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for eps in ex.map(fetch_archive_item_episodes, docs_by_id.values()):
            episodes.extend(eps)
    return episodes

def finalize_series_episodes(series_obj):
    eps = series_obj["episodes"]
    series_title_ar = series_obj["title_ar"]
    for ep in eps:
        ep["_sort_num"] = (
            ep.get("track_num")
            or extract_episode_number(ep.get("raw_title", ""))
            or extract_episode_number(ep.get("base_name", ""))
            or 999999
        )
    eps.sort(key=lambda x: (x["_sort_num"], x.get("base_name", ""), x.get("raw_title", "")))
    for idx, ep in enumerate(eps, start=1):
        ep_num = ep["_sort_num"] if ep["_sort_num"] != 999999 else idx
        ep["episode_number"] = ep_num
        ep["title_ar"] = resolve_best_episode_title(
            ep.get("raw_title", ""), ep.get("base_name", ""), ep.get("subtitle", ""), series_title_ar, ep_num
        )
    counts = Counter(norm_ar(ep["title_ar"]) for ep in eps)
    used_norm_titles = set()
    for idx, ep in enumerate(eps, start=1):
        nt = norm_ar(ep["title_ar"])
        if counts[nt] > 1 or is_generic_episode_title(ep["title_ar"], series_title_ar):
            ep_num = ep["episode_number"]
            bname = ep.get("base_name", "")
            if bname and not is_generic_episode_title(bname, series_title_ar) and norm_ar(bname) not in used_norm_titles:
                ep["title_ar"] = f"الحلقة {ep_num} - {bname}"
            else:
                ep["title_ar"] = f"الحلقة {ep_num} - {series_title_ar}"
            if norm_ar(ep["title_ar"]) in used_norm_titles:
                ep["title_ar"] = f"الحلقة {idx} - {series_title_ar} ({bname or idx})"
        used_norm_titles.add(norm_ar(ep["title_ar"]))
    series_obj["episodes"] = [{
        "episode_number": ep["episode_number"],
        "title_ar": ep["title_ar"],
        "audio_url": ep["audio_url"],
        "duration_sec": ep["duration_sec"],
        "published_date": ep["published_date"]
    } for ep in eps]

def update_repo_docs(total_cats, total_series, total_eps, total_taammulat):
    if os.path.exists("manifest.json"):
        with open("manifest.json", "r", encoding="utf-8") as f:
            m = json.load(f)
        m["version"] = "1.2.0"
        m.setdefault("endpoints", {})
        m["endpoints"]["preachers_index"] = "audio/preachers/index.json"
        m["endpoints"]["mustafa_hosny_series"] = "audio/preachers/mustafa_hosny.json"
        m["endpoints"]["mustafa_hosny_taammulat"] = "audio/tafsir/mustafa_hosny_taammulat.json"
        with open("manifest.json", "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, indent=2)

    section = (
        f"\n\n## Preachers & Islamic Audio Series (Mustafa Hosny - v1.2.0)\n"
        f"- **Preachers Index**: `https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/audio/preachers/index.json`\n"
        f"- **Mustafa Hosny Categorized Series ({total_eps} episodes across {total_cats} categories & {total_series} series)**: "
        f"`https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/audio/preachers/mustafa_hosny.json`\n"
        f"- **Mustafa Hosny Ayah-Mapped Quran Reflections ({total_taammulat} entries)**: "
        f"`https://cdn.jsdelivr.net/gh/AhmedElaaserAI/islamic-data-json@main/audio/tafsir/mustafa_hosny_taammulat.json`\n"
    )
    for fn in ["llms.txt", "README.md"]:
        if os.path.exists(fn):
            txt = open(fn, "r", encoding="utf-8").read()
            txt = re.sub(r"\n*## Preachers & Islamic Audio Series[\s\S]*$", "", txt)
            with open(fn, "w", encoding="utf-8") as f:
                f.write(txt + section)

    if os.path.exists("docs/index.html"):
        html = open("docs/index.html", "r", encoding="utf-8").read()
        html = re.sub(r"<section id=\"mustafa-hosny-api\"[\s\S]*?</section>\s*", "", html)
        card = (
            f'<section id="mustafa-hosny-api" style="max-width:900px;margin:2rem auto;padding:1.5rem;border:1px solid #d1d5db;border-radius:12px;font-family:system-ui,sans-serif;">\n'
            f'  <h2>🎙️ Preachers &amp; Audio Series API (Mustafa Hosny — v1.2.0)</h2>\n'
            f'  <p>Hierarchical catalog ({total_cats} Categories &rarr; {total_series} Series &rarr; {total_eps} Episodes) + {total_taammulat} Ayah-mapped Quran Reflections:</p>\n'
            f'  <ul>\n'
            f'    <li><code>audio/preachers/index.json</code></li>\n'
            f'    <li><code>audio/preachers/mustafa_hosny.json</code></li>\n'
            f'    <li><code>audio/tafsir/mustafa_hosny_taammulat.json</code></li>\n'
            f'  </ul>\n'
            f'</section>\n</body>'
        )
        if "</body>" in html:
            html = html.replace("</body>", card)
            with open("docs/index.html", "w", encoding="utf-8") as f:
                f.write(html)

def main():
    feeds = fetch_all_itunes_feeds()
    print(f"Discovered {len(feeds)} official Mustafa Hosny podcast RSS feeds.")
    raw_eps = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for fut in as_completed([ex.submit(parse_rss_feed, url, cname) for url, cname in feeds.items()]):
            raw_eps.extend(fut.result())
    raw_eps.extend(fetch_all_archive_episodes())

    seen_urls = set()
    series_map = {}
    for ep in raw_eps:
        url_key = ep["audio_url"].split("?")[0].strip()
        if not url_key or url_key in seen_urls:
            continue
        seen_urls.add(url_key)
        sid, tar, ten, cid = classify_episode(
            f"{ep.get('raw_title', '')} {ep.get('base_name', '')}", ep.get("channel_title", ""), ep.get("desc", "")
        )
        if sid not in series_map:
            series_map[sid] = {"id": sid, "title_ar": tar, "title_en": ten, "category_id": cid, "episodes": []}
        series_map[sid]["episodes"].append(ep)

    taammulat_entries = []
    for sid, s_obj in series_map.items():
        finalize_series_episodes(s_obj)
        deduped, seen_titles = [], set()
        for ep in s_obj["episodes"]:
            tkey = norm_ar(ep["title_ar"])
            if tkey not in seen_titles:
                seen_titles.add(tkey)
                deduped.append(ep)
        s_obj["episodes"] = deduped
        if sid == "taammulat_fi_kitab_allah":
            for ep in s_obj["episodes"]:
                parsed = extract_surah_ayah(ep["title_ar"])
                if parsed:
                    snum, a1, a2 = parsed
                    taammulat_entries.append({
                        "surah": snum, "ayah_start": a1, "ayah_end": a2,
                        "episode_number": ep["episode_number"], "title_ar": ep["title_ar"],
                        "audio_url": ep["audio_url"], "duration_sec": ep["duration_sec"]
                    })

    categories_out, total_series, total_episodes = [], 0, 0
    for cid, (ctitle_ar, ctitle_en) in CATEGORIES_META.items():
        cat_series = []
        for s in series_map.values():
            if s["category_id"] == cid and s["episodes"]:
                cat_series.append({
                    "id": s["id"], "title_ar": s["title_ar"], "title_en": s["title_en"],
                    "episode_count": len(s["episodes"]), "episodes": s["episodes"]
                })
                total_series += 1
                total_episodes += len(s["episodes"])
        if cat_series:
            cat_series.sort(key=lambda x: x["episode_count"], reverse=True)
            categories_out.append({
                "id": cid, "title_ar": ctitle_ar, "title_en": ctitle_en,
                "series_count": len(cat_series), "series": cat_series
            })

    preacher_doc = {
        "preacher": {
            "id": PREACHER_ID, "name_ar": PREACHER_NAME_AR, "name_en": PREACHER_NAME_EN,
            "bio_ar": "داعية إسلامي مصري، يقدم برامج وسلاسل في تدبر القرآن الكريم والسيرة النبوية وتزكية النفس",
            "total_categories": len(categories_out), "total_series": total_series, "total_episodes": total_episodes
        },
        "categories": categories_out
    }
    taammulat_entries.sort(key=lambda x: (x["surah"], x["ayah_start"], x["episode_number"]))
    taammulat_doc = {
        "metadata": {
            "id": "mustafa_hosny_taammulat", "preacher_id": PREACHER_ID, "preacher_ar": PREACHER_NAME_AR,
            "series_ar": "تأملات في كتاب الله",
            "covered_surahs": sorted(list({e["surah"] for e in taammulat_entries})),
            "total_entries": len(taammulat_entries)
        },
        "entries": taammulat_entries
    }
    index_doc = {
        "version": "1.2.0",
        "preachers": [{
            "id": PREACHER_ID, "name_ar": PREACHER_NAME_AR, "name_en": PREACHER_NAME_EN,
            "file": "audio/preachers/mustafa_hosny.json",
            "taammulat_file": "audio/tafsir/mustafa_hosny_taammulat.json",
            "total_categories": len(categories_out), "total_series": total_series, "total_episodes": total_episodes
        }]
    }

    os.makedirs("audio/preachers", exist_ok=True)
    os.makedirs("audio/tafsir", exist_ok=True)
    with open("audio/preachers/index.json", "w", encoding="utf-8") as f:
        json.dump(index_doc, f, ensure_ascii=False, indent=2)
    with open("audio/preachers/mustafa_hosny.json", "w", encoding="utf-8") as f:
        json.dump(preacher_doc, f, ensure_ascii=False, indent=2)
    with open("audio/tafsir/mustafa_hosny_taammulat.json", "w", encoding="utf-8") as f:
        json.dump(taammulat_doc, f, ensure_ascii=False, indent=2)

    update_repo_docs(len(categories_out), total_series, total_episodes, len(taammulat_entries))
    print(f"DONE -> Categories: {len(categories_out)}, Series: {total_series}, Episodes: {total_episodes}, Taammulat: {len(taammulat_entries)}")

if __name__ == "__main__":
    main()
