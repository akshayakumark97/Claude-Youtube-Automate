# AI Video: Evaluation (draft, 2026-12-13)

**Status: exploration only. Nothing here is adopted** (hosted test done 2026-12-17; user: not yet). Action is done in Blender with limited animation instead: adopted 2026-12-17, see `ANIMATION_PIPELINE.md` §5. `ANIMATION_PIPELINE.md` still
rejects generative video as the main pipeline; this doc asks whether it should come back
as a *supplement*. The decisions at the end are the user's.

## 1. Why this came up

The user liked the art and motion of a reference Reel: createdbyvaibhav, "Krishna vs
Kaliya", "Animation Style Series Ep. 1" (27 s, 16:9, music only). What it has that our
cut-out rigs can't easily give:

- **Painterly look:** brush-textured skies and mist, sketchy ink outlines, cel shading,
  a muted teal/slate palette where only the hero carries saffron and gold.
- **Full motion:** water that splashes and settles, a serpent that coils, hair and cloth
  in wind, camera moves through the scene.

The **look** can be reproduced with our rigs (restyle the art; see the separate
house-style decision). The **motion** almost certainly needs either hand animation or
an image-to-video (I2V) model. That second part is what this doc evaluates.

Storytelling lessons from the second reference (maya_effects, Urmila) are separate and
apply whatever we decide here.

## 2. The proposal: hybrid, not a replacement

Characters keep acting through **frozen rigs** (dialogue, expressions, lip-sync,
gestures). AI I2V is used only for **hero shots** that rigs do badly:

| Use AI I2V for | Keep on rigs |
|---|---|
| water, fire, storms, smoke, divine light | any line of dialogue (lip-sync) |
| creatures and large forms moving (Kaliya's coils, Narasimha bursting from the pillar, in silhouette) | close-ups of deity faces |
| establishing shots with a camera move | anything where a character must match the model sheet exactly |
| transitions between locations | |

Rules if adopted:

1. **Start frame is always ours.** Each clip starts from a keyframe we composed from the
   frozen character art and our own backgrounds, never from a text prompt alone. The
   model animates our image; it doesn't design anything.
2. **Short clips:** 2–4 s, at most ~25% of an episode's runtime. The rest is rigged.
   This keeps the channel clear of YouTube's "inauthentic content" concerns and keeps
   per-episode work visible.
3. **Frame-by-frame QA:** AI motion warps faces, hands, arm counts and iconography.
   Every clip is checked like `feedback_animation_qa_before_showing` says, plus deity
   dignity: a distorted deity face is a reject, not a "minor artefact".
4. **Licence ledger:** every model gets a row with its exact revision and licence, as
   for FLUX.

## 3. Options

### A. Local, open weights (fits our "local, free" principle)

| Model | Licence | On this Mac (M5, 16 GB) | Verdict |
|---|---|---|---|
| **LTX-2.3 / 2.5** (Lightricks) | **LTX-2 Community Licence**: free for commercial use by entities under **$10M annual revenue**, affiliates counted together; paid above that. Not NC, but not open source either. | MLX port [`dgrauet/ltx-2-mlx`](https://github.com/dgrauet/ltx-2-mlx) ships int4 packs and says they fit 16 GB with `--distilled`. Speed unknown here. | **Best candidate to test.** Needs your OK on the licence. |
| **Wan 2.2** (Alibaba) | **Apache-2.0** (the cleanest) | I2V is the 14B model; reports put its memory far above 16 GB. The 5B TI2V model might run heavily quantized, but nobody has published timings on 16 GB. | Licence ideal, hardware likely too small. Test only if LTX fails. |
| Wan 2.5+ | not released as open weights | — | n/a |
| HunyuanVideo 1.5 | Tencent licence (territory exclusions); heaviest | too big | Rejected. |

The "one heavy job at a time" rule applies: a video model can't run next to FLUX, TTS or
Blender.

### B. Hosted, paid

Kling 3.x, Veo 3.1, Seedance 2.0 and Runway Gen-4.5 all offer reference images to keep
characters consistent across shots. Common terms:

- **Free tiers are usually watermarked and/or non-commercial**, which our NC rule bans.
  Only paid-plan output is usable.
- Indicative prices from roundups (not verified against official pages): Veo API from
  ~$0.03/s (Lite, no audio); Kling ~$0.08/s; Runway 60 credits per 5 s on $12–76/month
  plans.
- **Rough per-episode cost:** ~10 hero clips × 4 s, ×3 for retries = ~120 s generated,
  so roughly **$4–12 per episode** at those rates. An estimate, not a quote.
- Account creation and payment are the user's to do. Claude never enters payment
  details.
- Hosted output carries SynthID/C2PA markers, so Instagram may show an "AI info" tag.

## 4. Platform policy (checked 2026-12-13, mostly secondary sources)

- **YouTube:** the altered/synthetic disclosure is for **realistic** content. Stylised
  animation doesn't need it. Disclosing doesn't affect monetisation. The real risk is
  the inauthentic-content policy (mass-produced, low-effort, templated), judged at
  channel level, which the hybrid rules above are meant to avoid.
- **Instagram:** disclosure is required for photorealistic video, audio and (from
  2026-12-02) images. Cartoons don't need a label. Unlabelled realistic AI loses reach;
  a label itself isn't penalised. Posts can be auto-tagged "AI info" from C2PA/SynthID
  markers.
- **Religious sensitivity** (`CONTENT_STRATEGY.md` §5) matters more with AI video:
  warped deity faces or extra limbs are exactly what draws complaints.

## 5. Proposed test (nothing runs until approved)

1. **Pick one shot** we already own: Ep 1's Vaikuntha gate with the two gatekeepers, or a
   new Kaliya-style water shot from a FLUX keyframe in the restyled look.
2. **Local:** install `ltx-2-mlx` in its own venv (`.venv-video`), download the int4
   pack (exact size confirmed with the user before downloading), generate a 3 s
   1080×1920 (or the model's nearest) clip from the keyframe. Record time, peak memory
   and quality.
3. **Optional hosted comparison:** the user generates the same shot on one paid service
   with the same keyframe.
4. **Judge** both against the rig version for: character drift, deity dignity, the
   painterly look, and how it cuts against rigged shots.

### Status of the local test (2026-12-13)

Sized but **not run: the user declined the download.** The 2.3 int4 distilled path
needs ~28.5 GB, fetched file by file: transformer-distilled-1.1 11.3 GB, connector
6.3, VAE enc+dec 1.45, 2× upscaler 1.0, vocoder 0.26 (from `dgrauet/ltx-2.3-mlx-q4`,
LTX-2 Community Licence), plus `mlx-community/gemma-3-12b-it-4bit` 8.1 GB (Gemma Terms
of Use) as the text encoder. Passing the repo id to the CLI would `snapshot_download`
the whole 60 GB repo, so use a local pack directory. 2.5 int4 needs ~28 GB just to
load the model and is gated, so it's not an option on 16 GB.

### Hosted test plan (2026-12-17): Hanuman's leap across the ocean

**Why now:** the user studied two more AI-anime reference Reels (hollowxcreative, "Durga vs
Shumbha–Nishumbha", made with Animeblip; pataka.ai, "Jatayu scene"). Both are AI image +
image-to-video: 1.5–3 s held shots with small motion, and the action is implied by cuts
(wind-up → release → aftermath), blur and sound. The Jatayu reel holds its characters
steady; the Durga reel drifts. The user chose a **Ramayana action scene** for a hosted I2V
test: **Hanuman's leap from Mount Mahendra** (Valmiki, Sundara Kanda, sarga 1), as **one
wordless test** (no narration, so no script lines to approve; any episode built from it
goes through the script gate). The local LTX path stays declined (download size, 16 GB
RAM).

**Why this scene:** big motion with no bloodshed; it follows on from the interval scene
(Hanuman's true-form reveal); the character is already approved (`assets/characters/
hanuman/v3`, ramayana_epic style, seed 707); sky, sea, rock and flowers are where I2V is
strongest.

**What Valmiki describes (sarga 1; verse numbers to check against the Gita Press text
before any description cites them):** Hanuman on Mahendra grows in size and presses the
mountain down with his hands and feet; the mountain shakes, streams burst from it,
coloured mineral streaks run, creatures flee the caves; flowers from the trees he shakes
loose follow him into the sky; his shadow races across the sea below. Nothing beyond that
is added.

**Two clips, 5–6 s each, 1080×1920, eye level (camera rule 2026-12-17)**

| Clip | Beat | Start frame (ours) | End frame |
|---|---|---|---|
| A, the push-off | On the summit at dawn, Hanuman crouches and presses down; rock cracks, water bursts from the cliff, birds scatter, petals fall; he springs up and out of frame | Hanuman v3 composited on a new Mahendra summit background, ocean beyond | none (he leaves the frame) |
| B, the flight | Side-on tracking shot: Hanuman flies over the ocean, arms stretched forward, tail streaming, petals trailing behind, his shadow on the waves, clouds rushing past | a new flying-pose Hanuman, composited over open sky and sea | none (the camera tracks with him) |

**Gada (user decision 2026-12-17):** clip A keeps the gada (the approved model); clip B,
the flight, has **no gada**: Valmiki's leap doesn't mention one, and the pose needs both
arms stretched forward.

**Steps**

1. *New art (Claude, local, one heavy job at a time, one image each):*
   - `mahendra_summit` background: a rocky summit at dawn above the southern ocean,
     ramayana_epic style.
   - `hanuman` flying pose: the same design as v3 (golden fur, crown, red dhoti, gold
     ornaments, tail), arms forward, side view. Checked against the v3 model sheet and
     shown to the user for approval before use.
2. *Keyframes (Claude):* `work/ai_test/hanuman_leap/a_start.png`, `b_start.png`
   (and `b_end.png` if used).
3. *Prompt sheet (Claude):* `work/ai_test/hanuman_leap/prompt.txt`. Both clips share
   one negative: "3D render, photorealistic, extra limbs, extra tail, morphing, warped
   face, text, watermark, camera shake, cuts". Generated audio is discarded; our own SFX
   and score are used.
   - **Clip A prompt:** "Hand-painted ornate Indian epic illustration style, animated.
     Dawn on a rocky mountain summit above the ocean. The golden-furred divine hero
     crouches and presses down on the mountain with his hands and feet; the rock cracks,
     streams of water burst from the cliff, birds scatter, flower petals shake loose
     from the trees. He springs powerfully upward and out of the top of the frame. Static
     eye-level camera. Keep the character exactly as in the frame."
   - **Clip B prompt:** "Hand-painted ornate Indian epic illustration style, animated.
     The golden-furred divine hero flies fast over the open ocean, side view, arms
     stretched forward, tail streaming behind, a trail of flower petals following him,
     his shadow racing across the waves, clouds rushing past. Camera tracks alongside at
     eye level. Keep the character exactly as in the frame."
4. *Generation (the user: account and payment are theirs):* up to 3 takes per clip per
   service, saved as `work/ai_test/hanuman_leap/<clip>_<service>_take<N>.mp4`.
   - **Kling 3.0** (start + end frame; aggregators list ~$0.08–0.14/s)
   - **Veo 3.1 Fast** (first + last frame, 9:16 native, 4/6/8 s; ~$0.10/s per Google's
     Gemini API pricing as cited Aug 2026)
   - Budget: 2 clips × 2 services × 3 takes × 5–6 s ≈ 66 s generated ≈ **$5–9**. Prices
     are from secondary sources and vary; check the official page and that the paid plan
     grants commercial use, with no watermark, before buying.
5. *QA (Claude):* a contact sheet every 0.25 s for each take, judged against:
   - Hanuman matches the model sheet: crown, golden fur, red dhoti, ornaments, one tail.
     Drift is a reject.
   - No extra limbs, no morphing, no melting face. Dignity: any distortion of Hanuman's
     form is a reject, not a "minor artefact".
   - Reads as the ramayana_epic painted style, not 3D or photo.
   - The motion reads clearly on a phone and feels powerful, not floaty or jittery.
6. *Test cut (Claude, written only to `work/`, never `output/`):* A → B with our own
   whoosh, rumble and score, about 10 s, plus a short version made the rig way (the same
   keyframes with a camera move and `fxart` particles) for comparison. There is no
   existing rig render of this scene, so that comparison version is the baseline.
7. *Record:* a licence-ledger row (service, model version, plan, terms date) and the
   result here. If adopted, apply §2's hybrid rules and update `ANIMATION_PIPELINE.md`.

**Progress (2026-12-17):**
- *Step 1 done; designs approved by the user.* `work/design/ramayana/hanuman_flying_s707.png`
  (seed 707, matches the v3 model sheet; no gada; one arm forward, one swept back) and
  `bg_mahendra_summit_s707.png` (seed 707). The first background try,
  `_rejected_distant`, showed the peak from afar with no ground to stand on. The second
  put a stray human figure on the plateau; it was painted out with neighbouring sea and
  rock, and the original is kept as `_with_figure`. Prompts are in
  `work/design/ramayana/prompts*.json` (`hanuman_flying`, `STYLE_ACTION`,
  `mahendra_summit`).
- *Steps 2–3 done.* In `work/ai_test/hanuman_leap/`: `a_start.png` (Hanuman v3 on the
  summit, eyes level with the horizon, so the camera is at eye level; warm grade and a
  contact shadow) and `b_start.png` (the flying cut-out, BiRefNet, over the sky and sea
  from the middle of the summit painting, just above the horizon). Both are 1080×1920,
  upscaled with Real-ESRGAN anime ×2. Review sheet: `keyframes_review.jpg`. Prompts and
  settings: `prompt.txt`. **First frame only, no end frames:** clip A leaves the frame,
  and in clip B the camera tracks with him, so an end frame would fight the motion.
- *Step 4 changed (user decision 2026-12-17): free web tiers, not paid plans.* The
  candidates are Kling, Hailuo (MiniMax), Vidu and Dreamina (Seedance); two are enough.
  Free output is watermarked and personal/non-commercial, so these takes are
  **evaluation only**: never in `output/`, an episode or an upload. Free tiers may also
  train on uploads; the frames are our own art, which is acceptable for a test. If a
  model passes QA, a published version needs a paid plan or Wan 2.2 TI2V-5B (Apache-2.0,
  local MLX q8 build, 19.6 GB, unproven on 16 GB) before any clip ships. The user
  creates the accounts and signs in; Claude can then upload the frames and paste the
  prompts in Chrome on request.

**Results, first round (2026-12-17, free tiers, one take per clip per service):**

| Take | Service / model | Output | What happened | Verdict |
|---|---|---|---|---|
| `a_kling_take1` | Kling 4.0 Flash, 720p, 30 credits | 720×1280, 5.0 s | crouch → rock cracks → water bursts → birds and petals → leaps out of the top, leaving dust and rising streaks; face, crown and gada hold | pass |
| `a_hailuo_take1` | MiniMax H3, 768p, 35 credits | 768×1344, 5.2 s | shifts the gada onto his shoulder (matches the model note), crouch, water jets through the cracks, launches with a golden light trail; face holds | pass; light trail is an added flourish |
| `b_kling_take1` | Kling 4.0 Flash | 720×1280, 5.0 s | pose held, clouds drift past, thick pink petal trail, a shadow shaped like him on a calm sea | pass; little body motion, sea stays flat |
| `b_hailuo_take1` | MiniMax H3 | 768×1344, 5.2 s | waves form, petals trail (drawn as lotus flowers, not the summit's tree blossoms), a big shadow sweeps the waves | pass; the shadow reads more like a bird than a man |

No extra limbs, tails or melting faces in any take (contact sheets every 0.25 s plus face
zooms in `work/ai_test/hanuman_leap/qa/`). All carry the service watermark: evaluation
only. Side by side: `compare_kling_vs_hailuo.mp4`; per service: `leap_kling.mp4`,
`leap_hailuo.mp4` (silent, no SFX yet). Credits left: Kling 6, Hailuo 10. A free Kling
account runs one job at a time, so the second job sat in a queue of about 40 minutes.

**User pick (2026-12-17): Hailuo (MiniMax H3).** Step 6 done with its takes:
`work/ai_test/hanuman_leap/make_test_cut.py` scores the Hailuo A → B cut with our
synthesised sound (drone bed, a mridanga build up to the launch, a choir swell, stone
crack + impact at 2.0 s, splash at 2.2 s, whoosh + impact at the launch at 3.0 s, wind and
a whoosh into the flight, shimmer on the petals; peaks measured at 2.0, 3.0 and 5.0 s).
It also builds the rig-style baseline on the same timing and soundtrack: the same
keyframes with a push-in, crouch squash, shake and flash on impact, flat water spouts,
dust, the cut-out flung upward, then the flying cut-out over a panning mirror-tiled sky
with a bob, an ellipse shadow and a petal trail. Outputs: `leap_hailuo_scored.mp4`,
`leap_rig_scored.mp4`, `compare_rig_vs_hailuo.mp4` (rig left, Hailuo right). Loudness
−15.9 LUFS, peak −1.3 dBFS (single-pass loudnorm on a 10 s test; the pipeline's two-pass
lands on −14). Still watermarked: evaluation only. **If adopted for an episode:** a paid
Hailuo plan (no watermark, commercial use; terms checked first), or Wan 2.2 locally,
and §2's hybrid rules (≤25% AI runtime, dialogue on rigs, per-frame QA).

**Decision (user, 2026-12-17): not adopted yet.** The test is complete and kept in
`work/ai_test/hanuman_leap/` for reference. Episodes stay on rigs; `ANIMATION_PIPELINE.md`
is unchanged. If this is reopened, start from the Hailuo result above, and settle a paid
plan or Wan 2.2 locally before any AI clip goes into a published video.

**Blender-only follow-ups (2026-12-17), no AI video:**
- *Motion poster* (`work/ai_test/motion_poster/`): Rama + a giant glowing Hanuman, 17 s,
  five eye-level shots, frozen designs + one new sky, camera/parallax/glow/rays/embers.
  User: looks good.
- *Arrow shot* (`work/ai_test/arrow_shot/`): limited-animation action, 7.8 s: stance →
  draw with a gathering glow and rising shake → eyes close-up → release (2 white flash
  frames, pose swap, light streak, speed lines, recoil) → arrow in flight → impact on the
  far plain (flash, burst, shock ring, debris, dust) → aftermath. One new pose drawing
  (full draw, `rama_release_s808.png`; Z-Image would not paint the post-release moment in
  two tries, so the release frame is that drawing with the arrow erased). Renders in ~1 min.
- Eevee lessons: motion blur smears across camera cuts (keep it off, use speed lines);
  screen-space layers from tiny textures need oversizing; the poster's `smoke.png` is
  nearly solid alpha (mean 175/255), which is why it read as a flat band.

**Fallback:** Ep 2 shot S08 (Varaha rising with the Earth, already rendered with rigs at
38.2–43.4 s of `output/anim_bhakta_prahlada_ep02_hi.mp4`) remains a ready A/B test if a
like-for-like comparison is wanted.

## 6. Decisions for the user

1. Accept the LTX-2 Community Licence (free under $10M revenue, not open source) for a
   test?
2. Allow the model download (size confirmed first)?
3. Try a hosted service as well? (Your account and payment.)
4. If the test is good: adopt the hybrid rules in §2 and update `ANIMATION_PIPELINE.md`.

## Sources

- Open models and licences: [LTX open-source guide](https://ltx.io/blog/open-source-video-generation-models-guide),
  [AI Magicx comparison](https://www.aimagicx.com/blog/open-source-ai-video-models-comparison-2026),
  [licence guide](https://techiehub.blog/best-open-source-ai-video-generator/),
  [LTX-2.3 LICENSE](https://huggingface.co/Lightricks/LTX-2.3/blob/main/LICENSE),
  [LTX licence page](https://ltx.io/model/license)
- On Mac: [ltx-2-mlx](https://github.com/dgrauet/ltx-2-mlx),
  [mlx-video](https://github.com/Blaizzy/mlx-video),
  [Apple Silicon memory guide](https://www.sparesonly.in/blogs/for-video-editors/ai-video-offline-on-apple-silicon-mac-wan-ltx-memory-guide)
- Hosted: [consistency roundup](https://socialthink.io/blog/ai-video-generators-for-consistent-characters/),
  [tools 2026](https://guptadeepak.com/tools/top-5-ai-video-generation-tools-2026/),
  [Kling vs Seedance vs Veo](https://similarlabs.com/blog/kling-vs-seedance-vs-veo-3-vs-higgsfield)
- Policy: [YouTube disclosure 2026](https://air.io/en/youtube-hacks/youtube-ai-disclosure-in-2026-label-it-yourself-or-youtube-will),
  [YouTube inauthentic content](https://lenspov.com/articles/youtube-ai-content-demonetization-2026),
  [Instagram, TechCrunch 2026-12-02](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/),
  [Instagram help](https://help.instagram.com/761121959519495)
