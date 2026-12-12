import os
import re
import json
import time
import requests
import xml.etree.ElementTree as ET
from urllib.parse import quote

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
    # (series_id, title_ar, title_en, category_id, keywords)
    ("taammulat_fi_kitab_allah", "تأملات في كتاب الله", "Reflections on the Book of Allah", "quran_reflections",
     ["تأملات في كتاب الله", "تفسير الآية", "تفسير الاية", "تفسير الآيات", "تفسير الايات"]),
    ("al_hisn", "الحصن", "Al-Hisn", "quran_reflections", ["الحصن", "حصن"]),
    ("noor_seerah", "نور (السيرة النبوية)", "Noor (Prophetic Biography)", "seerah_companions", ["سلسلة نور", "نور -", "السيرة النبوية"]),
    ("aswiya", "أسوياء", "Aswiya", "seerah_companions", ["أسوياء", "اسوياء"]),
    ("al_tareeq_asma", "الطريق - أسماء الله الحسنى", "Al-Tareeq: Names of Allah", "scientific_building", ["أسماء الله الحسنى", "اسماء الله الحسنى"]),
    ("al_tareeq_riyad", "الطريق - رياض الصالحين", "Al-Tareeq: Riyad as-Salihin", "scientific_building", ["رياض الصالحين"]),
    ("al_tareeq_fiqh", "الطريق - الفقه الواضح", "Al-Tareeq: Clear Fiqh", "scientific_building", ["الفقه الواضح"]),
    ("al_tareeq_bayan", "الطريق - عنوان البيان", "Al-Tareeq: Unwan Al-Bayan", "scientific_building", ["عنوان البيان", "سلسلة الطريق"]),
    ("nufoos", "نفوس", "Nufoos", "tazkiyah_behavior", ["نفوس"]),
    ("baseer", "بصير", "Baseer", "tazkiyah_behavior", ["بصير"]),
    ("rameem", "رميم", "Rameem", "tazkiyah_behavior", ["رميم"]),
    ("konoz", "كنوز", "Konoz", "tazkiyah_behavior", ["كنوز"]),
    ("fكر", "فكر", "Fكر - Think", "tazkiyah_behavior", ["برنامج فكر", "سلسلة فكر", "فكر -"]),
    ("ala_abwab_al_fitan", "على أبواب الفتن", "At the Gates of Tribulations", "classic_series", ["على أبواب الفتن", "على ابواب الفتن", "أبواب الفتن"]),
    ("insan_jadeed", "إنسان جديد", "A New Human", "classic_series", ["إنسان جديد", "انسان جديد"]),
    ("eish_al_lahza", "عيش اللحظة", "Live the Moment", "classic_series", ["عيش اللحظة"]),
    ("ahl_al_jannah", "أهل الجنة", "People of Paradise", "classic_series", ["أهل الجنة", "اهل الجنة"]),
    ("khadaook_faqaloo", "خدعوك فقالوا", "They Deceived You Saying", "classic_series", ["خدعوك فقالوا"]),
    ("law_kana_baynana", "لو كان بيننا", "If He Were Among Us", "classic_series", ["لو كان بيننا"]),
]

def norm_ar(text):
    if not text:
        return ""
    text = re.sub(r"[\u064B-\u065F\u0670]", "", text)
    text = text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    return text

NORM_SURAHS = sorted([(num, name, norm_ar(name)) for num, name in SURAHS], key=lambda x: len(x[2]), reverse=True)

def is_excluded(text):
    bad = ["همام", "الرد على", "رد على", "الرد علي", "رد علي"]
    return any(b in text for b in bad)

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

def classify_episode(title, desc=""):
    combined = f"{title} {desc}"
    norm_comb = norm_ar(combined)
    for sid, tar, ten, cid, kws in SERIES_RULES:
        for kw in kws:
            if norm_ar(kw) in norm_comb:
                return sid, tar, ten, cid
    # Also check if title mentions "سورة <اسم سورة>" with tafsir/reflection context
    if "تفسير" in norm_comb or "تاملات" in norm_comb:
        for _, _, n_surah in NORM_SURAHS:
            if f"سوره {n_surah}" in norm_comb:
                return "taammulat_fi_kitab_allah", "تأملات في كتاب الله", "Reflections on the Book of Allah", "quran_reflections"
    return "general_reflections", "مختارات وخواطر إيمانية", "Selected Faith Reflections", "tazkiyah_behavior"

def extract_surah_ayah(title, desc=""):
    text = f"{title} {desc}"
    ntext = norm_ar(text)
    found_surah = None
    for snum, sname, n_sname in NORM_SURAHS:
        if f"سوره {n_sname}" in ntext or f"سورة {sname}" in text:
            found_surah = snum
            break
    if not found_surah:
        return None

    # Range patterns: (1-5), (1 - 5), من 1 إلى 5, الآيات 1-5
    m_range = re.search(r"\((\d+)\s*[-–—]\s*(\d+)\)", text) or re.search(r"(?:من|الآيات|الايات)\s*\(?(\d+)\)?\s*(?:إلى|الى|-|–)\s*\(?(\d+)\)?", text)
    if m_range:
        a1, a2 = int(m_range.group(1)), int(m_range.group(2))
        return found_surah, min(a1, a2), max(a1, a2)

    # Single ayah patterns: الآية (83), الآية 83, آية (83)
    m_single = re.search(r"(?:الآية|الاية|آية|اية|رقم)\s*\(?(\d+)\)?", text)
    if m_single:
        a = int(m_single.group(1))
        return found_surah, a, a

    return found_surah, 1, 999

def fetch_itunes_feeds():
    urls = set()
    for term in ["مصطفى حسني", "Mustafa Hosny"]:
        try:
            r = requests.get(f"https://itunes.apple.com/search?term={quote(term)}&entity=podcast&limit=15", timeout=15)
            for item in r.json().get("results", []):
                cname = item.get("collectionName", "") + " " + item.get("artistName", "")
                if ("مصطفى حسني" in cname or "mustafa hosny" in cname.lower()) and not is_excluded(cname):
                    if item.get("feedUrl"):
                        urls.add(item["feedUrl"])
        except Exception as e:
            print("iTunes search warning:", e)
    return list(urls)

def parse_rss_episodes(feed_url):
    episodes = []
    try:
        print(f"Fetching RSS: {feed_url}")
        r = requests.get(feed_url, timeout=25, headers={"User-Agent": "Mozilla/5.0"})
        root = ET.fromstring(r.content)
        ns = {"itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd"}
        for item in root.findall(".//item"):
            title = (item.findtext("title") or "").strip()
            if not title or is_excluded(title):
                continue
            enc = item.find("enclosure")
            audio_url = enc.attrib.get("url", "").strip() if enc is not None else ""
            if not audio_url:
                continue
            desc = (item.findtext("description") or "").strip()
            desc_clean = re.sub(r"<[^>]+>", " ", desc)[:300]
            dur_el = item.find("itunes:duration", ns)
            dur_sec = parse_duration(dur_el.text if dur_el is not None else "")
            pub_date = (item.findtext("pubDate") or "").strip()
            episodes.append({
                "title_ar": title,
                "desc": desc_clean,
                "audio_url": audio_url,
                "duration_sec": dur_sec,
                "published_date": pub_date
            })
    except Exception as e:
        print(f"RSS error ({feed_url}): {e}")
    return episodes

def fetch_archive_episodes():
    episodes = []
    try:
        q = '(title:("مصطفى حسني") OR creator:("مصطفى حسني") OR creator:("Mustafa Hosny")) AND mediatype:(audio)'
        r = requests.get("https://archive.org/advancedsearch.php", params={
            "q": q, "fl[]": ["identifier", "title", "creator"], "output": "json", "rows": 80
        }, timeout=20)
        docs = r.json().get("response", {}).get("docs", [])
        print(f"Archive.org candidate items: {len(docs)}")
        for doc in docs:
            ident = doc.get("identifier", "")
            item_title = str(doc.get("title", ""))
            creator = str(doc.get("creator", ""))
            if is_excluded(f"{item_title} {creator} {ident}"):
                continue
            meta = requests.get(f"https://archive.org/metadata/{ident}", timeout=15).json()
            files = meta.get("files", [])
            mp3s = [f for f in files if f.get("name", "").lower().endswith((".mp3", ".m4a")) and not f.get("name", "").endswith("_vbr.mp3")]
            if not mp3s:
                mp3s = [f for f in files if f.get("name", "").lower().endswith(".mp3")]
            for f in mp3s:
                fname = f["name"]
                ftitle = f.get("title") or os.path.splitext(os.path.basename(fname))[0]
                full_title = f"{item_title} - {ftitle}" if item_title and item_title not in ftitle else ftitle
                if is_excluded(full_title):
                    continue
                episodes.append({
                    "title_ar": full_title.strip(),
                    "desc": item_title,
                    "audio_url": f"https://archive.org/download/{ident}/{quote(fname)}",
                    "duration_sec": int(float(f.get("length", 0) or 0)),
                    "published_date": str(meta.get("metadata", {}).get("date", ""))
                })
    except Exception as e:
        print("Archive.org warning:", e)
    return episodes

def main():
    raw_eps = []
    for feed in fetch_itunes_feeds():
        raw_eps.extend(parse_rss_episodes(feed))
    raw_eps.extend(fetch_archive_episodes())

    # Deduplicate by audio_url or normalized title
    seen_urls = set()
    unique_eps = []
    for ep in raw_eps:
        key = ep["audio_url"].split("?")[0]
        if key not in seen_urls:
            seen_urls.add(key)
            unique_eps.append(ep)

    print(f"Total unique clean episodes collected: {len(unique_eps)}")

    series_map = {}
    taammulat_entries = []

    for ep in unique_eps:
        sid, tar, ten, cid = classify_episode(ep["title_ar"], ep.get("desc", ""))
        if sid not in series_map:
            series_map[sid] = {
                "id": sid,
                "title_ar": tar,
                "title_en": ten,
                "category_id": cid,
                "episodes": []
            }
        num_m = re.search(r"(\d+)", ep["title_ar"])
        ep_num = int(num_m.group(1)) if num_m else len(series_map[sid]["episodes"]) + 1
        ep_clean = {
            "episode_number": ep_num,
            "title_ar": ep["title_ar"],
            "audio_url": ep["audio_url"],
            "duration_sec": ep["duration_sec"],
            "published_date": ep["published_date"]
        }
        series_map[sid]["episodes"].append(ep_clean)

        if sid == "taammulat_fi_kitab_allah":
            parsed = extract_surah_ayah(ep["title_ar"], ep.get("desc", ""))
            if parsed:
                snum, a1, a2 = parsed
                taammulat_entries.append({
                    "surah": snum,
                    "ayah_start": a1,
                    "ayah_end": a2,
                    "episode_number": ep_num,
                    "title_ar": ep["title_ar"],
                    "audio_url": ep["audio_url"],
                    "duration_sec": ep["duration_sec"]
                })

    categories_out = []
    total_series = 0
    total_episodes = 0

    for cid, (ctitle_ar, ctitle_en) in CATEGORIES_META.items():
        cat_series = []
        for s in series_map.values():
            if s["category_id"] == cid and s["episodes"]:
                s["episodes"].sort(key=lambda x: x["episode_number"])
                cat_series.append({
                    "id": s["id"],
                    "title_ar": s["title_ar"],
                    "title_en": s["title_en"],
                    "episode_count": len(s["episodes"]),
                    "episodes": s["episodes"]
                })
                total_series += 1
                total_episodes += len(s["episodes"])
        if cat_series:
            categories_out.append({
                "id": cid,
                "title_ar": ctitle_ar,
                "title_en": ctitle_en,
                "series_count": len(cat_series),
                "series": cat_series
            })

    preacher_doc = {
        "preacher": {
            "id": PREACHER_ID,
            "name_ar": PREACHER_NAME_AR,
            "name_en": PREACHER_NAME_EN,
            "bio_ar": "داعية إسلامي مصري، يقدم برامج وسلاسل في تدبر القرآن الكريم والسيرة النبوية وتزكية النفس",
            "total_categories": len(categories_out),
            "total_series": total_series,
            "total_episodes": total_episodes
        },
        "categories": categories_out
    }

    taammulat_entries.sort(key=lambda x: (x["surah"], x["ayah_start"], x["episode_number"]))
    covered_surahs = sorted(list({e["surah"] for e in taammulat_entries}))

    taammulat_doc = {
        "metadata": {
            "id": "mustafa_hosny_taammulat",
            "preacher_id": PREACHER_ID,
            "preacher_ar": PREACHER_NAME_AR,
            "series_ar": "تأملات في كتاب الله",
            "covered_surahs": covered_surahs,
            "total_entries": len(taammulat_entries)
        },
        "entries": taammulat_entries
    }

    index_doc = {
        "version": "1.2.0",
        "preachers": [
            {
                "id": PREACHER_ID,
                "name_ar": PREACHER_NAME_AR,
                "name_en": PREACHER_NAME_EN,
                "file": "audio/preachers/mustafa_hosny.json",
                "taammulat_file": "audio/tafsir/mustafa_hosny_taammulat.json",
                "total_categories": len(categories_out),
                "total_series": total_series,
                "total_episodes": total_episodes
            }
        ]
    }

    os.makedirs("audio/preachers", exist_ok=True)
    os.makedirs("audio/tafsir", exist_ok=True)

    with open("audio/preachers/index.json", "w", encoding="utf-8") as f:
        json.dump(index_doc, f, ensure_ascii=False, indent=2)
    with open("audio/preachers/mustafa_hosny.json", "w", encoding="utf-8") as f:
        json.dump(preacher_doc, f, ensure_ascii=False, indent=2)
    with open("audio/tafsir/mustafa_hosny_taammulat.json", "w", encoding="utf-8") as f:
        json.dump(taammulat_doc, f, ensure_ascii=False, indent=2)

    print(f"DONE -> Categories: {len(categories_out)}, Series: {total_series}, Episodes: {total_episodes}, Taammulat: {len(taammulat_entries)}")

if __name__ == "__main__":
    main()
