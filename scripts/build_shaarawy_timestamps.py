"""AI-powered Ayah-level audio timestamp aligner for Sheikh Al-Shaarawy's Tafsir."""

import argparse
import json
import os

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
import re
import shutil
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import av
import numpy as np
import requests
from faster_whisper import WhisperModel
from rapidfuzz import fuzz

ROOT = Path(__file__).resolve().parent.parent
EPISODES_PATH = ROOT / "audio" / "tafsir" / "ar_shaarawy_episodes.json"
OUT_PATH = ROOT / "audio" / "tafsir" / "ar_shaarawy_timestamps.json"
TEMP_DIR = ROOT / "_temp_audio"


def normalize_ar(text: str) -> str:
    """Normalize Arabic text for robust fuzzy matching against Whisper transcripts."""
    text = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", text)
    text = re.sub(r"[أإآٱ]", "ا", text)
    text = text.replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي")
    text = re.sub(r"[^\w\s\u0600-\u06FF]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_surah_spec(spec: str) -> List[int]:
    surahs: List[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = map(int, part.split("-", 1))
            surahs.extend(range(a, b + 1))
        else:
            surahs.append(int(part))
    return surahs


def load_quran_ayahs(cache_dir: Path) -> Dict[int, List[Tuple[int, str]]]:
    cache_file = cache_dir / "quran_simple_clean.json"
    if cache_file.exists():
        data = json.loads(cache_file.read_text(encoding="utf-8"))
    else:
        resp = requests.get("https://api.alquran.cloud/v1/quran/quran-simple-clean", timeout=30)
        resp.raise_for_status()
        data = resp.json()
        cache_file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    by_surah: Dict[int, List[Tuple[int, str]]] = {}
    for s in data["data"]["surahs"]:
        snum = int(s["number"])
        by_surah[snum] = [(int(a["numberInSurah"]), normalize_ar(a["text"])) for a in s["ayahs"]]
    return by_surah


def download_mp3(url: str, dest: Path) -> None:
    with requests.get(url, stream=True, timeout=60, headers={"User-Agent": "Mozilla/5.0"}) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 128):
                if chunk:
                    f.write(chunk)


def decode_mp3_16k(mp3_path: Path) -> np.ndarray:
    """Decode an MP3 file to mono 16kHz float32 PCM using PyAV (avoids metadata_errors kwarg)."""
    resampler = av.audio.resampler.AudioResampler(format="flt", layout="mono", rate=16000)
    chunks: List[np.ndarray] = []
    with av.open(str(mp3_path)) as container:
        for frame in container.decode(audio=0):
            for resampled in resampler.resample(frame):
                arr = resampled.to_ndarray()
                chunks.append(arr.reshape(-1))
        for resampled in resampler.resample(None):
            arr = resampled.to_ndarray()
            chunks.append(arr.reshape(-1))
    if not chunks:
        return np.zeros(0, dtype=np.float32)
    return np.concatenate(chunks).astype(np.float32, copy=False)


def align_episode(
    model: WhisperModel,
    mp3_path: Path,
    candidate_ayahs: List[Tuple[int, str]],
    duration_sec: float,
) -> List[Tuple[int, int, int, float]]:
    """Transcribe episode and align candidate ayahs using sliding-window fuzzy match."""
    audio_np = decode_mp3_16k(mp3_path)
    segments_iter, info = model.transcribe(
        audio_np,
        language="ar",
        beam_size=1,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 500},
    )
    segments = [
        (float(seg.start), float(seg.end), normalize_ar(seg.text))
        for seg in segments_iter
        if seg.text and seg.text.strip()
    ]
    total_dur = int(round(duration_sec or (info.duration if info else 0)))
    if not segments:
        return []

    # Build sliding windows of 1..3 consecutive segments for better verse coverage
    windows: List[Tuple[float, float, str]] = []
    for i in range(len(segments)):
        s0, e0, t0 = segments[i]
        windows.append((s0, e0, t0))
        if i + 1 < len(segments):
            windows.append((s0, segments[i + 1][1], t0 + " " + segments[i + 1][2]))
        if i + 2 < len(segments):
            windows.append((s0, segments[i + 2][1], t0 + " " + segments[i + 1][2] + " " + segments[i + 2][2]))

    matched: List[Tuple[int, int, float]] = []
    min_start = 0.0
    for ayah_num, ayah_norm in candidate_ayahs:
        if not ayah_norm:
            continue
        best_score = 0.0
        best_start: Optional[float] = None
        for w_start, _w_end, w_text in windows:
            if w_start + 5.0 < min_start:
                continue
            score = fuzz.partial_ratio(ayah_norm, w_text) / 100.0
            if score > best_score:
                best_score = score
                best_start = w_start
        if best_start is not None and best_score >= 0.58:
            matched.append((ayah_num, int(round(best_start)), round(best_score, 3)))
            min_start = best_start

    # Convert starts into contiguous [start_sec, end_sec] intervals
    results: List[Tuple[int, int, int, float]] = []
    for idx, (ayah_num, st, conf) in enumerate(matched):
        if idx + 1 < len(matched):
            en = max(st + 1, matched[idx + 1][1])
        else:
            en = max(st + 1, total_dur)
        results.append((ayah_num, st, en, conf))
    return results


def save_output(ayahs_map: Dict[Tuple[int, int], dict]) -> None:
    ordered = [ayahs_map[k] for k in sorted(ayahs_map.keys())]
    doc = {
        "metadata": {
            "id": "ar_shaarawy_timestamps",
            "name_ar": "تفسير الشيخ الشعراوي صوتياً (مفهرس بالآية)",
            "name_en": "Sheikh Al-Shaarawy Audio Tafsir (Ayah Timestamps)",
            "coverage_note_ar": "يشمل الفاتحة والبقرة وجزء عمّ كمرحلة أولى مع إمكانية التوسعة لباقي السور",
            "total_mapped_ayahs": len(ordered),
        },
        "ayahs": ordered,
    }
    OUT_PATH.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Ayah-level timestamps for Al-Shaarawy Tafsir audio.")
    parser.add_argument("--surahs", default="1,78-114,2", help="Comma-separated surahs/ranges, e.g. 1,78-114,2")
    parser.add_argument("--model", default="base", help="faster-whisper model size (tiny, base, small)")
    parser.add_argument("--max-episodes-per-surah", type=int, default=0, help="Optional cap per surah (0 = all)")
    parser.add_argument("--max-total-episodes", type=int, default=0, help="Optional global cap (0 = unlimited)")
    args = parser.parse_args()

    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    episodes_doc = json.loads(EPISODES_PATH.read_text(encoding="utf-8"))
    quran_by_surah = load_quran_ayahs(TEMP_DIR)

    # Load existing results for resume capability
    ayahs_map: Dict[Tuple[int, int], dict] = {}
    if OUT_PATH.exists():
        existing = json.loads(OUT_PATH.read_text(encoding="utf-8"))
        for row in existing.get("ayahs", []):
            ayahs_map[(int(row["surah"]), int(row["ayah"]))] = row

    print(f"Loading faster-whisper '{args.model}' (int8, CPU)...")
    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=8)

    target_surahs = parse_surah_spec(args.surahs)
    processed_eps = 0
    for snum in target_surahs:
        eps = episodes_doc["surahs"].get(str(snum), [])
        if not eps:
            continue
        if args.max_episodes_per_surah > 0:
            eps = eps[: args.max_episodes_per_surah]
        surah_ayahs = quran_by_surah[snum]

        for ep in eps:
            if args.max_total_episodes > 0 and processed_eps >= args.max_total_episodes:
                break
            ar = ep.get("ayah_range")
            if ar and len(ar) == 2:
                lo, hi = int(ar[0]), int(ar[1])
                cand = [(a, txt) for a, txt in surah_ayahs if lo <= a <= hi]
            else:
                cand = surah_ayahs

            if not cand:
                continue
            # Skip if all candidate ayahs already mapped
            if all((snum, a) in ayahs_map for a, _ in cand):
                continue

            mp3_file = TEMP_DIR / ep["file_name"]
            t0 = time.time()
            try:
                print(f"[S{snum:03d}] Downloading {ep['title_ar']} ({ep['duration_sec']}s)...", flush=True)
                download_mp3(ep["mp3_url"], mp3_file)
                aligned = align_episode(model, mp3_file, cand, ep.get("duration_sec", 0))
                for ayah_num, st, en, conf in aligned:
                    key = (snum, ayah_num)
                    prev = ayahs_map.get(key)
                    if prev is None or conf > prev.get("confidence", 0):
                        ayahs_map[key] = {
                            "surah": snum,
                            "ayah": ayah_num,
                            "episode_title": ep["title_ar"],
                            "mp3_url": ep["mp3_url"],
                            "start_sec": st,
                            "end_sec": en,
                            "confidence": conf,
                        }
                save_output(ayahs_map)
                processed_eps += 1
                print(f"  -> aligned {len(aligned)}/{len(cand)} ayahs in {time.time()-t0:.1f}s (total mapped: {len(ayahs_map)})", flush=True)
            except Exception as exc:
                print(f"  [WARN] Failed {ep['file_name']}: {exc}", flush=True)
            finally:
                if mp3_file.exists():
                    mp3_file.unlink()

        if args.max_total_episodes > 0 and processed_eps >= args.max_total_episodes:
            break

    save_output(ayahs_map)
    shutil.rmtree(TEMP_DIR, ignore_errors=True)
    print(f"Done! Total mapped ayahs: {len(ayahs_map)} -> {OUT_PATH}")


if __name__ == "__main__":
    main()
