# Development Roadmap

Each phase ends in something that can be watched or checked. Quality before volume.

## Status (2026-12-12)

| Phase | Status |
|---|---|
| 1. Audit existing project | **done**: see "Audit findings" below |
| 2. YouTube trend research | **done**: `CONTENT_STRATEGY.md` |
| 3. Technology selection | **done**: tools installed and smoke-tested 2026-12-12 (`TOOLING_AND_INSTALLATION.md` §8) |
| 4. Prototype (Prahlada & Narasimha) | **scripted**: `stories/prahlada_narasimha.yaml` (needs accuracy + Kannada review) |
| 5. Character and asset library | designed: `CHARACTER_DESIGN_GUIDELINES.md` |
| 6. Automation | designed: `ANIMATION_PIPELINE.md` |
| 7. Quality and scaling | not started |

## Audit findings (Phase 1)

- The repo is a **long-video → Short cutter**: `make_short.py` (1,100 lines: probe,
  letterbox/burned-sub detection, mlx-whisper transcription, exact-duration cut planner,
  Pillow captions, audio mastering, videotoolbox encode, thumbnail scoring, sidecars),
  `fetch_source.py` (yt-dlp), and `upload_youtube.py` (OAuth `youtube.upload` scope,
  private upload, scheduling, thumbnail set twice, safe cleanup). Documented in
  `README.md`, `CLAUDE.md` and the `short-editor` skill. Caches are in `.cache/`.
- **No** script-generation code, LLM/API integration, database, scheduler, analytics
  or animation code exists. Editorial work is done by Claude in-session.
- `work/` shows earlier devotional experiments (Hanuman/Rama bhajan mashups with BGM).
  The audience direction is consistent with the new plan.
- **Bug found, fixed 2026-12-12:** Pillow had no `raqm`, so Indic captions and thumbnail text were
  mis-shaped (details in `TOOLING_AND_INSTALLATION.md` §2). `CLAUDE.md` previously called
  Arial Unicode "verified" for these scripts; that verified glyph coverage, not shaping.
- `CLAUDE.md.bak` (30 KB, untracked, `*.bak` ignored) is an older CLAUDE.md. It's
  harmless but stale; delete it only when you decide to.
- **Second bug found (pre-existing), fixed 2026-12-12 (`probe` now reports display size):** `make_short.py --analyze` crashes in
  `detect_burned_subs` on `input/rimal.mp4`, a phone video stored 988×720 with a −90°
  rotation flag. Letterbox detection uses the rotated 720×988 frame, but the detector
  reshapes frames with the stored size (`IndexError: index 720`). Any rotated phone
  source will hit this. `--keep-subs` avoids the detector.
- The OAuth scope can't read analytics: performance tracking (pipeline step 18) needs
  an added `yt-analytics.readonly` scope, which means re-consent by the user.

## Phase 4: Prototype, one complete animated Short (next)

Goal: `output/anim_prahlada_narasimha_hi.mp4`, then `_kn`, at 1080×1920/24 fps,
~58 s, private upload only when asked.

| Step | Deliverable | Done when |
|---|---|---|
| 4.0 | ✅ Shaping fix: `libraqm` + skia | done: `make_short.py` now picks a correct bold face per Indic script (Kannada Sangam MN, Kohinoor Devanagari/Telugu, Tamil Sangam MN); verified on a real render |
| 4.1 | ✅ Install Blender LTS, Rhubarb (arm64 build), `.venv-mio`, `.venv-img`, `.venv-seg` | done. `.venv-tts` (Parler) and the FLUX.2-klein model were uninstalled 2026-12-13 as unused |
| 4.2 ✅ | **Voice test** (2026-12-12: Indic-Mio `storyteller_female_warm` approved by user (first mislabelled "male"; measured 280 Hz); `king_deep` = same reference lowered 21 semitones, 116 Hz, plus the `giant` voice FX (studio/media.py; bass approved by user 2026-12-12: 56% of energy at 60–120 Hz); narrator re-voiced 2026-12-12 as `narrator_male_bold` (same reference −3 semitones, ~140 Hz adult male) because Prahlada had been falling back to the narrator voice; Prahlada now has his own `child_soft` (the approved 280 Hz voice); lexicon `assets/lexicon/hi.tsv`; Whisper round-trip QA) : 5 lines × (Parler Rohit/Divya, Suresh/Anu, Indic-Mio) | user/native speaker picks the narrator voice |
| 4.3 ✅ | **Style test** (2026-12-12: designs approved; reads as clean devotional cartoon with gold ornament rather than true Mysore painting) : 3 concept frames in the house style (Mysore flat 2D) | user approves the look |
| 4.4 ◐ | Rigs (2026-12-12: Prahlada + Hiranyakashipu built as mesh-warp puppets with cut-out arm parts, blink + 8 visemes; Narasimha designed, not rigged; 3/4 views and extra expressions not started) — originally:  Prahlada, Hiranyakashipu, Narasimha (front + 3/4, 8 expressions, 9 visemes, 6 poses) | model sheets approved |
| 4.5 ◐ | Backgrounds (2026-12-12: sabha at dusk done, single layer, 2x upscaled) — originally:  throne room, gurukul, corridor, sabha at dusk/threshold, cliff, pyre, Vaikuntha gates | parallax layers + `bg.json` |
| 4.6 ◐ | (2026-12-12: one `blender/build_scene.py` plays baked tracks; direction lives in `studio/render_scene.py`) — originally: `blender/rig_builder.py`, `camera.py`, `actions.py`, `fx.py`, `build_scene.py` | S01 renders correctly in isolation |
| 4.7 ◐ | (2026-12-12: narrate, timeline, rig_prep, upscale, media, render_scene exist; S07 renders end to end in ~30 s; `make_animation.py` not yet) — originally: `studio/` tts → timeline → lipsync → overlays → mix; `scripts/make_animation.py --analyze` | dry run prints a timeline with all scenes, no missing assets |
| 4.8 | Full render + QA report | QA passes; render time per frame measured |
| 4.9 | Review with the user → iterate → Kannada version | approved for private upload |

## Phase 5: Character and asset library

- The core cast for the first three series: Vishnu, Krishna (child/youth), Rama (prince/
  exile/king), Sita, Lakshmana, Hanuman, Ravana, Shiva, Parvati, Ganesha, Narada,
  Brahma, Dhruva, a generic sage, generic asura/deva/villager rigs (palette-swappable).
- Background kit: palace, forest ashram, river, ocean, battlefield, Kailasa, Vaikuntha,
  village (Vraja), temple. Each in `dawn/day/dusk/night/divine` grades.
- FX library: divine aura, chakra spin, arrows, fire, water splash, dust, petals, lightning.
- Audio house library with `licences.csv`.
- Auto-generated model sheets; palette QA.

## Phase 6: Automation

- Extract `scripts/media_common.py` from `make_short.py` (no behaviour change, verified
  by re-rendering an existing cut byte-for-duration).
- `story-director` skill: research → spec writing rules (sources, version notes, hook
  scoring, word budget, shot grammar), the counterpart of `short-editor`.
- `make_animation.py` end to end: `--analyze`, `--lang`, `--upload` (private), `--publish-at`.
- Story-library index (YAML/CSV) with status per story and language.
- Optional: unattended spec drafting via the Claude API (with human approval gates).

## Phase 7: Quality and scaling

- **Publishing ledger** (`output/ledger.csv`: story, lang, video id, publish time, title
  variant) and **analytics** via a separate read-only OAuth scope
  (`yt-analytics.readonly`): viewed-vs-swiped, average % viewed, engaged views, subs per
  Short.
- A/B hook variants (first-line variants rendered from the same spec).
- Long-form compilations (5–10 min) from existing Shorts for monetisation.
- More languages (en, te, ta): narration + text + metadata only.
- Cadence target after the prototype: 3 Shorts/week/language, scaling only when QA
  pass rate and retention hold.

## Open questions for the user

1. ~~**Art style**~~ **Decided 2026-12-13:** house style v2 "painted cel" (see
   `CHARACTER_DESIGN_GUIDELINES.md` §1). Ep 1 stays in v1; the cast and backgrounds are
   being redrawn as v2 for Ep 2 onwards.
2. **Narrator:** TTS voice, or a human narrator recorded or cloned with consent?
3. **Channel:** publish to the same channel as the current trailer-cut Shorts, or a new
   dedicated channel (recommended: mixed content confuses the algorithm and the
   audience)? A new channel means a new OAuth token, which you create yourself.
4. **Languages:** decided 2026-12-13: every episode in Hindi, Kannada and Telugu, posted
   one at a time on the same channel. Still open: one channel per language long-term?
5. **Made for kids:** yes/no (legal designation, affects comments and ads).
6. **Assets in git:** Git LFS, or a synced folder with a manifest?
7. **Kannada reviewer:** who signs off Kannada scripts?
