"""Stage 3: narration durations → scene/shot/line timings (the master clock).

    .venv/bin/python3 -m studio.timeline stories/prahlada_narasimha.yaml --lang hi

Reads work/anim/<story>/<lang>/narration.json, writes timeline.json beside it.
Audio leads, picture follows: every scene lasts as long as its lines plus
fixed breathing room, then the whole cut is checked against target_seconds.
If it runs long, narration is sped up (tempo) by at most MAX_TEMPO; beyond
that the script itself must be cut, and this stage refuses.
"""
import argparse
import json
import os

from . import story as story_mod

LEAD_IN = 0.12          # hook starts almost immediately: no black first frame
GAP_IN_SCENE = 0.22     # between two lines of the same scene
GAP_SCENE = 0.35        # breath at a scene change
SILENT_SCENE = 1.6      # a scene with no lines (e.g. the pillar strike)
TAIL = 1.0              # hold after the last line (end card / loop point)
SIGNOFF_TAIL = 2.9      # quiet hold + the Wonderframe sign-off (CONTENT_STRATEGY §3a rule 6)
MAX_TEMPO = 1.08        # speed-up still inaudible on narration
TOLERANCE = 2.0         # seconds over target_seconds accepted without tempo


def build(st, narration, tempo=1.0):
    t = LEAD_IN
    scenes = []
    for si, sc in enumerate(st["scenes"]):
        start = t if si == 0 else t + GAP_SCENE
        t = start
        lines = []
        ids = [k for k, v in narration.items() if v["scene"] == sc["id"]]
        for j, lid in enumerate(ids):
            if j:
                t += GAP_IN_SCENE
            dur = narration[lid]["seconds"] / tempo
            lines.append({"id": lid, "speaker": narration[lid]["speaker"],
                          "start": round(t, 3), "end": round(t + dur, 3)})
            t += dur
        if not ids:
            t += float(sc.get("hold", SILENT_SCENE))   # a silent scene may set its own length
        end = t
        shots = sc.get("shots") if sc.get("montage") else [sc.get("shot", {})]
        n = max(1, len(shots))
        span = (end - start) / n
        scenes.append({
            "id": sc["id"], "beat": sc.get("beat"), "start": round(start, 3),
            "end": round(end, 3), "lines": lines,
            "shots": [{"index": k, "start": round(start + k * span, 3),
                       "end": round(start + (k + 1) * span, 3), **(shots[k] or {})}
                      for k in range(n)],
        })
    total = t + (SIGNOFF_TAIL if st["scenes"][-1].get("signoff") else TAIL)
    return scenes, round(total, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--lang", required=True)
    args = ap.parse_args()

    st = story_mod.load(args.story)
    out = os.path.join(story_mod.BASE_DIR, "work", "anim", st["id"], args.lang)
    narration = json.load(open(os.path.join(out, "narration.json")))
    target = st.get("target_seconds", 58)
    if isinstance(target, dict):               # per language: some run longer for the same lines
        target = target.get(args.lang, target.get("default", 58))
    target = float(target)

    tempo = 1.0
    scenes, total = build(st, narration, tempo)
    if total > target + TOLERANCE:
        tempo = min(MAX_TEMPO, total / target)
        scenes, total = build(st, narration, tempo)
    if total > target + TOLERANCE:
        raise SystemExit(f"cut runs {total:.1f}s even at {tempo:.2f}x tempo "
                         f"(target {target:.0f}s): shorten the script")

    longest = max((s["end"] - s["start"]) / len(s["shots"]) for s in scenes)
    tl = {"story": st["id"], "lang": args.lang, "fps": st.get("fps", 24),
          "size": st.get("size", [1080, 1920]), "tempo": round(tempo, 4),
          "duration": total, "scenes": scenes}
    json.dump(tl, open(os.path.join(out, "timeline.json"), "w"),
              ensure_ascii=False, indent=1)
    for s in scenes:
        print(f"  {s['id']:4s} {s['start']:6.2f} → {s['end']:6.2f}  "
              f"{len(s['shots'])} shot(s)  {len(s['lines'])} line(s)  {s['beat']}")
    print(f"duration {total:.2f}s at tempo {tempo:.3f}  "
          f"(target {target:.0f}s; longest shot {longest:.1f}s)")
    if longest > 5.0:
        print("  note: a shot over 5 s needs internal camera motion or a cut "
              "(docs/ANIMATION_PIPELINE.md §5)")


if __name__ == "__main__":
    main()
