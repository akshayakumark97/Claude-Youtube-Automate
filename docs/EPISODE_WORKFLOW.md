# Episode workflow: commands, from approved script to private upload

The order every animated episode follows. Each heavy step runs **alone**: never two
of FLUX, TTS, upscale or Blender at once (16 GB RAM). Script gate first: no production
until the user approves the beats and every line (`CLAUDE.md`).

| # | Step | Command / where |
|---|---|---|
| 1 | Script approved | `stories/drafts/<id>.md` → `stories/<id>.yaml` (wording copied verbatim) |
| 2 | New characters | House style v2: Z-Image-Turbo concept (`.venv-img/bin/mflux-generate-z-image-turbo --base-model z-image-turbo --model deepsweet/Z-Image-Turbo-6B-MLX-Q8 --steps 9`, style text in `work/design/v2/cast/prompts_v2.json`; one image per character, and if it fails the iconography check, fix the prompt and regenerate that one image) → **one** checked design per character shown to the user → cut-out `.venv-seg` rembg BiRefNet → `character.json` → `.venv-seg/bin/python studio/upscale.py base.png base_hd.png --scale 3` → `.venv/bin/python3 -m studio.rig_prep <id>` |
| 3 | Long props (staff, mace, spear) | rigid `parts` on their own bone, never mesh-warp weights |
| 4 | Backgrounds | Z-Image-Turbo (v2 painted gouache), no people → `assets/backgrounds/<id>/v1/bg.png` → `upscale.py --scale 2` → `bg_hd.png` |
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
  --tags "$(cat $B.tags.txt)" --thumbnail $B.thumb.jpg --category 1 --privacy private \
  --language hi        # hi / kn / te: sets video + title/description language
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

## Status: Ep 2 (2026-12-13, later)

- Script **revision 2** approved in hi, kn, te together (storytelling rules,
  `CONTENT_STRATEGY.md` §3a); spec rewritten (`stories/bhakta_prahlada_ep02.yaml`):
  cinematic shot plan per scene (`camera_style: cinematic`), `highlight:` key word per
  line, `signoff: true` on S11.
- Pipeline: gold key word in captions (`media.highlight_marks`, `render_caption(marks=)`),
  the Wonderframe sign-off (`Scene.signoff`, `fxart.signoff_frame/mark`; the timeline
  holds 2.9 s after the last line when the last scene has `signoff`).
- Art QA: 4 backgrounds pass; Hiranyaksha and Varaha pass; Varuna regenerated once
  (first try wore East-Asian wizard robes, `varuna_s606_rejected.png`). The 3 designs
  (`work/design/v2/ep02_cast_designs.jpg`) approved by the user.
- Rigs built (`assets/characters/{hiranyaksha,varuna,varaha}/v2/`, sheet
  `work/design/v2/rig_test_sheet_hiranyaksha_varuna_varaha.jpg`). `rig_prep` gained
  `mouth.light` (refill a white moustache from skin), `mouth.reach` (refill only near the
  mouth) and `front.min_luma` (a light front layer). Varaha: capsule head weight, one eye,
  no mouth. The 4 Ep 2 backgrounds are upscaled (`bg_hd.png`).
- Rendered 2026-12-13 (not uploaded): `output/anim_bhakta_prahlada_ep02_{hi,kn,te}.mp4`,
  63.5 s / 68.4 s / 70.0 s (targets per language: approved lines are not cut). Voices:
  `asura_brash` = narrator ref +5 st (~194 Hz on the lines), `varuna_elder` = narrator ref
  -8 st + `fx: soft` (~105 Hz). Seeds picked by readback/length: hi S04 11, kn S06 23,
  kn S11 59. QA: all pass except te S11 waveform corr -0.01, a false alarm (envelope corr
  0.85, readback 0.86 = clean take; the closing flute masks the waveform metric).
- Pipeline fixes found here: puppet body + face layers render DITHERED (Eevee sorted
  BLENDED objects by centre and hid blinks/mouths on close low cameras); "until the end"
  layers now include a scene's last frame; `char(shadow=False)`; `bg_plane` follows the
  story's art version; new fx (earth globe, ripple, fg column, bubbles) and sfx
  (splash_dive, underwater_rumble, water_lap); grade `night`.
- Open: native-speaker review of kn and te audio; upload only when asked.
- Telugu published 2026-12-14 at the user's request. YouTube: upload request completed
  with privacyStatus=private + publishAt 2026-12-14T03:30:00Z (9:00 IST),
  https://www.youtube.com/watch?v=ElQlKcp7LVo, thumbnail set. The title first failed
  `invalidTitle`: YouTube caps titles at 100 characters and the te title was 107, so the
  trailing " #Shorts" was dropped (99 chars; #Shorts stays in the description). Check
  title length before every upload. Instagram: Reel shared PUBLIC via the Chrome web
  uploader, using the 9.6 MB copy `output/anim_bhakta_prahlada_ep02_te.instagram.mp4`
  (same 2-pass recipe), cover = `.thumb.jpg`, caption = `.instagram.txt`, Original
  ratio, AI label off, Facebook off.
- Kannada published 2026-12-15 at the user's request. YouTube: upload request completed
  with privacyStatus=private + publishAt 2026-12-15T03:30:00Z (9:00 IST),
  https://www.youtube.com/watch?v=B6MtGF4u3Uo, thumbnail set, category 1, language kn;
  tags = the sidecar tags + "story, mythology, action, slow, 2d animated story" (user
  asked for these). Instagram: Reel shared PUBLIC via the Chrome web uploader, 9.3 MB copy
  `output/anim_bhakta_prahlada_ep02_kn.instagram.mp4` (2-pass 950k), cover = `.thumb.jpg`,
  caption = `.instagram.txt` (new, adapted from the te caption), Original ratio, AI label
  off, Facebook off.
  `asura_brash` / `varuna_elder`, recipe `studio/recipes/bhakta_prahlada_ep02.py` with the
  cinematic angles, then narrate/stills/render/QA per language.

## Status: Ep 1 Telugu (2026-12-13)

- `output/anim_bhakta_prahlada_ep01_te.mp4` (+ sidecars): rendered in **house style v2**
  (`lang_style: {te: painted_cel}` in the spec; hi keeps v1), 71.7 s at 1.08x
  (`target_seconds: {te: 71}`: Telugu speech runs ~7 s longer). Telugu lines approved by
  the user. Takes for S06/S10/S11 picked by Whisper readback (`seed_te`). QA: all checks
  pass except S05's waveform correlation, a false alarm (envelope 0.76, readback matches
  the clean take). Not shown to a native speaker yet. YouTube: upload request completed
  2026-12-13 with privacyStatus=private (https://www.youtube.com/watch?v=Gnypy9kR5gg),
  thumbnail set. Instagram: Reel shared PUBLIC 2026-12-13 on @wonderframe.animation via the
  web uploader in Chrome (no API token yet). Chrome's upload limit is 10 MB, so it used a
  9.5 MB copy `output/anim_bhakta_prahlada_ep01_te.instagram.mp4` (libx264 2-pass ~1 Mbit/s,
  visually the same as the master); cover = `.thumb.jpg`; caption = `.instagram.txt`;
  Facebook cross-post off; AI label off (not realistic imagery).
- Fixed on the way: fx cache keyed by name only (the "Part 2" card and eye glows would
  have reused the Hindi/v1 images); Telugu captions overflowing (chunks now split to fit
  90% width; Hindi chunks unchanged).

## Status: handoff 2026-12-13 (pick up here)

**Rules in force:** every episode ships in hi, kn, te (separate renders, posted one at a
time); one image per character/background (regenerate only on failed QA); one heavy job
at a time; QA before showing the user; nothing committed, no binaries in git.

**Done**
- House style v2 rigs for all 8 Prahlada-story characters: `assets/characters/<id>/v2/`
  (test sheet `work/design/v2/rig_test_sheet_v2.jpg`). Renders pick versions by
  `studio/story.py: asset_dir` (cast pin > `style:` > newest), so Ep 1 stays v1.
- v2 backgrounds for 11 existing locations in `assets/backgrounds/<id>/v2/bg.png`
  (**not upscaled yet**: run `upscale.py ... --scale 2` → `bg_hd.png` for each).
- Ep 2 script approved (`stories/drafts/bhakta_prahlada_ep02.md`), spec written
  (`stories/bhakta_prahlada_ep02.yaml`, hi/kn/te, rigs pinned v2). Ep 1 spec gained
  Telugu lines (hi/kn untouched). kn and te need native review before publishing.

**Finished after the handoff was written (all 7 files exist, not yet QA-checked)**
- Generation chain: Ep 2 backgrounds `svarga_court_empty`, `vibhavari_city`,
  `ocean_deep`, `ocean_surface_earth` (→ `work/design/v2/bg/<id>_s606.png`), then
  characters `hiranyaksha`, `varuna`, `varaha` (→ `work/design/v2/cast/<id>_s606.png`).
  Re-run `work/design/v2/bg/run_bg.sh` with `LOCS="..."` / `work/design/v2/cast/run_ep02.sh`
  for anything missing (both skip files that exist).

**Next, in order**
1. QA the 4 Ep 2 backgrounds and 3 designs (Varaha is a side-view boar with nothing on
   his tusks; the Earth becomes a separate globe prop on the head bone; Hiranyaksha
   golden-eyed). Show the user the 3 designs, one each.
2. Regenerate the gurukul background (prompt fixed; the first try put green sticks on the
   reading stand): `LOCS=gurukul work/design/v2/bg/run_bg.sh`.
3. Upscale every v2 background (step 4 above).
4. **User asked: render Ep 1 in Telugu.** Test one Telugu line on Indic-Mio first
   (untested in te; check it with a Whisper readback), then
   `studio.narrate stories/bhakta_prahlada_ep01.yaml --lang te`, measure voices,
   `make_animation.py ... --lang te`, then `studio.qa ... --lang te` before showing.
5. Ep 2: rig the 3 new characters, make `asura_brash` and `varuna_elder` voice refs
   (≥2–3 semitones from the narrator at 140 Hz), write `studio/recipes/bhakta_prahlada_ep02.py`
   (model: the ep01 recipe), narrate/render/QA in hi, then kn and te.
