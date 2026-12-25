# What we have learned so far

The standing preferences and lessons behind this project, in one place. Newest rule wins.

This repo is public, so this file leaves out account details, release dates, private video links and channel
numbers. Those stay in local notes. How to make a film step by step is in `.claude/skills/story-shorts/SKILL.md`;
how to cut a Short from existing footage is in `.claude/skills/short-editor/SKILL.md`.

## Two kinds of work

| Work | Tool | Skill |
|---|---|---|
| Cut a Short from a long video | `scripts/make_short.py` | `short-editor` |
| Make an original animated story film | own drawings, voices and code per film | `story-shorts` |

The channel now runs on original story films in English, in a simple flat style. Two kinds are made: **mythology**
(always from a named scripture passage) and **true everyday-physics stories**. Ask before adding other languages.
A third kind: **wordless films with one reusable 3D stick man**, about 35-42 seconds, a small life lesson told by the picture alone.

## Stories and scripts

- **Script first.** Nothing is recorded, drawn or animated before every spoken line is approved.
- **Question, hook, answer in every script,** so the story holds attention and is easy to follow. The last line answers the
  first question in plain words.
- **Open like a director:** an odd true thing plus "Do you know why?". If everybody knows the story, start from the part
  they do not know.
- **Explain names.** "Dharma" alone lost first-time readers; "Dharma, the god of what is right" did not.
- **Test on a fresh reader** who has only the spoken words. Unclear "his" and "it", and a wish that is never said aloud, are
  the usual faults.
- **Never bookish.** Regional-language scripts are written fresh, the way a native tells a friend: the person's name instead
  of "he", respectful forms, and the English words people really use.
- **Funny plus motivational** is a good mix for wordless films. The surprise comes late, stays kind, and is never given away in the title or cover.
- **Search YouTube first.** Two ideas were dropped because many Shorts already told them.
- **A big saga is a series.** One event per episode, told with its details.
- **Never invent facts.** Read the passage or the first-hand source. Tradition is called tradition. Physics films judge the
  event, never the deity, and never claim that scripture predicted science.
- **Speed.** The strongest true-story Shorts we studied speak about 3.5 words a second and change the picture at least every
  3 seconds.

## Voices and sound

- Stick man films have no narrator. Their music is catchy, happy and uplifting, from free licensed tracks. Sitar, flute and mystery tunes
  were rejected for them. A trending song can only be added by hand in the phone app, so a sounds-only version is made as well.
- Sound follows the measured moment: read the time of each hit from the simulation or the code, never guess it.
- Real recordings beat imitation: a real beginner on a trumpet is funnier than a good player made to sound bad.
- An instrument the hero plays belongs to the story, so it stays in the version without music.
- Check big hits the way a phone plays them, without bass.
- The narrator explains; each character speaks in their own voice and keeps it across films.
- Default narrators: a young Indian man for mythology, a young soft American man for everyday physics, a woman for Kannada.
- A file name proves nothing. Measure the pitch before calling a voice male, female or a child, and measure the processed
  line, not only the reference.
- Avoid heavy bass on gentle or divine characters.
- Music and effects are real recordings with a licence for monetised use, credited where required. The self-made synth score
  was rejected.

## Pictures and movement

- One design per character or place. No sheets of variants.
- Every shot comes from the approved drawing. Redrawing a character for each shot made the art drift.
- Eye-level framing only. Low, high and tilted cameras were tried and dropped.
- Action is limited animation: wind-up, impact, aftermath, sold with a flash, a streak and a short shake. Frame-by-frame drawing
  is kept for a few key movements.
- Long props (staffs, spears, bows) are rigid pieces. Bending them with the body tears them.
- Real physics comes from a real simulation, run and checked alone before the film is built on it.
- Nobody stands perfectly still: a little breathing or a slow camera push keeps a held shot alive.
- Bad and good sounds are drawn too (black jagged notes, golden round notes), so the film works without sound.
- Heavy scenery, not the characters, makes a 3D render slow. Time one frame and simplify the background before the full render.
- Mythology stays 2D. AI video and detailed 3D characters were tested and set aside. The simple 3D stick man is the exception: built
  once, used again in every wordless film.
- Ramayana films follow Valmiki for dress and events.

## Check before showing anything

1. Eyes and lids sit on the real eye shapes, open, half shut and closed.
2. Shoulder, elbow, wrist and hand size match the approved drawing.
3. Mouths are clean while speaking.
4. Physics of each beat: a released string is straight, nothing floats, no leftover pieces of a removed prop, and wind and light agree.
5. The widest point of every gesture, not only the middle of the scene.
6. The final file from start to end: order of scenes, every line heard, loudness, no dark or frozen frames, a clean loop, and no words over a face.

Fix everything found, check again, and only then show it. When sound was checked by measurement and not by ear, say so.

## Cutting existing footage

- Learn what the scene is about before choosing the window. A clean transcript is not a reason to pick a scene.
- Ask which size and shape before rendering.
- When the picture looks small, choose `crop`, not `fit` or `blur`, unless the crop loses the payoff.
- English speech is always captioned. Regional speech is captioned only from subtitles already in the picture, never from a
  machine transcript nobody can check.
- Fresh studio trailers are often blocked within minutes. A grey thumbnail or a 404 can mean a block and not a bug.

## Publishing

- Upload, schedule or make public only when asked. Uploads stay private until their scheduled time.
- Title, description, tags and cover are made for search every time, and stay true to the film.
- Cover words sit below about y=300, because the Instagram grid cuts the top.
- A Short longer than one minute with a music claim is blocked, so stay under 60 seconds.
- YouTube limits custom thumbnails per day. If one is refused, use a frame from the film for now, and try once more half a day later.
- After scheduling, open the schedule and read back date, time, title and cover.

## Machine and repo

- 16 GB of memory: one heavy job at a time.
- Ask before any download or uninstall, with name, source and size. Remove tools that are no longer used, after an OK.
  Shared download caches stay, because other projects use them.
- No pictures, sound or video in git. Art, voices and per-film code live in `work/` and `assets/` on the Mac and need their own
  backup.
- Nothing from `credentials/` is ever read, printed or committed.
