# Project Vision

## What we are building

A largely automated YouTube channel that publishes **short, cinematic, 2D-animated
stories from Hindu scripture**: the Ramayana, the Mahabharata, the Bhagavata, Shiva and
Vishnu Puranas, the Upanishads, and the devotees, sages and deities in them. The
audience should feel they watched a small animated film, not an AI slideshow with a
robotic voice.

- **Format:** YouTube Shorts, 9:16, 1080×1920, 24 fps, 30–60 s, one self-contained
  story or one episode of a series.
- **Languages:** every episode in Hindi, Kannada and Telugu (decided 2026-12-13), posted one at a time; English and Tamil later. Language is a
  per-render parameter, not a fork of the pipeline.
- **Identity:** a recognisable house style (adopted 2026-12-13: v2 "painted cel" 2D animated-film style,
  see `CHARACTER_DESIGN_GUIDELINES.md`), a consistent cast of rigged characters,
  storyteller narration, and **scripture citations in every description**.
- **Quality over volume.** A few excellent Shorts a week beat daily filler. YouTube's
  July 2025 "inauthentic content" policy (renamed from "repetitious content") also
  penalises mass-produced, template-identical uploads. Every episode must be a
  distinct, researched story.

## Why this niche

Mythology storytelling is an evergreen, high-search, high-share category in India. The
Shorts we studied (Dec 2026) show 60-second animated Ramayana retellings reaching
~190k views on channels with under 10k subscribers, so the format can break out even
from a new channel. The gaps we can own are **Kannada-language animation**,
**lesser-known Puranic stories**, and **source-accurate storytelling** that separates
scripture from later tradition. Details are in `CONTENT_STRATEGY.md`.

## What this repository already is

Until December 2026 the repo was a **long-video → Short cutter**
(`scripts/make_short.py`): it transcribes a source video, cuts it down to dialogue,
reframes to 9:16, captions with Pillow PNGs, loudness-normalises, writes metadata
sidecars and a thumbnail, and uploads privately via `scripts/upload_youtube.py`.
`CLAUDE.md` and `README.md` document it. **That tool stays and keeps working.** The
animation pipeline is a new sibling that reuses its proven pieces (encoding, audio
mastering, Indic-capable caption rendering, thumbnail scoring, metadata sidecars, the
YouTube upload). It does not replace it.

## Principles

1. **Accuracy.** No invented religious facts. Scripture and later tradition are
   labelled. Sources are cited. (`STORY_LIBRARY.md`.)
2. **Consistency.** Characters are rigs, drawn once and reused. (`CHARACTER_DESIGN_GUIDELINES.md`.)
3. **Retention by design.** Hook in 3 s, a visual change every ~1.5–3 s, an open loop
   until the end, a payoff. (`CONTENT_STRATEGY.md`.)
4. **Local, free, open source, commercially licensed.** Every model and asset is checked
   for licence before use. Nothing non-commercial (NC) goes into a monetised video.
   (`TOOLING_AND_INSTALLATION.md`.)
5. **Human in the loop where it matters.** Claude drafts the story, script and storyboard;
   a human approves the script (accuracy and language) and the final cut before upload.
   Upload stays private until explicitly made public.
6. **Evolve, don't replace.** Preserve the working Shorts cutter and the upload flow.

## Documents

| Doc | What it holds |
|---|---|
| `PROJECT_VISION.md` | this file |
| `CONTENT_STRATEGY.md` | competitor and trend research, the 30–60 s formula, language and SEO, policy |
| `STORY_LIBRARY.md` | the story catalogue with sources and version notes; prototype story entry |
| `CHARACTER_DESIGN_GUIDELINES.md` | house style, rig format, iconography, consistency rules |
| `ANIMATION_PIPELINE.md` | architecture of the animation pipeline and its file formats |
| `TOOLING_AND_INSTALLATION.md` | tool comparison, licences, install plan for this Mac |
| `DEVELOPMENT_ROADMAP.md` | phases, what's done, what's next |
