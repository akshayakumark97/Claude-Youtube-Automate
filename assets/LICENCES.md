# Asset and model licence ledger

Every model and asset that can reach a published video gets a row. No
non-commercial (NC) licence may appear here. See docs/TOOLING_AND_INSTALLATION.md.

| Asset / model | Used for | Source | Licence | Revision / date |
|---|---|---|---|---|
| SPRINGLab/Indic-Mio | narration TTS | huggingface.co/SPRINGLab/Indic-Mio | Apache-2.0 (base Aratako/MioTTS-0.6B, Apache-2.0) | as cached 2026-12-12 |
| Aratako/MioCodec-25Hz-24kHz | TTS codec | huggingface.co/Aratako/MioCodec-25Hz-24kHz | MIT | 3a737f0 |
| assets/voices/storyteller_female_warm.wav | narrator voice reference, female, ~280 Hz (approved by user 2026-12-12) | Indic-Mio repo `samples/sample1.wav` | Apache-2.0 (part of the model repo) | as cached 2026-12-12 |
| black-forest-labs/FLUX.2-klein-4B | character/background concept art | huggingface.co/black-forest-labs/FLUX.2-klein-4B | Apache-2.0 | as cached 2026-12-12 |
| ZhengPeng7/BiRefNet (via rembg) | background removal | huggingface.co/ZhengPeng7/BiRefNet | MIT | rembg 2.0.92 default |
| facebook/sam2.1-hiera-small | rig part masks | huggingface.co/facebook/sam2.1-hiera-small | Apache-2.0 | as cached 2026-12-12 |
| RealESRGAN_x4plus_anime_6B (tools/models/) | 2–3x upscale of frozen character/background art | github.com/xinntao/Real-ESRGAN release v0.2.2.4 | BSD-3-Clause | downloaded 2026-12-12 |
| spandrel (.venv-seg) | loads the ESRGAN weights | pypi spandrel 0.4.2 | MIT | 0.4.2 |
| Rhubarb Lip Sync | visemes | github.com/DanielSWolf/rhubarb-lip-sync v1.14.0 (built from source) | MIT | 1.14.0 |
| assets/characters/*/v1, assets/backgrounds/*/v1, assets/props/* | frozen designs (Vishnu's fourth arm added with FLUX.2-klein-4B image edit, mflux-generate-flux2-edit) | generated locally with FLUX.2-klein-4B, approved by user 2026-12-12 | ours (model output, Apache-2.0 model) | v1 |
| assets/fx/*, drone/impact/whoosh in studio/media.py | shadow, vignette, sound bed, hits | procedural, written for this repo | ours | 2026-12-12 |
| assets/voices/king_deep.wav | Hiranyakashipu voice reference: storyteller_female_warm lowered 21 semitones (ffmpeg asetrate), speaks at ~116 Hz; always used with VOICE_FX "giant" (approved 2026-12-12) | derived from Indic-Mio sample1.wav | Apache-2.0 | 2026-12-12 |
| assets/voices/narrator_male_bold.wav, child_soft.wav, guard_tenor.wav, guard_baritone.wav, sage_child.wav, vishnu_calm.wav | character voice references, pitch-shifted (ffmpeg asetrate) from the Indic-Mio sample; F0 measured with studio/pitch.py, approved by user 2026-12-12 | derived from Indic-Mio sample1.wav | Apache-2.0 | 2026-12-12 |
| studio/sound.py music cues and SFX (tanpura drone, mridanga build, choir, flute, conch, bell, roar…) | music beds and effects | procedural, written for this repo | ours | 2026-12-12 |
