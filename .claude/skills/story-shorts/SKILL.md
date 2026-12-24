---
name: story-shorts
description: How to make an original animated story Short (Hindu mythology or a true everyday-physics story) from idea to scheduled post - finding a sourced story, writing the question-hook-answer script, voices, drawings, movement, sound, cover and metadata, with the user's OK at each gate. Use whenever asked for a new story, script, voice, character, animation, or to finish or schedule one of these films. For cutting a Short out of an existing long video, use short-editor instead.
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

## Sound

- Real recordings and real music with a licence that allows monetised videos. No synthesised score, no film songs, no
  non-commercial licences.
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
- YouTube: `scripts/upload_youtube.py --file ... --publish-at <UTC> --category 27 --language en --thumbnail ...`. The video stays
  private until then. YouTube limits custom covers per day (error 429): try again later and tell the user.
- Instagram through the website: a copy under 10 MB, the 9:16 crop, own cover, own caption, Facebook sharing off.
- Open both schedules afterwards and read the date, time, title and cover before saying it is done.

## Working safely

- One heavy job at a time (drawing, voice, render): the Mac has 16 GB of memory.
- `work/ai_test/<film>/` is ignored by git and holds the only copy of the art, voices and film code. Never clean it up.
- This repo is public. Commit code and text only: no pictures, sound or video, no account details, no private video links.
