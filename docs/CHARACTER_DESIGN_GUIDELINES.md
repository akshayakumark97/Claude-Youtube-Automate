# Character Design Guidelines

Character consistency is the single thing that separates an animated *series* from a
pile of AI images. Krishna in episode 40 must be recognisably the Krishna of episode 1.
The rule that makes this possible: **a character is drawn once, as a rig, and every
scene reuses the rig.** We never generate a character fresh per scene.

## 1. Channel visual identity

**House style v2: "painted cel" (adopted by the user 2026-12-13).** A modern Indian 2D
animated-film look: characters in bold, slightly sketchy hand-inked outlines with flat
cel colour and crisp shadow shapes; backgrounds painted loosely in gouache with visible
brush strokes, layered mist and light shafts. Muted indigo, slate-teal and moss in the
world, so the warm saffron, gold and skin of the characters carry the frame. Cinematic
light goes on top in the render (rim light per scene key, god-rays, dust, haze).

It was chosen after studying a reference Reel the user liked (createdbyvaibhav,
"Krishna vs Kaliya", 2026). We take its **principles**, never its designs: no
character, palette signature or composition is copied, and its frames are never used
as model input or training data.

Why it works for us:

- **Cinematic, not toy-like.** Reads as an animated film rather than a devotional
  cartoon, while deities stay dignified (no chibi deities).
- **Rig-friendly.** Characters are still flat cel shapes with clean ink edges, so they
  split into cut-out parts exactly as v1 did. The painterly texture lives mostly in the
  backgrounds, which aren't rigged.
- **Local and licensed.** Generated with Z-Image-Turbo (Apache-2.0, 8-bit MLX build)
  in ~70 s per image at 2.4 GB peak memory. FLUX.2-klein-4B was tried first and stays
  a generic cartoon in this style (tests in `work/design/v2/`).

**v1 (Mysore-painting flat 2D)** was the 2026-12-12 style: flat shapes, Mysore palette,
gold-leaf ornament. Bhakta Prahlada Ep 1 is published in it and stays as it is. Every
v1 rig is kept under `v1/`; v2 rigs are new versions, never edits of v1.

**Which version a render uses** (`studio/story.py: asset_dir`, since 2026-12-13): the
version pinned in the story's cast (`rig: jaya/v1`) wins, then the story's `style:`
(`mysore_flat` → v1, `painted_cel` → v2), then the newest folder on disk. So a published
episode keeps rendering with its own art; a new v2 episode sets `style: painted_cel` and
pins `rig: <id>/v2`. Backgrounds follow the same rule (style or newest).

The v2 cast (all eight Prahlada-story characters) was rigged on 2026-12-13. Rig notes:
- Jaya and Vijaya's generated staffs had trident prongs; they were erased to a plain
  finial, and each staff is two rigid parts on a `staff` bone (pivot at the hand).
- The chakra was drawn on a rod; it was erased, and Sudarshana is the procedural
  spinning part above the raised fist (Vishnu, Narasimha).
- Not rigged yet: arm gestures (Hiranyakashipu's raised fist, Kumara's blessing hand,
  Narasimha's lower arms). `render_scene` skips a gesture when the bone is missing.
- Narasimha has no mouth rig (he never speaks); blink only.

### Style constants v2 (apply to every new asset)

| Property | Value |
|---|---|
| Outline | hand-inked near-black, slightly sketchy, varied weight (heavier on the outer silhouette); backgrounds ink only the nearest objects |
| Shading | characters: flat cel base + one crisp, cooler shadow shape (+ optional highlight); backgrounds: loose gouache with brush texture and paper grain; no photoreal texture anywhere |
| Gold | `#D4A017` base, `#F6D365` highlight, `#8A5A00` shade, with optional sparkle sprite |
| Skin | per character (below); never change between scenes |
| Backgrounds | 3–5 parallax layers (sky, far, mid, near, foreground frame/foliage); stylised simplified shapes, mist between layers, muted indigo / slate-teal / moss world palette |
| Proportions | Prahlada and child sages ≈ 4 heads, adults ≈ 7, deities ≈ 8; no chibi deities |
| Rim light | added in the render from the scene's key light, not baked into the character art |
| Generator | Z-Image-Turbo Q8: characters on plain light grey, `--steps 9`, prompts in `work/design/v2/cast/prompts_v2.json` |
| Light | key light per scene + a colour grade preset (`dawn`, `day`, `dusk`, `night`, `divine`, `asura-court`) |
| Frame | 1080×1920; keep faces and text inside the central 1080×1420 safe zone (Shorts UI covers the bottom ~350 px and the right edge) |

## 2. What every character must have

Each character lives in `assets/characters/<id>/` and has:

1. **`character.json`**: the source of truth. Name in all languages, palette (hex),
   proportions (height in head units), iconography checklist, rig definition (parts,
   z-order, pivot points, parent bones), available expressions, visemes, views,
   costume variants, and the scriptural notes behind the design.
2. **Model sheet** (`sheet.png`): front, three-quarter and side view; turnaround on
   one page, with the palette swatches and height chart.
3. **Rig parts** (`parts/<view>/<part>.png`, transparent, at 2× render resolution):
   head, hair/crown, torso, upper arm, forearm, hand (open, fist, pointing, blessing
   *abhaya mudra*, folded *namaste*), legs, garments, accessories and weapons.
4. **Expressions** (`face/<expression>/`): eyes, brows and mouth sets for at least
   `neutral, joy, serene, fear, anger, surprise, sorrow, devotion` (eyes closed,
   soft smile).
5. **Visemes** (`mouth/<A..H,X>.png`): the nine Preston-Blair/Rhubarb mouth shapes per
   view, for automatic lip-sync.
6. **Poses** (`poses/*.json`): named transforms of the rig (`stand`, `walk_cycle`,
   `kneel_pray`, `point`, `raise_weapon`, `bless`, `fall`, `fly`, `roar`).

Consistency checks that block a render:

- No scene may reference a character without a rig.
- Palette colours in rendered frames are sampled and compared with `character.json`
  (ΔE tolerance), so a regenerated part that drifts in colour fails.
- A costume variant is a named, versioned asset (`rama/exile`, `rama/king`), never an
  ad-hoc change.

## 3. Iconography reference (initial cast)

Iconography follows widely shared temple and scriptural convention. Where the texts and
popular art differ, the design follows popular art for recognisability but never
contradicts the text of the story being told (for example, Rama in exile wears bark
garments and matted hair, as in Valmiki, not a crown).

### Prahlada (prototype)
- Small boy (usually shown around five years old), big expressive eyes, the softest
  silhouette in the cast.
- Simple saffron or yellow dhoti, a *tulasi* bead necklace, Vaishnava *urdhva-pundra*
  tilak on the forehead.
- Signature pose: hands folded, eyes closed, a faint smile, untouched by danger.
- Palette: skin `#C98B5E`, dhoti `#F2A900`, tilak `#FFFFFF` with `#E03C31` centre line.

### Hiranyakashipu (prototype)
- Massive, broad-shouldered daitya king (2.5× Prahlada's height), golden-bronze skin
  (his name means "clothed in gold"), heavy jaw, curled moustache, fangs only when
  enraged.
- Tall gold crown, layered gold armour and jewellery, deep crimson and black robes, mace.
- Throne room motif: black stone, gold, red lamplight. Always lit from below when angry.
- Palette: skin `#B07A3A`, robe `#7A0E0E`, armour `#D4A017`, shadow `#1B0F0A`.

### Narasimha (prototype)
- Lion head with an immense, flame-like mane, human torso, four arms: the upper hands
  hold *chakra* and *shankha*, the lower hands are bare with long claws.
- Ugra (fierce) form for the emergence; *shanta* (calm) expression after Prahlada's
  prayer, same rig with a different face set.
- Gold-ochre fur, pale eyes with a white-hot glow, jewelled crown and ornaments of
  Vishnu, yellow *pitambara*.
- Entry effect: pillar fracture, light from the cracks, dust, roar shockwave.
- Palette: fur `#E0A030`, mane `#C25E00`→`#FFB347`, pitambara `#F2C200`, glow `#FFF4D6`.

### Krishna
- Dark (*shyama*), blue-dark skin `#3A5BA0` (keep this exact hue), peacock feather in
  the crown, yellow *pitambara*, flute (*venu*), *vaijayanti* garland, *kaustubha* gem.
- Variants: baby (Gokul), child (Vrindavan), youth (Dwarka/Kurukshetra). Separate rigs,
  shared palette and face design.

### Rama
- *Shyama* complexion `#3E6A8A` (distinct from Krishna's), calm eyes, bow (Kodanda) and
  quiver.
- Variants: prince (crown, silk), **exile** (matted hair, bark garments, per Valmiki),
  king (coronation).

### Hanuman
- Vanara form, golden-saffron fur `#D9822B`, reddish face, gada (mace) as iconographic
  convention, tail with expressive secondary motion.
- Variants: normal scale and "giant" (same rig, scale + parallax + camera tilt).

### Shiva, Vishnu, Ganesha, Durga …
Added per story, following the same template. Each needs a short iconography checklist
before its rig is made (for example, Shiva: third eye, crescent moon, Ganga in the
matted locks, serpent Vasuki, trident, damaru, tiger skin, ash-blue skin `#7FA3B8`).

## 4. Making the art

Pipeline (detail in `ANIMATION_PIPELINE.md` and `TOOLING_AND_INSTALLATION.md`):

1. Write the character brief and iconography checklist (from section 3).
2. Generate concept candidates with a commercially licensed image model in the house
   style; a human picks one. Or commission or draw it; the rig format is the same.
3. Clean up and **split into rig parts** (segmentation plus manual touch-up), repaint
   occluded areas behind limbs.
4. Define pivots and the bone hierarchy in `character.json`; draw the expression and
   viseme sets **from the same face** so they line up exactly.
5. Generate the model sheet automatically from the rig (front, three-quarter, side,
   expressions grid) and review it once. After approval the character is frozen; any
   change is a new version.

## 5. Do and don't

- **Do** keep proportions in head units (Prahlada ≈ 4 heads, adults ≈ 7, deities ≈ 8,
  Hiranyakashipu ≈ 8 but 2.5× Prahlada's height on screen).
- **Do** give every character one signature silhouette readable at thumbnail size
  (Narasimha's mane, Krishna's peacock feather, Hanuman's tail and mace).
- **Don't** let any scene "re-imagine" a character with a fresh generated image.
- **Don't** depict deities' faces distorted for comedy, or deities in disrespectful
  poses. Show violence through silhouette, light and sound.
- **Don't** reuse another channel's character designs, palette signature or
  thumbnails.
