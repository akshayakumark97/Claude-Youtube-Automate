# Ramayana · Interval scene — Hanuman meets Rama and Lakshmana

Status: SCRIPT APPROVED by user 2026-12-17, with line 1 (script gate passed). Lines are final;
production may start. Kannada and Telugu lines need native-speaker review.
Target: ~22 s Hindi, ~25 s Kannada and Telugu (18–22 s brief; user kept line 1).
Source: Valmiki Ramayana, Kishkindha Kanda, sargas 2–4 (Gita Press). Exact verse numbers
still to be checked against the text before they go in the description.

**Valmiki, not Tulsidas:** Hanuman comes disguised as a *bhikshu*, speaks, and Rama praises
his speech. He does not fall at Rama's feet at the first meeting (that is the
Ramcharitmanas). The line wording is newly written for the animation; its content follows
Valmiki (Hanuman praises their royal-and-ascetic bearing, names himself Sugriva's minister,
son of Vayu, says Sugriva seeks their friendship; Rama tells Lakshmana the speech has no
flaw and could only come from one who knows the Vedas).

| # | Visual | Speaker | Hindi | Source |
|---|---|---|---|---|
| 1 | Rishyamuka; the brothers climb, bows on their shoulders | Narrator | सीता की खोज में भटकते राम और लक्ष्मण… ऋष्यमूक पर्वत आ पहुँचे। | Kish. 1–2 |
| 2 | The ascetic approaches with folded hands | Hanuman (ascetic) | हे वीरो! आप कौन हैं? आपमें राजाओं का तेज भी है… और तपस्वियों का धैर्य भी। | Kish. 3 |
| 3 | He bows his head slightly | Hanuman (ascetic) | मैं सुग्रीव का मंत्री, पवनपुत्र हनुमान हूँ। मेरे स्वामी आपसे मित्रता चाहते हैं। | Kish. 3 |
| 4 | Rama glances at Lakshmana with approval | Rama | लक्ष्मण… अद्भुत है इसकी वाणी! एक भी शब्द में दोष नहीं… जैसे वेदों का ज्ञाता बोल रहा हो। | Kish. 3 |
| 5 | Close-up on Hanuman's calm face; the disguise dissolves into golden particles; low-angle reveal of his true form; cut to black, then the Interval card | — | — | Kish. 4 (true form) |

Golden particles and the cut to black are artistic choices. The shoulder-carry to Sugriva
is saved for the next episode.

**Kannada**

1. Narrator: ಸೀತೆಯನ್ನು ಹುಡುಕುತ್ತಾ ಅಲೆಯುತ್ತಿದ್ದ ರಾಮ-ಲಕ್ಷ್ಮಣರು… ಋಷ್ಯಮೂಕ ಪರ್ವತಕ್ಕೆ ಬಂದು ತಲುಪಿದರು.
2. Hanuman: ವೀರರೇ! ನೀವು ಯಾರು? ನಿಮ್ಮಲ್ಲಿ ರಾಜರ ತೇಜಸ್ಸೂ ಇದೆ… ತಪಸ್ವಿಗಳ ಸಂಯಮವೂ ಇದೆ.
3. Hanuman: ನಾನು ಸುಗ್ರೀವನ ಮಂತ್ರಿ, ವಾಯುಪುತ್ರ ಹನುಮಂತ. ನನ್ನ ಒಡೆಯರು ನಿಮ್ಮ ಸ್ನೇಹ ಬಯಸುತ್ತಾರೆ.
4. Rama: ಲಕ್ಷ್ಮಣ… ಎಂಥ ಅದ್ಭುತ ಮಾತು! ಒಂದೇ ಒಂದು ಪದದಲ್ಲೂ ದೋಷವಿಲ್ಲ… ವೇದಗಳನ್ನು ಅರಿತವನೇ ಮಾತನಾಡುತ್ತಿರುವಂತಿದೆ.

**Telugu**

1. Narrator: సీతను వెతుకుతూ తిరుగుతున్న రామలక్ష్మణులు… ఋష్యమూక పర్వతానికి చేరుకున్నారు.
2. Hanuman: వీరులారా! మీరెవరు? మీలో రాజుల తేజస్సూ ఉంది… తపస్వుల నిగ్రహమూ ఉంది.
3. Hanuman: నేను సుగ్రీవుని మంత్రిని, వాయుపుత్రుడు హనుమంతుడిని. మా ప్రభువు మీ స్నేహం కోరుతున్నారు.
4. Rama: లక్ష్మణా… ఎంత అద్భుతమైన మాట! ఒక్క పదంలోనూ దోషం లేదు… వేదాలు తెలిసినవాడే మాట్లాడుతున్నట్టుంది.

## Voices (user brief 2026-12-17)

Five Telugu character voices, one identity each, reused in all three languages and every
episode: Narrator (deep, cinematic, deliberate), Rama (warm, medium-low, calm authority; not
bassy, `soft` fx), Lakshmana (young, firm, protective), Hanuman ascetic (soft but resonant,
very clear diction, humble), Hanuman true form (same identity, fuller and deeper; not needed
in this scene). Natural, not cartoonish; no music, effects or echo on the voice tests.
Speakers at least 2–3 semitones apart.

**Test voices, 2026-12-17 (awaiting user review; not yet in `assets/voices/`).** References
are `storyteller_female_warm.wav` (44.1 kHz, ~281 Hz) shifted with asetrate to a nominal
pitch; Indic-Mio pulls every output towards ~130 Hz, so the low voices are lowered again
after synthesis. Measured with studio/pitch.py; bass = 60–250 Hz energy share.

| Voice | Ref nominal | After TTS | Final | Bass | Files (work/voicetest/ramayana/review/) |
|---|---|---|---|---|---|
| Narrator | 90 Hz | 128 Hz | −4 st → ~110 Hz | 76% | 1_narrator.wav |
| Rama | 103 Hz | 131 Hz | `down2` + `soft` → ~126 Hz | 50% | 2_rama.wav |
| Hanuman (ascetic) | 128 Hz | ~151 Hz | none | 65% | 3_hanuman_ascetic.wav |
| Hanuman (true form) | 115 Hz | ~138 Hz | none | 69% | 4_hanuman_true_form.wav |
| Lakshmana | 147 Hz | ~172 Hz | none | 61% | 5_lakshmana.wav |

Gaps: narrator–Rama 2.5 st, Rama–Hanuman ascetic 3 st, Hanuman–Lakshmana 2.3 st.
Hanuman true form sits only 1.6 st above Rama; fine here (no lines after the reveal), but
it must be separated (by effect or pitch) before they speak in the same scene.
Whisper round-trip (te) recovers every line; Whisper itself slipped on తపస్వుల, భయపడకండి,
మాట్లాడుతున్నట్టుంది, so a native speaker should check those.

**Decision 2026-12-17: the user chose the round 1 voices.** Their references are in
`assets/voices/` (ramayana_narrator, rama_warm, hanuman_ascetic, hanuman_true,
lakshmana_young) and the spec is `stories/ramayana_interval_hanuman_meets_rama.yaml`.
Scene voiced in all three languages; takes picked by seed search: kn S02 seed 23 (seed 7
babbled), hi S03 seed 37 (word-perfect), hi S04 seed 11 (Rama ~113 Hz, ≥3 st below
Hanuman). Speech length: te 23.1 s, hi 25.5 s, kn 36.0 s (Kannada speaks slowly with long
internal pauses; capping pauses at 0.45 s would only reach ~32 s). Round 2 below is kept
for reference only.

**Round 2, 2026-12-17: cinematic pacing (style reference, not cloning).** The user pointed
at the trailer of Namit Malhotra's *Ramayana* (studio-owned; actors' voices) as a style
reference only. Its audio was downloaded to work/, measured, and deleted; nothing from it
was fed to the TTS. Findings (rough, music under every line): ~4–5 syllables/s with
1.3–1.5 s pauses between phrases (ours were 6–7/s with none); Rama low and level with the
narrator; Ravana higher with a wide, theatrical range (~11 st vs ~6 st for Rama).

Round 2 voices each phrase separately (split at … ! ? . ,), joins them with pauses (…
0.75 s, ! 0.55 s, . ? 0.5 s, , 0.3 s), slows the line slightly, then applies the voice FX.
Phrase-by-phrase synthesis lands ~1 st higher than whole-line synthesis.

| Voice | Reference | Post | Pitch | Bass | Pace | File (review2/) |
|---|---|---|---|---|---|---|
| Narrator | narrator_deep (90) | tempo 0.94, −6 st | ~91 Hz | 81% | 6.2/s | 1_narrator.wav |
| Rama | rama_warm (103) | tempo 0.94, −3 st, soft | ~127 Hz | 55% | ~4.3/s | 2_rama.wav |
| Hanuman (ascetic) | hanuman_ascetic (128) | tempo 0.95 | ~150 Hz | 68% | 3.9/s | 3_hanuman_ascetic.wav |
| Lakshmana | lakshmana_young2 (155) | tempo 0.97 | ~174 Hz | 55% | ~4.4/s | 4_lakshmana.wav |
| Ravana | ravana_bold (133), tag angry | tempo 0.92, −2 st | ~152 Hz | 65% | 3.1/s | 5_ravana.wav |

Open: Hanuman true form (~138 Hz) sits 1.4–1.6 st from Rama and Ravana; separate it
(pitch or FX) before it speaks with either. Slower pacing makes the scene longer: measured
lines 1, 2 and 4 are 6.2 s, 7.9 s and 10.5 s; with line 3 (~8 s) and the ~3 s reveal the
Telugu scene would run ~36 s, well over the 18–22 s brief.

**Decision 2026-12-17:** Kannada stays at its natural pace (~39 s with the reveal); no speed-up, no rewording.
