---
name: story-shorts
description: How to make an original animated story Short (Hindu mythology, a true everyday-physics story, or a wordless 3D stick man film) from idea to scheduled post - finding a sourced story, writing the question-hook-answer script, voices, drawings, movement, sound, cover and metadata, with the user's OK at each gate. Use whenever asked for a new story, script, voice, character, animation, or to finish or schedule one of these films. For cutting a Short out of an existing long video, use short-editor instead.
---

# Making an original story Short

One 1080x1920, 24 fps film of about 55-60 seconds in the simple flat style. Read `docs/MEMORY.md` (rules
learned so far) and `docs/PRODUCTION_RULES.md` first. `stories/STORY_STYLE.md`, when it is there, holds the
finished films, reusable characters and story ideas.

## The gates

Never start a step before the user has approved the one before it. One gate, one message, one clear question.

1. **Idea.** Offer 2-4 stories whose source you have actually read. The user picks.
2. **Script.** Every word spoken, with picture and sound for each line.
3. **Voice and main character** together.
4. **Other characters and places**, one design each.
5. **Movement preview** with the voice only.
6. **Finished film** with sounds, music, cover, title, description, tags and `.srt`.
7. **Upload or schedule** only when the user asks for it.

## Finding the story

- Read the passage itself in a published translation, not a retelling. Write down book, chapter and link.
- Look for one odd, true thing: a gift worth less than flour, a blind king's embrace, a stuck whistle.
- Prefer the unknown side of a story people know. Skip what is crowded on YouTube.
- Later tradition is allowed only when it is called later tradition. If the famous detail is not in the text, leave
  it out and say so.
- For true stories find a first-hand source (a diary, a letter, a journal paper). Never add a crowd that laughed
  or an accident that nobody recorded.

## Writing the script

- **Question, hook, answer, all the way through.** Say aloud what the viewer is wondering, answer it in the next line,
  and let that answer open the next question. The last line answers the first question in plain words.
- **Line 1** is a question or a shock sentence in everyday words, with "Do you know why?" when it fits.
- **One hero, one object, few names.** Give each name a few words that say who the person is.
- Show something early that only makes sense late. The biggest fact comes last.
- The last picture runs into the first, so the Short loops.
- 125-200 words. Short lines, one picture for each line, a new picture every 2-3 seconds.
- Spoken words, never bookish. For Kannada and other Indian languages write fresh in the way a native tells a friend;
  do not translate line by line.
- Quoted lines are short paraphrases, and the description says so.
- **Clarity test before showing it.** Give only the spoken words to a fresh reader who does not know the story. Ask for the
  story, each "why", and any word or "his/it" that was unclear. Fix, then test again with another reader.

## Voices

- The narrator only explains. Every character who speaks has a voice of their own, and keeps it in later films.
- Mythology: the young Indian man. True everyday-physics stories: the young, soft American man, whose words and
  description are in `assets/voices/physics_narrator_young_soft_american.json`.
- You cannot hear audio, so measure: pitch against the character's age and sex, every word understood by a transcriber,
  pauses, and loudness of each line. Say plainly that you checked by measuring.

## Pictures and movement

- One design for each character or place, one seed. Fix the prompt only if the design fails a check.
- Every shot is built from the approved drawing. Never draw the character again for a new shot.
- Eye-level camera: wides, mediums, close-ups and slow pushes. No low, high or tilted angles.
- Deities with dignity. Violence only as a hint: a silhouette, a flash, a cut away.
- Before showing anything, zoom in on eyes, mouths, hand and wrist joins, and the edges of cut-outs. Check the physics of each
  beat: contact, weight, wind, light, what a released or broken thing looks like.
- Check the finished file too: no dark or frozen frames, no unplanned jumps, and the last frame matches the first.

## Wordless films with the 3D stick man

A second kind of film: about 35-42 seconds, no narrator, a few words on screen, one reusable 3D character in Blender.
Mythology stays 2D.

- **One idea, one picture.** It must be clear with the sound off, in the first three seconds. Hold back the giveaway: a mystery
  needs a clue that fools the viewer and still makes sense afterwards.
- **Funny and motivational work well together.** Let the joke carry the message: a late surprise that changes what we thought we saw, and is
  still kind. Never give that surprise away in the title, the cover or the description.
- **Show sound as a picture.** Bad music was black, jagged notes; good music was round, golden notes. The joke must work with the sound off.
- **Search YouTube for the idea before offering it.** Drop what is crowded, and say so.
- **Same gates.** Script as numbered shots with seconds, then one design picture, silent preview, then sound and cover.
- **Build the character once.** One script holds him and his poses; each film imports it. Feelings come from brows, eyes, mouth
  and body lean, not from new models.
- **Let the renderer do the physics.** A shadow comes from a real light and a real object, never drawn. Work out sizes first: shadow
  size = object size x (lamp to wall) / (lamp to object).
- **A lamp close to a small object burns it out.** Give the wall, the floor and the small object their own copy of the light, at the same
  point, with light linking.
- **Walking.** Drive the steps by distance travelled, so a planted foot never slides. A run must end where the next shot begins.
- **Simulate real falls and chains first, on their own.** Save the positions, then let the film read them. The simulation decides the sizes,
  gaps and timing, and gives the exact second of every hit for the sound. If it is played faster than real time, the description says so.
- **Keep the surprise hidden.** If something may only appear later, hide it with mist, distance or framing, and give it a shot of its own.
- **A very small object needs its own close-up,** a soft spotlight and a clear grip. Hands and fingers cover it easily.
- **Falls and breaking things.** Wind-up, contact, a dive, a flat landing with a tiny bounce, a held beat, then getting up. Pieces fly
  under gravity and come to rest on the floor.
- **Show time passing in one fixed picture.** Same place, same camera, and only the season changes, with a small joke in each.
- **A crowd is the same character again** in other colours, with hats. A child is a smaller copy. Give each a slightly different start time.
- **A prop held at the mouth or face hides the feeling.** Turn the player about 45-60 degrees to the side, and send flying things away from the face.
- **Hide what blocks the shot.** A bench or a person between the camera and the hero may be switched off for that shot. Switch it back on after.
- **Time one full-size frame before the big render.** If it is slow, look at the scenery first: join grass, leaves and flowers into a few
  single pieces, take needless detail off far hills, and change colours or visibility only when they really change. This made one film three times faster.
- **Draft first.** Quarter-size frames, every few frames, as a contact sheet: about 10 seconds of waiting. Then half-size stills of the key
  moments. Only then full size, split over 2-3 processes, with memory watched. After a
  fix, render only the frames that changed.
- **Never fully still.** When he stands and looks, add a little breathing or a slow push. A held pose of half a second or more looks frozen.
- **Leave room for the words.** Plan the empty space above his head in the shot itself, so on-screen text never covers his face.
- **Dust and smoke:** soft upright discs that fade at the edge. Round 3D puffs show a hard line where they cut into rock or ground.
- **Look for:** the character cut off at the frame edge, his face turned away when it matters, a light source showing by accident, a small hero too dark to read, crossed knees when
  sitting, two things that seem to touch because of the camera angle.
- **Measure the finished file:** jumps outside the cuts, frozen or dark frames, frame count and length.
- **Music:** catchy, happy and uplifting, from free licensed tracks. No sitar, flute or mystery tunes here. A trending song is usually
  copyrighted, so never bake one into the file: also make a sounds-only version, so the user can add the song in the phone app.
- **When a sound tells the story** (an instrument the hero plays), it is an effect, not background music. Keep it in the sounds-only version too.
- **Let the music act.** It stops dead on a bump, goes slow and tired when he is sad, leaves silence before the key moment, climbs with the
  action and opens at the win. Let the tune at the end run into the first second, so the loop is not heard.
- **Phone speakers have no bass.** Give every big hit a sharp, higher crack on top of the deep boom, and measure it with the low notes removed.

## Sound

- Real recordings and real music with a licence that allows monetised videos. No synthesised score, no film songs, no
  non-commercial licences.
- Free libraries: BigSoundBank and freesound.org (use the CC0 filter), incompetech.com (credit needed). Read the licence on each sound's own page.
  Avoid "share-alike" and non-commercial ones. Read the uploader's description too: a really badly played trumpet was found that way.
- Do not open on silence. A little applause or air in the first second makes the first big sound land harder.
- For a melody, list the notes and check them again in the finished file.
- Ask before every new download: file, source, size. Record it in `assets/LICENCES.md`.
- Voice stays about 9 dB or more above everything else. Silence just before an answer is a sound choice.
- Master to about -14 LUFS with peaks under -1 dB. Check the words again in the finished mix.

## Cover and words

- Cover: two or three huge words and one clear picture. Keep the words below about y=300, because the Instagram grid cuts the
  top. Look at it at phone-thumbnail size.
- Title: the viewer's own question, with the word people search for near the front.
- Description: answer first, then a question for the comments, sources, what is tradition or our own artistic touch, how it was made,
  music credit, three or four hashtags. Add a short safety note, taken from a maker's manual, when someone could copy it.
- Tags: about 400 characters, best first. Instagram text: shorter, the same credits, five hashtags.
- Files: `output/<name>.mp4` with `.thumb.jpg`, `.title.txt`, `.description.txt`, `.tags.txt`, `.instagram.txt`, `.srt`.

## Scheduling, when asked

- Usual times: YouTube 7:00 PM and Instagram 7:30 PM, India time.
- YouTube: `scripts/upload_youtube.py --file ... --publish-at <UTC> --category 27 --language en --thumbnail ...`
  (category 1 for stick man films). The video stays private until then.
- YouTube limits custom covers per day (error 429). Until it opens again, pick a good frame in Studio with "Select from video". Try the real
  cover once about half a day later, not every hour, and look at it in Studio.
- Instagram through the website: a copy under 10 MB, the 9:16 crop, own cover, own caption, Facebook sharing off. Look at the
  Facebook switch before touching it: it may already be off, and a click then turns it on. Check that the cover really shows before going on.
- Look at the page before the first click, and read back the caption, date, time and switches before pressing Schedule.
- Open both schedules afterwards and read the date, time, title and cover before saying it is done.

## Working safely

- One heavy job at a time (drawing, voice, render): the Mac has 16 GB of memory.
- `work/ai_test/<film>/` is ignored by git and holds the only copy of the art, voices and film code. Never clean it up.
- This repo is public. Commit code and text only: no pictures, sound or video, no account details, no private video links.
