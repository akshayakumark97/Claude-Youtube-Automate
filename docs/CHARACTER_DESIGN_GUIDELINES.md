# Character Design Guidelines

Character consistency is the single thing that separates an animated *series* from a
pile of AI images. Krishna in episode 40 must be recognisably the Krishna of episode 1.
The rule that makes this possible: **a character is drawn once, as a rig, and every
scene reuses the rig.** We never generate a character fresh per scene.

## 1. Channel visual identity

**Recommended house style: "Mysore-painting flat 2D".** Flat, clean cut-out shapes with
the palette and ornament language of classical Mysore painting (Karnataka): deep
vermilion, emerald, indigo and lamp-black grounds, **gold-leaf ornament** (crowns,
jewellery, borders, halos), soft gesso-like gradients on skin, a thin dark contour.
Modern cinematic lighting goes on top: rim light, god-rays, glow, dust and ember
particles, depth haze.

Why this style:

- **Distinct.** The reference Shorts we studied use either rounded chibi/"bean" figures
  (bright, toy-like, comedic) or a lantern-lit shadow-puppet look. A gold-on-jewel-tone
  painted look stands apart from both on the Shorts feed.
- **Rooted.** It comes from Karnataka's own classical tradition: a natural identity for
  a channel prioritising Kannada, and equally readable to Hindi audiences, who know the
  related Tanjore and Rajasthani miniature looks.
- **Dignified.** Deities look like deities, not mascots. Fierce scenes (Narasimha) work
  as well as tender ones (Sudama).
- **Automatable.** Flat shapes with clean edges split cleanly into rig layers, take
  procedural lighting well, and hide the limits of cut-out animation far better than
  painterly realism does.

Alternatives considered: chibi/rounded 2D (cheap and popular, but saturated and too
comic for fierce stories); shadow puppetry (beautiful, but it is a competitor's signature
look and Karnataka's *togalu gombeyaata* would read as a copy); anime/semi-realistic
(hardest to keep consistent, the most "AI-looking"); 3D (out of scope).
**This is a user decision.** It's recorded as the recommendation until confirmed.

### Style constants (apply to every asset)

| Property | Value |
|---|---|
| Outline | 3 px at 1080 px wide, warm near-black `#1B0F0A`, uniform weight |
| Shading | 1 flat base + 1 soft shade + 1 highlight per material; no photoreal texture |
| Gold | `#D4A017` base, `#F6D365` highlight, `#8A5A00` shade, with optional sparkle sprite |
| Skin | per character (below); never change between scenes |
| Backgrounds | 3–5 parallax layers (sky, far, mid, near, foreground frame/foliage) |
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
