# Animation Pipeline: Architecture

**Status: designed, not built** (Dec 2026). Build order is in `DEVELOPMENT_ROADMAP.md`.
Tool choices and licences are in `TOOLING_AND_INSTALLATION.md`.

## 1. The decision in one paragraph

**Recommendation:** a story spec (YAML) drives everything. Narration is synthesised
first, and its measured length sets the timeline. Characters are **pre-built cut-out
rigs** (layered parts on an armature) in **Blender 5.2 LTS**, animated and rendered
headless by a Python scene builder. Lip-sync comes from Rhubarb visemes. Captions and
text cards are Indic-shaped PNG overlays, and the audio mix, mastering, encode,
sidecars, thumbnail and private upload reuse the existing `make_short.py` /
`upload_youtube.py` machinery.

**Why:** cut-out rigs give real character animation (expressions, gestures, lip-sync,
walk cycles) with consistency guaranteed by construction, and they can be fully
scripted. Blender is the only free tool that combines a full Python API, headless
rendering, armatures, real parallax cameras, particles and bloom. Audio-first timing is
how animation studios work: the picture follows the performance.

**Alternatives considered:**

- **AI image + Ken Burns slideshow:** the format YouTube's inauthentic-content policy
  targets, with no real animation.
- **Generative AI video (Veo/Kling/Sora/Seedance):** paid, inconsistent characters,
  little control.
- **Godot:** good 2D bones and particles, but no true headless render or Python control.
- **Synfig and OpenToonz:** weak automation and effects.
- **A custom skia/numpy compositor:** kept as the fallback if Blender render times
  disappoint.
- **Remotion:** source-available, paid above 3 employees, no rig system.
- **Spine and Live2D:** proprietary.

**Expected result:** 58 s Shorts at 1080×1920/24 fps with moving, emoting, lip-synced
characters that look identical across episodes. Narration is in Hindi or Kannada from
the same render, with correctly shaped captions. Per-episode effort goes into the story
and staging, not into redrawing.

## 2. Where it sits in the repo

The existing cutter is untouched. The new pipeline is a sibling that imports shared
helpers.

```
youtube-automation/
├── scripts/
│   ├── make_short.py          EXISTING: long video → Short (unchanged)
│   ├── fetch_source.py        EXISTING
│   ├── upload_youtube.py      EXISTING: reused as is for animated Shorts
│   ├── media_common.py        NEW (Phase 6): caption PNG rendering, audio mastering chain,
│   │                          encoder args, thumbnail scoring, sidecars. Extracted from
│   │                          make_short.py, which then imports it (no behaviour change)
│   └── make_animation.py      NEW: CLI entry for the animation pipeline
├── studio/                    NEW: python package (runs in .venv)
│   ├── story.py               load + validate story specs
│   ├── tts.py                 narration per line/language (subprocess into .venv-tts)
│   ├── timeline.py            measure audio → scene/shot timings → timeline.json
│   ├── align.py               word timings for captions (mlx-whisper on known text)
│   ├── lipsync.py             Rhubarb → per-frame visemes
│   ├── mix.py                 music cues, ducking, SFX placement → master (reuses media_common)
│   ├── overlays.py            captions, headline cards, boon checklists (Indic-shaped)
│   ├── qa.py                  automated checks (see §6)
│   └── publish.py             sidecars + thumbnail + upload_youtube hand-off
├── blender/                   NEW: bpy code run INSIDE Blender (`blender -b -P`)
│   ├── build_scene.py         timeline.json + assets → animated .blend → PNG frames
│   ├── rig_builder.py         character.json + parts → linked rig in the asset library
│   ├── camera.py              shot grammar: push_in, truck, crane, shake, whip_pan…
│   ├── actions.py             pose library, expressions, blink/breath idles, viseme keys
│   └── fx.py                  light burst, embers, dust, fire, divine glow, debris
├── stories/<id>.yaml          story specs (the unit of work)
├── assets/                    characters, backgrounds, props, fx, audio, lexicons
│   ├── characters/<id>/v<N>/  character.json, rig.blend, parts/, face/, mouth/, sheet.png
│   ├── backgrounds/<id>/      layered parallax PNGs + bg.json (depths, light, grade)
│   ├── audio/{music,sfx}/     + licences.csv (one row per file: source, licence, URL)
│   └── lexicon/{hi,kn}.tsv    pronunciation respellings for TTS (Sanskrit names)
└── docs/                      this documentation set
```

The large binary assets (rigs, layers, audio) are not committed to plain git. Either use
Git LFS or keep them in a synced folder with a manifest. That choice is in the
roadmap's open questions.

## 3. Pipeline stages

```
 stories/<id>.yaml
      │ 1 VALIDATE      cast has rigs · locations have backgrounds · every line exists in
      │                 the target language · sources present · cues resolve
      ▼
 2 NARRATE (TTS)      each line → wav, fixed narrator voice + style prompt + seed;
      │               lexicon respellings applied; per-line loudness normalised
      ▼
 3 TIME               line durations + pauses + SFX beats → scene/shot start/end →
      │               work/anim/<id>/<lang>/timeline.json   (the master clock)
      ▼
 4 ALIGN + LIP-SYNC   word timestamps (captions) · Rhubarb visemes per speaking character
      ▼
 5 ANIMATE + RENDER   blender -b -P blender/build_scene.py -- timeline.json
      │               link rigs → stage backgrounds at depth → camera moves → poses,
      │               expressions, idles, visemes → FX → EEVEE → PNG frames (alpha-free)
      ▼
 6 OVERLAYS           captions (script text, word-synced, active-word highlight),
      │               headline cards, on-screen checklists → PNG concat track
      ▼
 7 MIX + MASTER       narration + music cues (ducked) + SFX → existing chain:
      │               highpass → EQ → compressor → limiter → 2-pass loudnorm −14 LUFS
      ▼
 8 ENCODE             ffmpeg overlay + h264_videotoolbox → output/anim_<id>_<lang>.mp4
      ▼
 9 PUBLISH PREP       .srt (from script), .title/.description (with 📖 Source:),
      │               .tags, .thumb.jpg (best rendered frame + shaped text)
      ▼
10 QA                 automated report + human review (accuracy, language, look)
      ▼
11 UPLOAD             upload_youtube.py, private (only when explicitly asked)
```

Each stage writes its output into `work/anim/<id>/<lang>/` and is skipped when its
inputs haven't changed (content-hash cache, like `.cache/` in the cutter). Re-rendering
after a line change re-synthesises only that line.

### Language handling

The language is a render parameter: `--lang hi|kn|en|te|ta`. Animation timing follows
each language's narration, so the timeline is rebuilt per language. The scene builder
stretches holds and idles and never time-warps actions. Rigs, backgrounds and staging
are shared.

### Captions policy for animated Shorts

The `CLAUDE.md` rule "don't caption regional-language dialogue from a Whisper
transcript" exists because Whisper hallucinates on unknown audio. Here **we author the
text**, so captions come from the script and are always correct. Whisper (or the TTS
alignment) is used only for *timing*. Regional-language captions are therefore allowed
and expected in animated Shorts. They must be rendered with complex-script shaping
(see `TOOLING_AND_INSTALLATION.md` §Indic text shaping).

## 4. Story spec (schema)

`stories/<id>.yaml`; the example is `stories/prahlada_narasimha.yaml`.

| Key | Meaning |
|---|---|
| `id, title{lang}, series{name,episode}` | identity |
| `sources[]`, `tradition_notes[]` | required; validation fails without sources |
| `target_seconds, fps, size, style, languages[]` | render targets |
| `cast{role: {rig, voice}}` | every rig must exist in `assets/characters` |
| `music[] {cue, from, to, gain_db}` | music beds spanning scene ranges |
| `scenes[]` | ordered scenes (below) |
| `publish{title, description_footer, comment_prompt, tags, thumbnail_text, made_for_kids, privacy}` | metadata per language |

Scene keys: `id, beat (hook|setup|conflict|confrontation|trigger|climax|resolution|cliffhanger),
location, grade, shot{type, subject, camera[]}` or `montage: true` + `shots[]`,
`action[] {character: {expression, pose, do, fx}}`, `onscreen_text{lang: []}`, `sfx[]`,
`staging` (free-text director's note), `lines[] {speaker, style, <lang>: text}`.

Shot vocabulary (what `blender/camera.py` implements): `extreme_close_up, close_up,
medium_close, medium, two_shot, wide, insert, tracking` × moves `static, slow_push_in,
push_in, pull_out, truck_left/right, crane_up/down, tilt_up/down, whip_pan, snap_zoom,
shake, parallax, slow_motion, freeze_Ns`.

## 5. Director's rules (encoded as defaults)

- A new shot every 2–4 s; nothing static for more than 5 s; idle motion (blink 3–5 s,
  breath, cloth, particles) is always on.
- The hook shot starts mid-motion on frame 1. No black, logo or title card first.
- Wide shot to establish each new location, then close-ups for emotion.
- Low angle for power (Hiranyakashipu), high angle for vulnerability (Prahlada),
  eye-level for intimacy.
- A 0.3–0.6 s silence before the biggest hit. Slow motion only at the climax.
- Every line's emotional style maps to an expression preset and a camera energy level.
- Violence: cut away or silhouette. Never on-screen gore.

## 6. QA (automated checks, run before any upload)

1. Duration within ±1 s of the timeline; 1080×1920; 24 fps; integrated loudness −14 ±1
   LUFS; true peak ≤ −1 dBTP.
2. Frame 1 is not black or uniform; the first shot change comes by 2.5 s; no shot
   exceeds 5 s.
3. Every on-screen character's palette matches `character.json` (sampled ΔE check).
4. The caption text equals the script text (character-for-character); no missing
   glyphs; shaping engine present.
5. The description contains `📖 Source:`, the comment prompt, and no placeholder text.
6. Asset licences: every music/SFX file used has a row in `licences.csv` with a
   commercially usable licence.
7. Human sign-off checklist: scripture accuracy, language naturalness (native speaker
   for Kannada), iconography, dignity, thumbnail.

## 7. What is reused from the existing project

| Existing piece | Reused for |
|---|---|
| `upload_youtube.py` (OAuth, private upload, `--publish-at`, thumbnail set twice, cleanup) | publishing, unchanged |
| Audio mastering chain + two-pass loudnorm in `make_short.py` | the final mix |
| Pillow-PNG caption track via the concat demuxer + `overlay` (this ffmpeg has no libass/drawtext) | captions and text cards |
| `h264_videotoolbox` encode settings | final encode |
| Thumbnail frame scoring (Laplacian sharpness, exposure rejection) + text overlay | covers, picked from rendered frames |
| Sidecar convention (`.srt .title.txt .description.txt .tags.txt .thumb.jpg`) | publish prep |
| mlx-whisper (word timestamps) | caption timing |
| `fetch_source.py` (yt-dlp) | research only (pulling reference metadata), never as content |
| `short-editor` skill pattern | model for a new `story-director` skill (editorial rules for writing specs) |

The repo has **no existing LLM API integration, database or scheduler**. Script writing
is done by Claude in-session (a new `story-director` skill), following the
`short-editor` precedent: "Claude makes the first editorial call". Unattended
generation through the Claude API and a publishing ledger are Phase 6–7 items.
