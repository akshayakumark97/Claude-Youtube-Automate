"""Stage 2: synthesise every line of a story in one language, with a per-line cache.

    .venv/bin/python3 -m studio.narrate stories/prahlada_narasimha.yaml --lang hi

Output: work/anim/<story>/<lang>/lines/<line_id>.wav and narration.json (durations).
A line is re-synthesised only when its text, emotion tag, seed or voice changes.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

from . import story as story_mod

BASE = story_mod.BASE_DIR
MIO_PY = os.path.join(BASE, ".venv-mio", "bin", "python")
VOICES = os.path.join(BASE, "assets", "voices")
LEXICON_DIR = os.path.join(BASE, "assets", "lexicon")

# Script `style` → Indic-Mio emotion tag. Untagged styles read neutrally.
STYLE_TAGS = {
    "hushed_intense": "fear", "slow_whisper": "fear", "mysterious": "fear",
    "roar": "angry", "building": "angry", "epic": "surprise",
    "warm": "happy", "soft": "sad", "calm": None, "soft_chant": None,
    "stern": "angry", "mocking": "happy", "laugh": "happy", "awe": "surprise",
}


def lexicon(lang):
    """TSV of `written<TAB>spoken` respellings for names the TTS mispronounces."""
    path = os.path.join(LEXICON_DIR, f"{lang}.tsv")
    pairs = []
    if os.path.exists(path):
        for row in open(path, encoding="utf-8"):
            row = row.rstrip("\n")
            if row and not row.startswith("#") and "\t" in row:
                pairs.append(tuple(row.split("\t", 1)))
    return pairs


def voice_for(story, speaker, lang):
    """Voice reference wav: assets/voices/<voice>_<lang>.wav, else <voice>.wav,
    else the narrator's (single-voice fallback until character voices exist)."""
    names = [story["cast"][speaker].get("voice"), story["cast"]["narrator"]["voice"]]
    for name in filter(None, names):
        for cand in (f"{name}_{lang}.wav", f"{name}.wav"):
            p = os.path.join(VOICES, cand)
            if os.path.exists(p):
                return p
    raise SystemExit(f"no voice reference for `{speaker}` in {VOICES}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--lang", required=True)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    st = story_mod.load(args.story)
    out = os.path.join(BASE, "work", "anim", st["id"], args.lang)
    lines_dir = os.path.join(out, "lines")
    os.makedirs(lines_dir, exist_ok=True)
    manifest_path = os.path.join(out, "narration.json")
    old = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {}
    lex = lexicon(args.lang)

    by_voice, entries = {}, {}
    for lid, scene, line in story_mod.lines(st, args.lang):
        text = line[args.lang]
        spoken = text
        for written, said in lex:
            spoken = spoken.replace(written, said)
        tag = STYLE_TAGS.get(line.get("style"))
        ref = voice_for(st, line["speaker"], args.lang)
        seed = int(line.get(f"seed_{args.lang}", args.seed))    # a chosen take for this line
        key = hashlib.sha1(json.dumps(
            [spoken, tag, seed, os.path.basename(ref),
             os.path.getsize(ref)]).encode()).hexdigest()[:12]
        entries[lid] = {"scene": scene["id"], "speaker": line["speaker"],
                        "text": text, "spoken": spoken, "tag": tag, "key": key}
        wav = os.path.join(lines_dir, f"{lid}.wav")
        if old.get(lid, {}).get("key") == key and os.path.exists(wav):
            entries[lid]["seconds"] = old[lid]["seconds"]
            continue
        by_voice.setdefault(ref, []).append(
            {"id": lid, "text": spoken, "tag": tag, "seed": seed})

    for ref, jobs in by_voice.items():
        job_file = os.path.join(out, "tts_jobs.json")
        json.dump({"reference": ref, "out_dir": lines_dir, "jobs": jobs},
                  open(job_file, "w"), ensure_ascii=False, indent=1)
        print(f"synthesising {len(jobs)} line(s) with {os.path.basename(ref)}…")
        proc = subprocess.run([MIO_PY, os.path.join(BASE, "studio", "tts_mio.py"),
                               job_file], capture_output=True, text=True)
        for row in proc.stdout.splitlines():
            if row.startswith("{"):
                r = json.loads(row)
                if "error" in r:
                    sys.exit(f"TTS failed for {r['id']}: {r['error']}")
                entries[r["id"]]["seconds"] = r["seconds"]
                entries[r["id"]]["attempts"] = r["attempts"]
        if proc.returncode:
            sys.exit("TTS subprocess failed:\n" + proc.stderr[-2000:])

    json.dump(entries, open(manifest_path, "w"), ensure_ascii=False, indent=1)
    total = sum(e["seconds"] for e in entries.values())
    for lid, e in entries.items():
        print(f"  {lid:6s} {e['seconds']:5.2f}s  {e['speaker']:15s} {e['text'][:60]}")
    print(f"total speech: {total:.1f}s across {len(entries)} lines")


if __name__ == "__main__":
    main()
