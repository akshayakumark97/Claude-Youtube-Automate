# Tooling and Installation

Research date: **2026-12-12**. Licences were read from GitHub `LICENSE` files and the
Hugging Face model API (`cardData.license`). Key licences were re-checked directly:
FLUX.2-klein-4B, Indic Parler-TTS, Z-Image-Turbo, Indic-Mio (all Apache-2.0),
BiRefNet (MIT), MMS-TTS-kan (CC-BY-NC-4.0, rejected). **Installed and smoke-tested
on 2026-12-12**: results are in §8.

**Licence rule:** the channel will be monetised, so **no model or asset with a
non-commercial (NC) licence may touch a published video.** Every model and asset gets
a row in `assets/LICENCES.md` / `assets/audio/licences.csv` with its exact revision.

## 1. This machine (audited)

| Item | Value |
|---|---|
| Hardware | Apple M5, 10 cores, **16 GB unified memory**, 190 GB free disk |
| OS | macOS 27.2.1 |
| Present | Homebrew, ffmpeg (no libass/drawtext/subtitles), Python 3.12 `.venv` (mlx 0.32, mlx-whisper, torch 2.13, numpy, Pillow 12.3, yt-dlp, Google API client), Node 20 |
| Absent | Blender, Krita, Synfig, OpenToonz, Godot, Rhubarb, any TTS, any image model, `gh` |
| Fonts | Arial Unicode, Kannada Sangam MN / Kannada MN, Noto Sans Kannada, Devanagari Sangam MN / ITF Devanagari, Tamil and Telugu Sangam MN |

Constraint: 16 GB means **one heavy model at a time**, so pipeline stages run
sequentially. Models of 20B parameters and up (Qwen-Image, HiDream) don't fit locally.

## 2. Indic text shaping: a bug found during the audit

**Pillow here has no `raqm`** (`PIL.features.check('raqm') == False`), so Devanagari
and Kannada are drawn **without complex-script shaping**. Verified by rendering:
`किसी` came out as `कसिी` (the vowel sign is placed after the consonant instead of
before it), conjuncts in `प्रह्लाद` fall apart into halant forms, and Kannada
*ottakshara* render as separate glyphs. Arial Unicode has the *glyphs*, but correct
text also needs *shaping*.

- **Impact today:** any Hindi/Kannada/Telugu/Tamil caption or `--thumbnail-text` from
  `make_short.py` is mis-rendered. (The regional caption policy limits this, but
  thumbnails with native text are affected.)
- **Fix:** `brew install libraqm`, then confirm Pillow loads it
  (`features.check('raqm')`). Pillow dlopens libraqm at runtime, and on macOS it may need
  `/opt/homebrew/lib` on the library path, so verify. Alternatively, render text with
  `skia-python`, which bundles HarfBuzz shaping. Use a script-specific face (Noto Sans
  Devanagari/Kannada, or the Sangam MN faces) rather than Arial Unicode for best results.
- **Status (2026-12-12): fixed.** libraqm is installed, and `make_short.py`'s `pick_font`
  now chooses a per-script bold face (`INDIC_SCRIPTS`). A side-by-side test showed Arial
  Unicode renders **Telugu completely broken and Kannada wrong even with raqm**; the
  chosen faces render all four of Hindi, Kannada, Tamil and Telugu correctly and carry
  Latin. Noto Sans Kannada has no Latin glyphs, so it's unsuitable for mixed captions.
- Blender's text objects don't shape Indic scripts either, so all Indic text is drawn
  as PNG overlays, never as Blender text.

## 3. Animation engine: chosen **Blender 5.2 LTS** (headless, `blender -b -P`)

| Tool | Licence | Headless / scripting | Verdict |
|---|---|---|---|
| **Blender 5.2 LTS** | GPL (outputs are yours) | `bpy`, `blender -b -P`, Metal on arm64; armatures, image-plane cut-outs, Grease Pencil v3, particles, compositor glare, real camera parallax | **Chosen.** LTS pinned (supported to mid-2028) to avoid bpy API churn |
| COA Tools 2 (fork) | GPL-3 | Blender cut-out addon | Not needed; our own `rig_builder.py` (~200 lines) is safer than a small fork |
| Godot 4.8 | MIT | Movie Maker needs a window; GDScript | Runner-up; rejected for headless and Python fit |
| Synfig 1.5 | GPL-3 | CLI, XML | Rejected: weak FX, clumsy authoring |
| OpenToonz 1.8 | BSD | weak scripting | Rejected: built for hand-drawn work |
| Krita | GPL-3 | GUI + Python | **Manual art clean-up tool**, not a renderer |
| Pencil2D | GPL-2 | none | Rejected: frame-by-frame only |
| Manim | MIT | Python, headless | Optional: diagram and title motion graphics only |
| Motion Canvas | MIT | TS; last release 2024-12 | Rejected: stale |
| Remotion | **source-available**, paid for companies over 3 people | React | Rejected: licence + no rigs |
| Spine / Live2D | proprietary | GUI editors | Rejected |
| Inochi2D | BSD-2 | real-time only | Rejected: no offline render |
| skia-python / numpy compositor | BSD/MIT | fully headless | **Fallback** renderer, and the Indic text renderer |

## 4. Lip-sync: **Rhubarb Lip Sync 1.14.0** (MIT; built from source for arm64, see §8)

Use its `-r phonetic` recogniser, meant for non-English audio. Quality on Hindi/Kannada
is **unverified**: test it on 3 narration clips. The planned fallback is a deterministic
mapper: we know the script text, so we map aksharas to the Preston-Blair A–X mouth set
using TTS/Whisper timings. Mouth shapes in stylised 2D tolerate imprecision.

## 5. Narration (TTS)

| Model | hi | kn | Licence | Verdict |
|---|---|---|---|---|
| **Indic Parler-TTS** (AI4Bharat, 0.9B) | ✓ (Rohit, Divya) | ✓ (Suresh, Anu) | **Apache-2.0** (gated click-through) | **Primary.** Style controlled by a text description ("warm, slow, expressive storyteller…"); fixed seed per episode |
| **Indic-Mio** (SPRING Lab IIT-M, 0.6B) | ✓ | ✓ | Apache-2.0 | **Signature-voice upgrade:** zero-shot cloning of one *consented* narrator |
| IndicF5 | ✓ | ✓ | MIT | alternative cloner |
| Indic-Speak (2026-09, 3B) | ✓ | ✓ | custom Indic Open Model Licence + Llama 3.2 terms | A/B candidate only after a licence read |
| Piper | some | kn (google) | per voice; hi pratham/priyamvada are **NC** | drafts/previews only |
| Meta MMS-TTS | ✓ | ✓ | **CC-BY-NC** | **rejected** |
| Coqui XTTS-v2 | ✓ | ✗ | **non-commercial CPML** | **rejected** |
| F5-TTS weights | – | – | **CC-BY-NC** | **rejected** |
| Kokoro / Chatterbox | hi only | ✗ | Apache / MIT | no Kannada |
| Sarvam Bulbul (API) | ✓ | ✓ | **paid** | paid fallback with the best Indic fit |
| ElevenLabs | ✓ | ? | **paid** | paid fallback |

Must-do: a **native-speaker listening test** (5 lines with Sanskrit names) before
committing, plus a pronunciation lexicon per language (`assets/lexicon/hi.tsv`).
**Strong recommendation:** if a human narrator with a good Kannada/Hindi storytelling
voice is available, record them (or clone them with consent). The voice is the single
biggest "is this AI slop?" signal.

## 6. Art generation and layer separation (one-time per character or background)

| Tool / model | Licence | Verdict |
|---|---|---|
| **mflux** (MLX runner) | MIT | **Runner**: CLI + Python, LoRA inference and training |
| FLUX.2-klein-4B | Apache-2.0 | v1 (Mysore) image model. **Uninstalled 2026-12-13** (16 GB freed): replaced by Z-Image-Turbo for v2; its edits damaged the v2 look. Re-download only if a v1 asset needs a fix |
| **Z-Image / Z-Image-Turbo** | **Apache-2.0** | **Primary image model for house style v2** (2026-12-13): `deepsweet/Z-Image-Turbo-6B-MLX-Q8` @ a27d261, 11 GB, ~70 s per 768×1344 image at 9 steps, 2.4 GB peak |
| FLUX.1-schnell | Apache-2.0 | usable, older |
| FLUX.1-dev, Kontext-dev, FLUX.2-dev, klein-9B | **NC** | **rejected** |
| Qwen-Image(-Edit/-Layered) | Apache-2.0 | too heavy for 16 GB; rented GPU only (Layered would auto-split rig parts) |
| SDXL | OpenRAIL++ | fallback (IP-Adapter/ControlNet ecosystem) |
| ComfyUI | GPL-3 | only if IP-Adapter graphs are needed |
| **SAM 2.1** | Apache-2.0 | **part masks** for rigging |
| **BiRefNet** via rembg | MIT / MIT | **background removal** |
| BRIA RMBG-2.0 | **NC** | **rejected** |
| SAM 3 | gated custom licence | avoid until read |

Consistency comes from the rig, not the model: a character is generated (or drawn)
**once**, curated in Krita, split into parts and frozen. A style LoRA trained on approved
art keeps new props and backgrounds in the house style.

## 7. Music and SFX

| Source | Terms | Use |
|---|---|---|
| YouTube Audio Library | free in YouTube videos incl. monetised; some need attribution | **music beds** |
| Freesound, CC0 filter | no attribution | **SFX** (conch, bells, roar, fire, thunder) |
| Sonniss GDC bundles | royalty-free commercial | SFX bulk |
| Pixabay Music | free, but some tracks are Content-ID-registered | avoid |
| Stable Audio Open / SA3 Small-SFX | Stability Community (free under $1M revenue) | gap-filling SFX |
| ACE-Step 1.5 | MIT | optional music generation; provenance risk |
| MusicGen weights | **CC-BY-NC** | **rejected** |

## 8. What is installed, and the smoke-test results (2026-12-12)

Separate virtualenvs keep the TTS, image and segmentation dependency pins away from the
working `.venv` (mlx-whisper). The main `.venv` only gained `skia-python` (plus
`pybind11`); no existing package changed, and `make_short.py --analyze` still runs.

| Component | Where | How installed | Smoke test result |
|---|---|---|---|
| libraqm 0.10.5 | Homebrew | `brew install libraqm` | Pillow now reports `raqm` True. **Hindi renders correctly with Arial Unicode. Kannada and Telugu stay broken with Arial Unicode; `make_short.py` now uses per-script faces (Kannada Sangam MN, Kohinoor Telugu, …), see §2.** |
| skia-python 144.1 | `.venv` | pip | HarfBuzz shaping: Hindi (Kohinoor Devanagari) and Kannada (Noto Sans Kannada) both correct. The preferred overlay and text-card renderer. |
| **Blender 5.2.5 LTS** | `/Applications/Blender.app`, `blender` on PATH | `brew install --cask blender@lts` (the cask pins the LTS line; plain `blender` is 5.3) | Headless `blender -b -P`: cut-out planes on an armature, 3 parallax layers, camera push-in, EEVEE at 1080×1920: **0.40 s/frame** (24 frames in 9.5 s), so a 58 s Short is about 10 min for a simple scene. Finding: a 2D limb must rotate about the camera-facing axis (rotating about the bone's own axis turns the plane edge-on). |
| **Rhubarb 1.14.0, native arm64** | `tools/rhubarb-src/build/rhubarb/rhubarb` (+ `res/` beside it) | The official macOS release is **x86_64-only** and this Mac has no Rosetta, so it was **built from source**: `brew install cmake boost`, clone tag v1.14.0, `cmake .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 && cmake --build . --target rhubarb` | `-r phonetic` on Hindi (7.3 s) and Kannada (8.2 s) narration: 42 and 50 mouth cues in **0.35 s** each. Visual quality not yet judged. |
| **Indic-Mio** (SPRING Lab, Apache-2.0; base MioTTS-0.6B Apache-2.0; codec MioCodec-25Hz-24kHz MIT) | `.venv-mio` (torch 2.15, transformers 5.27, miocodec) | pip | Ungated, so **tested now**: 7.3 s Hindi in 4.4 s, 8.2 s Kannada in 3.2 s on MPS. Whisper read both back almost word for word. Sanskrit names came back as `हिरन्य कश्पू / प्रलाद / नरसिंग`, so the pronunciation lexicon and a native-speaker listen are required. Voice for the test came from the model's own sample clip (test only). |
| Indic Parler-TTS | ~~`.venv-tts`~~ | — | **Uninstalled 2026-12-13** (1.4 GB): never used; narration runs on Indic-Mio, and the gated model was never downloaded. |
| mflux 0.24 + FLUX.2-klein-4B (Apache-2.0; **model uninstalled 2026-12-13**, mflux stays for Z-Image) | `.venv-img` | pip | 768×1344, 4 steps, 8-bit: **62 s per image warm**, 9.15 GB peak memory (the first run spent ~19 min downloading). Prahlada: clean, rig-friendly flat 2D. **Narasimha: iconography wrong** (human face under a lion headdress, 2 arms not 4, a lamp instead of a conch, stray tails). The model can't be trusted with deity iconography; human correction is mandatory. Note: mflux also offers `flux3-image-klein`, whose licence is custom and gated, so **avoid it**. |
| rembg 2.0.92 + BiRefNet-general (MIT) | `.venv-seg` | pip | 7.9 s per cut-out. **Characters must be generated on a plain flat background** (no frame or halo): with an ornamental frame, the whole frame is kept as "subject". On a plain background the cut-out is clean. |
| SAM 2.1 hiera-small (Apache-2.0) | `.venv-seg` (+ torch, huggingface_hub) | pip from GitHub | A box prompt isolated Prahlada's face in 0.5 s (score 0.93) but excluded hair and ears. A head part = union of 2–3 masks + touch-up. A single click-point is unreliable. |

Disk used: about 5 GB of venvs, 0.4 GB of tools, and an 18 GB Hugging Face cache
(FLUX.2-klein-4B, Indic-Mio, BiRefNet, SAM 2.1). 162 GB free.

Test artefacts (audio, visemes, concept images, cut-outs) are in `work/tool_tests/`.

Still open:

- **User:** accept the `ai4bharat/indic-parler-tts` licence on Hugging Face and run
  `.venv/bin/hf auth login` yourself. Never paste the token into chat.
- **User:** listen to `work/tool_tests/{hi_hook,kn_hook,hi_names}.wav` and judge the
  voice and pronunciation.
- Narrator decision: TTS speaker vs a consented human voice (Indic-Mio can clone one).

## 9. Risks

1. **NC licence traps:** use the ledger, and pin model revisions.
2. **Indic TTS quality** on Sanskrit names and emotion is unproven: run a listening
   test, keep a lexicon, keep a paid fallback.
3. **Rhubarb on Indic audio** is unproven: build the aligned fallback early.
4. **Blender render speed on M5** at 1080×1920 is unmeasured. The prototype measures
   it; the fallback is skia.
5. **16 GB RAM** limits model choice and forces sequential stages.
6. **Religious sensitivity:** a style bible plus human review.
