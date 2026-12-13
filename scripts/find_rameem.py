import os
import re
import time
import json
import requests
import xml.etree.ElementTree as ET
from urllib.parse import quote, urlparse, unquote

from build_mustafa_hosny import (
    norm_ar, is_excluded, is_mustafa_hosny, parse_duration,
    parse_track_number, clean_filename_title, finalize_series_episodes,
    SERIES_DESCRIPTIONS_AR, SERIES_YEARS
)

OTHER_SPEAKERS = [
    "حازم شومان", "محمد الغليظ", "أمير منير", "امير منير", "أحمد عامر", "احمد عامر",
    "هالة سمير", "هاله سمير", "كريم اسماعيل", "كريم إسماعيل", "ياسر الحزيمي",
    "عثمان الخميس", "بدر المشاري", "سمير مصطفى", "أيمن عبد الرحيم", "ايمن عبد الرحيم"
]

def is_other_speaker(text):
    nt = norm_ar(text)
    return any(norm_ar(sp) in nt for sp in OTHER_SPEAKERS)

def discover_rameem_archive():
    queries = [
        'title:(رميم) OR identifier:(*rameem*) OR subject:(رميم)',
        '("رميم" OR "Rameem") AND ("حسني" OR "حسنى" OR "hosny" OR "2023" OR "رمضان")'
    ]
    docs_by_id = {}
    for q in queries:
        try:
            r = requests.get("https://archive.org/advancedsearch.php", params={
                "q": q,
                "fl[]": ["identifier", "title", "creator", "description", "mediatype"],
                "output": "json",
                "rows": 100
            }, timeout=20)
            for d in r.json().get("response", {}).get("docs", []):
                ident = d.get("identifier")
                if ident and ident not in docs_by_id:
                    docs_by_id[ident] = d
        except Exception as e:
            print("Archive search err:", e)

    print(f"Inspecting {len(docs_by_id)} Archive candidates:")
    episodes = []
    for ident, doc in docs_by_id.items():
        title = str(doc.get("title", ""))
        creator = str(doc.get("creator", ""))
        desc = str(doc.get("description", ""))
        try:
            meta = requests.get(f"https://archive.org/metadata/{ident}", timeout=20).json()
            m_meta = meta.get("metadata", {})
            m_title = str(m_meta.get("title", ""))
            m_creator = str(m_meta.get("creator", ""))
            m_subject = str(m_meta.get("subject", ""))
            m_desc = str(m_meta.get("description", ""))
            full_ctx = f"{ident} {title} {creator} {desc} {m_title} {m_creator} {m_subject} {m_desc}"

            files = meta.get("files", [])
            audio_files = [
                f for f in files
                if f.get("name", "").lower().endswith((".mp3", ".m4a", ".ogg"))
                and not f.get("name", "").lower().endswith("_vbr.mp3")
            ]
            if not audio_files:
                audio_files = [f for f in files if f.get("name", "").lower().endswith(".mp3")]

            print(f"  - [{ident}] title='{m_title or title}' | creator='{m_creator or creator}' | audio_files={len(audio_files)}")

            if is_excluded(full_ctx) or is_other_speaker(full_ctx):
                continue

            has_rameem = ("رميم" in norm_ar(full_ctx)) or ("rameem" in norm_ar(full_ctx))
            if has_rameem and audio_files:
                for f in audio_files:
                    fname = f["name"]
                    episodes.append({
                        "raw_title": str(f.get("title") or "").strip(),
                        "base_name": clean_filename_title(fname),
                        "subtitle": "",
                        "track_num": parse_track_number(f.get("track")),
                        "channel_title": f"{m_title or title} {ident}",
                        "desc": (m_desc or desc)[:500],
                        "audio_url": f"https://archive.org/download/{ident}/{quote(fname)}",
                        "duration_sec": int(float(f.get("length", 0) or 0)),
                        "published_date": str(m_meta.get("date", "2023"))
                    })
        except Exception as e:
            print(f"  - [{ident}] metadata error: {e}")
    return episodes

def discover_rameem_itunes():
    terms = ["رميم", "برنامج رميم", "رميم مصطفى حسني", "Rameem", "Rameem Mustafa Hosny"]
    feeds = {}
    for term in terms:
        for entity in ("podcast", "podcastEpisode"):
            try:
                r = requests.get(
                    f"https://itunes.apple.com/search?term={quote(term)}&entity={entity}&limit=50",
                    timeout=15
                )
                if r.status_code == 200:
                    for item in r.json().get("results", []):
                        cname = f"{item.get('collectionName', '')} {item.get('artistName', '')} {item.get('trackName', '')}"
                        if not is_other_speaker(cname) and item.get("feedUrl"):
                            feeds[item["feedUrl"]] = cname
                time.sleep(0.3)
            except Exception:
                pass

    print(f"iTunes candidate feeds to inspect: {len(feeds)}")
    episodes = []
    for feed_url, cname in feeds.items():
        try:
            r = requests.get(feed_url, timeout=25, headers={"User-Agent": "Mozilla/5.0"})
            root = ET.fromstring(r.content)
            ns = {"itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd"}
            ch_title = (root.findtext("./channel/title") or cname or "").strip()
            ch_author = (root.findtext("./channel/itunes:author", default="", namespaces=ns) or "").strip()
            ch_desc = re.sub(r"<[^>]+>", " ", (root.findtext("./channel/description") or "")).strip()
            ch_blob = f"{ch_title} {ch_author} {ch_desc}"
            if is_other_speaker(ch_blob):
                continue

            for item in root.findall(".//item"):
                title = (item.findtext("itunes:title", default="", namespaces=ns) or item.findtext("title") or "").strip()
                desc = re.sub(r"<[^>]+>", " ", (item.findtext("description") or "")).strip()
                summary = re.sub(r"<[^>]+>", " ", (item.findtext("itunes:summary", default="", namespaces=ns) or "")).strip()
                pub_date = (item.findtext("pubDate") or "").strip()
                blob = norm_ar(f"{ch_blob} {title} {desc} {summary}")

                # Match explicit Rameem mention OR Mustafa Hosny official feed episode aired in Ramadan 2023 (Mar/Apr 2023)
                is_ramadan_2023 = is_mustafa_hosny(ch_blob) and any(m in pub_date for m in ["Mar 2023", "Apr 2023"])
                if ("رميم" in blob or "rameem" in blob or is_ramadan_2023):
                    enc = item.find("enclosure")
                    audio_url = enc.attrib.get("url", "").strip() if enc is not None else ""
                    if audio_url and not is_excluded(title):
                        dur_el = item.find("itunes:duration", ns)
                        episodes.append({
                            "raw_title": title,
                            "base_name": clean_filename_title(urlparse(audio_url).path),
                            "subtitle": summary[:160],
                            "track_num": None,
                            "channel_title": ch_title,
                            "desc": desc[:500],
                            "audio_url": audio_url,
                            "duration_sec": parse_duration(dur_el.text if dur_el is not None else ""),
                            "published_date": pub_date or "2023"
                        })
        except Exception as e:
            print("RSS err:", e)
    return episodes

def main():
    mh_path = "audio/preachers/mustafa_hosny.json"
    with open(mh_path, "r", encoding="utf-8") as f:
        doc = json.load(f)

    # Also salvage any existing Rameem / Ramadan 2023 episodes already in general_reflections
    salvaged = []
    for cat in doc["categories"]:
        for s in cat["series"]:
            if s["id"] == "general_reflections":
                keep = []
                for ep in s["episodes"]:
                    blob = norm_ar(f"{ep.get('title_ar', '')} {ep.get('audio_url', '')}")
                    pub = str(ep.get("published_date", ""))
                    if "رميم" in blob or "rameem" in blob or any(m in pub for m in ["Mar 2023", "Apr 2023"]):
                        salvaged.append({
                            "raw_title": ep.get("title_ar", ""),
                            "base_name": "",
                            "subtitle": "",
                            "track_num": ep.get("episode_number"),
                            "channel_title": "رميم",
                            "desc": "",
                            "audio_url": ep["audio_url"],
                            "duration_sec": ep.get("duration_sec", 0),
                            "published_date": pub or "2023"
                        })
                    else:
                        keep.append(ep)
                s["episodes"] = keep
                s["episode_count"] = len(keep)

    raw_eps = discover_rameem_archive() + discover_rameem_itunes() + salvaged
    seen_urls = set()
    unique_eps = []
    for ep in raw_eps:
        uk = ep["audio_url"].split("?")[0].strip()
        if uk and uk not in seen_urls:
            seen_urls.add(uk)
            unique_eps.append(ep)

    print(f"Total unique Rameem audio files discovered: {len(unique_eps)}")
    if not unique_eps:
        print("NO RAMEEM AUDIO FILES FOUND.")
        return

    series_obj = {
        "id": "rameem",
        "title_ar": "رميم",
        "title_en": "Rameem",
        "episodes": unique_eps
    }
    finalize_series_episodes(series_obj)

    deduped, seen_t = [], set()
    for ep in series_obj["episodes"]:
        tk = norm_ar(ep["title_ar"])
        if tk not in seen_t:
            seen_t.add(tk)
            deduped.append(ep)

    yr = SERIES_YEARS.get("rameem", "2023")
    rameem_entry = {
        "id": "rameem",
        "title_ar": f"رميم ({yr})",
        "title_en": f"Rameem ({yr})",
        "year": yr,
        "description_ar": SERIES_DESCRIPTIONS_AR["rameem"],
        "episode_count": len(deduped),
        "episodes": deduped
    }

    for cat in doc["categories"]:
        if cat["id"] == "tazkiyah_behavior":
            cat["series"] = [s for s in cat["series"] if s["id"] != "rameem"]
            cat["series"].insert(0, rameem_entry)
            cat["series_count"] = len(cat["series"])

    total_series = sum(len(c["series"]) for c in doc["categories"])
    total_episodes = sum(s["episode_count"] for c in doc["categories"] for s in c["series"])
    doc["preacher"]["total_series"] = total_series
    doc["preacher"]["total_episodes"] = total_episodes

    with open(mh_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)

    idx_path = "audio/preachers/index.json"
    if os.path.exists(idx_path):
        with open(idx_path, "r", encoding="utf-8") as f:
            idx_doc = json.load(f)
        idx_doc["version"] = "1.2.9"
        for p in idx_doc.get("preachers", []):
            if p["id"] == "mustafa_hosny":
                p["total_series"] = total_series
                p["total_episodes"] = total_episodes
        with open(idx_path, "w", encoding="utf-8") as f:
            json.dump(idx_doc, f, ensure_ascii=False, indent=2)

    print(f"SUCCESS: Added {rameem_entry['title_ar']} with {len(deduped)} episodes!")
    for e in deduped[:6]:
        print("  *", e["title_ar"])

if __name__ == "__main__":
    main()
