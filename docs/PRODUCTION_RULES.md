# Production rules

Standing rules the user has set while building this project, with the reason behind each.
They apply to every session and every contributor. `CLAUDE.md` holds the environment facts
and hard safety rules; this file holds the working rules for the animated channel and the
trailer cutter. When a rule here changes, update this file in the same commit.

## 1. Animated episodes: story and script

- **Script gate.** Never start production (voices, art, recipe, render) until the user has
  approved the episode's story beats *and* every line of narration and dialogue. Changing a
  script after rendering wastes heavy compute.
- **Episodes, not summaries.** Big stories become a numbered series of small, detailed
  episodes (one event each, told with its specifics), never one 60 s summary. Propose the
  episode breakdown with scripture sources first, then a per-episode script.
- **Three languages, drafted together.** Every episode ships in Hindi, Kannada and Telugu
  (`languages: [hi, kn, te]`). Draft all three (plus an English meaning column) in one
  approval round. Each language is its own render (timing, lip-sync and captions follow its
  narration), and Kannada and Telugu need native-speaker review before render.
- **Storytelling (from Ep 2 on).** `docs/CONTENT_STRATEGY.md` §3a: a paradox or hidden-fact
  hook, told through the less-known character, short lines with place signposts, a twist
  that pays off the hook, a quiet reframing image before the cliffhanger card, and our own
  sign-off ritual. Never invent facts to make an angle work.
- **Scripture first.** Cite the source in every description, label later tradition as
  tradition, and depict deities with dignity, with violence only in silhouette.

## 2. Art and design

- **One design per item.** Generate exactly one image per character or background (single
  seed, careful prompt). Check iconography yourself (arm count, attributes, tilak, costume)
  before showing it. If it fails, fix the prompt or edit the image and make one more. Never
  show seed variants to choose between.
- **House styles.** Prahlada and the general channel use house style v2, "painted cel"
  (`docs/CHARACTER_DESIGN_GUIDELINES.md` §1, Z-Image-Turbo Q8). Ep 1 stays v1 Mysore. The
  **Ramayana series** uses the richer ornate look from the user's reference sheet, but
  Valmiki's details win where they conflict: exile bark garments and matted hair for Rama
  and Lakshmana, Hanuman disguised as a *human* bhikshu, and Valmiki as the on-screen
  narrator.
- **Frozen designs.** Characters are frozen rigs, never regenerated per scene. New designs
  need the user's approval before an episode uses them.
- **No NC licences** in any published video (models or assets).

## 3. Animation, camera and action

- **Eye-level camera only.** Wides, mediums, two-shots and close-ups, varied by lens
  (24–100 mm) and distance, with slow push-ins or pull-backs. No low, high, worm's-eye or
  dutch angles. The camera translates only: shake never tilts or rolls. To show more sky
  or a towering figure, use the lens shift (7th camera value), not a tilt.
- **Action is limited animation in Blender.** One key-pose drawing per beat (wind-up →
  impact → aftermath), swapped on cuts and sold by flash frames, light streaks, speed
  lines, decaying shake, glow build-up and impact bursts. The kit is in
  `docs/ANIMATION_PIPELINE.md` §5. AI image-to-video was evaluated and **not adopted**
  (`docs/AI_VIDEO_EVALUATION.md`). Keep Eevee motion blur off; it smears across cuts.
- **Stay 2D.** Cut-out rigs on planes in Blender. Don't propose 3D characters unless the
  user asks.

## 4. Physics check (never skip)

Every beat must be physically right. For each key pose ask what the physical state must be,
then zoom in on the frame to check it:

- **Weapons and props** are in the state the beat implies. After a release the bowstring is
  straight, not still V-shaped. When a pose is derived by erasing a prop, no fragments of
  it remain and everything the change affects is redrawn.
- **Contact.** Feet, hooves and wheels touch the ground with contact shadows. Props rest;
  nothing floats.
- **Wind.** Cloth, banners, hair, dust and embers all agree on one wind direction.
- **Light.** A new source (a divine glow, fire) reaches the figures: rim light on the edges
  facing it, figures backlit when it is behind them, shadows thrown away from it.

## 5. QA before showing anything

Never show a render that hasn't passed. Order of work: check → fix everything → re-render →
check again, then hand over.

1. Mouth overlays cover the whole painted mouth (crop 3+ speaking frames per speaker).
2. Long props are rigid parts, never mesh-warped. Check the frame of maximum rotation.
3. Render every gesture at its peak, not just mid-scene frames.
4. Voices: measure F0 (`python3 -m studio.pitch`) and low-band share on the processed line.
   Male ~85–155 Hz, female ~165–255, child ~250–400. Never trust a voice's filename.
   Divine and gentle characters must not sound bassy. Keep speakers 2–3+ semitones apart.
5. Check the final mp4, not scene stills: scenes in script order, every line audible in its
   window, lip-sync on the right speaker.
6. Physics pass (§4).
7. Tool: `.venv/bin/python3 -m studio.qa stories/<id>.yaml --lang <l>`.

## 6. Machine and repository

- **One heavy job at a time** (16 GB RAM): mflux, TTS, Real-ESRGAN, BiRefNet and Blender
  renders run sequentially, one image at a time. Check
  `pgrep -fl "mflux|tts_mio|upscale|Blender"` before starting one.
- **No binary assets in git.** Commit code, docs, story specs and text rig files only
  (`character.json`, `rig.json`, `LICENCES.md`). Images, audio and video stay on the Mac
  (`.gitignore` covers them). Check `git diff --cached --name-only` before every commit.
  Back up `assets/` after new characters are approved.
- **Remove unused tools.** When a tool, model or venv is replaced or abandoned, list it
  with its size and why, get the user's OK, then remove it and update the docs and the
  licence ledger.

## 7. Trailer-cutter Shorts (`make_short.py`)

- **Always ask the aspect ratio or size** before rendering a Short, batched with the
  candidate presentation.
- **Fill the vertical frame.** When letterbox leaves too much black, prefer `--layout crop`
  over `fit` or `blur`, even if a peripheral name card gets cropped. Deviate only when the
  crop would cut the actual payoff (a face, the key action).
- **Captions by language.** English: caption from Whisper. Regional language: caption only
  from burned-in subtitles. If there are none, render with no captions; never use a
  Whisper transcript of the regional language.
- **Story context before cutting.** Read the source's real metadata, search the plot when
  the stakes aren't clear, and look at frames around the window. Transcript cleanliness
  filters out unusable spans; it must not choose the best one.
- **SEO always.** Lead the title with the highest-value search term, front-load the
  description, order tags by value, and always generate a thumbnail
  (`--thumbnail --thumbnail-text`). Never claim anything untrue to rank.
- **Content ID.** Recent studio trailers get blocked fast. A grey thumbnail or
  `404 videoNotFound` right after upload usually means a block, not a bug: check Studio.
  Add a rights disclaimer at upload time; the user handles disputes.

## 8. Publishing

- **Upload private** unless the user explicitly confirms public.
- **Default schedule time** is 9:00 PM IST (`--publish-at ...T15:30:00Z`). Don't ask for a
  time; an explicit time from the user wins. Stagger the three language versions on
  different days.
- **Channel:** Wonderframe Jeevanchitra, @wonderframe.animation (YouTube and Instagram).
  Use the name and handle in descriptions and thumbnails. Don't propose another rename.
