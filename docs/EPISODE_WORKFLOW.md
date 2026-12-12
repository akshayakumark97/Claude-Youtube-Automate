# Episode workflow: commands, from approved script to private upload

The order every animated episode follows. Each heavy step runs **alone**: never two
of FLUX, TTS, upscale or Blender at once (16 GB RAM). Script gate first: no production
until the user approves the beats and every line (`CLAUDE.md`).

| # | Step | Command / where |
|---|---|---|
| 1 | Script approved | `stories/drafts/<id>.md` → `stories/<id>.yaml` (wording copied verbatim) |
| 2 | New characters | FLUX.2-klein concept (`.venv-img/bin/mflux-generate-flux2`, `flux2-edit` to fix arm counts) → **one** checked design per character shown to the user → cut-out `.venv-seg` rembg BiRefNet → `character.json` → `.venv-seg/bin/python studio/upscale.py base.png base_hd.png --scale 3` → `.venv/bin/python3 -m studio.rig_prep <id>` |
| 3 | Long props (staff, mace, spear) | rigid `parts` on their own bone, never mesh-warp weights |
| 4 | Backgrounds | FLUX.2-klein, no people → `assets/backgrounds/<id>/v1/bg.png` → `upscale.py --scale 2` → `bg_hd.png` |
| 5 | Voices | derive refs in `assets/voices/`, measure on the **output** lines: `.venv/bin/python3 -m studio.pitch <wav>`; speakers ≥2–3 semitones apart; gentle/divine voices use `fx: soft` (no formant drop) |
| 6 | Narration | `.venv/bin/python3 -m studio.narrate stories/<id>.yaml --lang hi` |
| 7 | Dry run | `.venv/bin/python3 scripts/make_animation.py stories/<id>.yaml --lang hi --analyze` |
| 8 | Stills | `... --scene S04 --frames 10,40 --percent 50` |
| 9 | Render | `.venv/bin/python3 scripts/make_animation.py stories/<id>.yaml --lang hi` (~5 min for 66 s) |
| 10 | Audio-only fix | `... --remix` (reuses frames, redoes mix + encode, ~1 min) |
| 11 | **QA before anyone sees it** | `.venv/bin/python3 -m studio.qa stories/<id>.yaml --lang hi`: must pass, then look at `work/anim/<id>/<lang>/qa_sheet.jpg` (mouths, props at full extent, shots). Fix → re-render → QA again. Only then hand it to the user. |
| 12 | Upload (only when asked; private) | see below |

## Upload (private by default; public only on explicit confirmation)

```bash
cd /Users/codilar/youtube-automation
B=output/anim_bhakta_prahlada_ep01_hi
.venv/bin/python3 scripts/upload_youtube.py --file $B.mp4 \
  --title "$(cat $B.title.txt)" --description "$(cat $B.description.txt)" \
  --tags "$(cat $B.tags.txt)" --thumbnail $B.thumb.jpg --category 1 --privacy private
```

Scheduled public release: add `--publish-at 2026-12-13T15:30:00Z` (9 PM IST default).
The token can't read status back: report "upload request completed with
privacyStatus=private", never "verified".

## Status: Bhakta Prahlada Ep 1 (2026-12-12)

- `output/anim_bhakta_prahlada_ep01_hi.mp4` (+ `.srt .title.txt .description.txt
  .tags.txt .thumb.jpg`): **final, user-approved**, 65.9 s, QA passed. Not uploaded.
- New rigs: jaya, vijaya, kumara, vishnu (4 arms, chakra in his right upper hand),
  lakshmi (2 arms). New backgrounds: `vaikuntha_seventh_gate`, `diti_hermitage_storm`.
- Kannada (`--lang kn`): lines are in the spec, but render only after native review.
- All of this is uncommitted on branch `animated-mythology`.
