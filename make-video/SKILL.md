---
name: make-video
description: >-
  Make a YouTube video end to end with the videokit toolkit (Remotion, code-drawn animation, Gemini voice). Asks the brief first (long 16:9 or Short 9:16, narration voice, look, how the characters and every other asset are made - drawn in code, emoji or Gemini-generated - and music), writes a full draft of the story and every scene's transitions, animation, lighting, sound effects and quality, checks that every narration line follows from the one before, and sketches the story as a code-drawn storyboard, all for approval BEFORE building anything, then records the voice, builds the timeline, music and mix, animates with the pro-look effects library, checks it automatically and has a reviewer agent check the draft, an animatic and the final cut for defects against a fixed checklist, and renders one 1080p file with the upload sheet. Use this whenever the user wants a new video, explainer, Short, animation, MV or lyric video made, or wants to turn an idea or a script into a video, even if they only say make a video about X, can you animate this, or do a short on Y. Not for advice questions about YouTube or ideas only - those get an answer in words.
---

# Make a video

The user makes YouTube videos with you: long explainers (16:9) and Shorts (9:16), animated in code with
Remotion, narrated by a Gemini voice, often starring a character sprite. This file is the whole process.
The tools live in `<videokit>`, the videokit folder of this repo (read `references/toolkit.md` before
running anything). If `<videokit>` hasn't been replaced with a real path, ask the user where they cloned
the repo (the folder holding `vk.py`), and use that path.

The user cares most about five things, and they're why the process is shaped the way it is:

1. **Nothing gets built before they approve a draft.** They want to see the story and exactly how every
   scene will look and sound - its transitions, animation, lighting, sound effects and quality - first.
   Changing a plan costs minutes; changing a render costs hours.
2. **It has to look professional.** Motivated transitions with motion blur, eased motion, depth, real
   lighting, a sound for everything that happens, clean 1080p. `references/pro-look.md` says what that
   means in practice and which components do it.
3. **They want the finished video, not a stream of questions.** A reviewer agent answers the questions along
   the way. It checks the work for defects against a fixed 10-item checklist, and the user gets the video once
   no defect is open. `references/review.md` says how: who decides what, the checklist, the prompts, and when
   to stop. Reviews come early (the draft, the animatic), when changes are cheap, not only at the end.
4. **They see the story as sketches before any video is made.** Every video gets a storyboard drawn in
   code: one rough panel per beat, with the line said over it. It goes to the user with the draft, and
   nothing is built until they approve it (draft.md, "The sketch").
5. **The narration flows.** No line may arrive from nowhere. In "You now have two Thursdays. The second one
   is slightly longer, and smells of toast", nothing says why it smells of toast, and the viewer hears it as
   meaningless. Every line of every video, nonsense films included, goes through the flow check before
   anyone sees the draft (draft.md, "The flow check").

## The stages

Each ✋ is a stop: wait for the answer before carrying on. **✋ user**: the user decides. **✋ reviewer**: the
reviewer agent does (one agent for the whole video - review.md).

### 0. The brief ✋ user

**For a Short, read the numbers first.** Before offering topics, look up every posted Short that is at least
2 days old and has no settled row yet: in YouTube Studio with a browser tool where the user is signed in,
reading only, or by asking the user (channel-numbers.md, "How to read Studio"). Add each one's rows to
channel-numbers.md, in the table of Shorts and in the picture test. Then say in a line what the new rows
show, and offer topics with that in mind. It takes a few minutes, and it's how the rules get checked against
a real audience. Skip it when nothing is posted yet.

Ask what you can't tell from the request, a few questions at a time, with options to pick from. Don't assume
any of these, even when the topic makes one likely:

- **Format:** long video (16:9, 1920×1080) · Short (9:16, 1080×1920, at most 32 s: draft.md, "The shape
  of a Short") · both (a long video plus 3-5 Shorts cut from it).
- **Narration:** AI voice (Gemini TTS; you'll send samples) · no narration (music + words on screen) · the
  user's own recording.
- **Look:** offer 3-4 concrete styles that suit the topic (e.g. cinematic code-drawn space with real light;
  clean flat motion graphics; hand-drawn doodle; storybook paper cut-out), each described in a line.
- **Characters:** their existing sprites (`python vk.py characters` lists them) · new characters made with an
  image-generation tool such as Gemini (Nano Banana, costs money) · emoji · drawn in code · none.
- **All the other assets** (props, objects, icons, backgrounds) - ask this separately, every time: drawn in
  code (free; the effects library's look) · emoji (free; the `Emoji` component, lit like everything else) ·
  generated with an image-generation tool such as Gemini (costs money) · a mix, decided asset by asset in the
  draft. Generated pictures are only ever made when the user picked that here. **Items a character holds,
  moves by hand or touches** look best drawn into the character's sprite, as a frame-by-frame action sequence.
  A code prop can only sit wholly in front of or behind a flat sprite, so it looks like it goes through the
  hand. Only things that fly or change on their own stay in code. Say so in this question, with the sheets it
  needs. If the user answers code only, an item the character holds gets a hand overlay instead: the fingers cut
  out of the sprite and drawn over the code item, so it sits in the grip.
- **Music:** an original score (mood: wonder / tension / playful / epic) · a score composed note by note for
  this video (a theme, chords and hits synced to the scenes - toolkit.md, "A composed score") · their own
  song (they send the audio and lyrics - never download it) · none.
- **Captions:** the video's own language only · or caption tracks in other languages as well, uploaded as extra
  subtitles while the words on screen stay as they are (toolkit.md, "Captions in other languages").

Also settle the topic, the length and the language if they aren't clear. For a Short, offer 3-4 topics that
pass draft.md's "A question whose answer you can see" (`references/topics.md` is where ideas are kept). For
each, give the first line, why a viewer can't guess the answer, what we'll see happen, and how its story
turns. Leave out any that turns the way the last Short did, and any topic already posted. Then make the
project:
`python -X utf8 vk.py new <folder> --title "..." --format long|short|both` (from the videokit folder; the
project is made next to it).

After that, tidy the videos that have gone public since the last one, if the user wants that. `vk.py tidy`
lists every project and what it could free; `vk.py tidy <folder> --yes` deletes it for good, so ask first
(house-rules.md). Do it after `vk.py new`, which copies the render browser from an older project.

### 1. The draft ✋ reviewer, then ✋ user

Research the topic (check every fact; note anything that depends on today's date), write `script.md`
(the narration, one recorded line per "> " line), then write `plan.md` from the template already in the
project. `references/draft.md` explains each section. The heart of it is the scene-by-scene table: for
every shot, the narration, what we see (and what the character does in it), the camera and animation, the
transition in and out, the lighting and colour, the sound effects and the music. Plus the look, motion,
lighting, transition and sound plans, the quality specs, the Shorts (if "both"), facts with sources, and
the cost. Write 2-3 hook options too (each a first line and a first frame).

**The flow check, on every video** (draft.md, "The flow check"). Go through script.md line by line and
write the answers into plan.md's flow table:
- what the line is about, named in the line itself or just said or shown;
- which earlier line or picture it follows from;
- for each new thing or detail it brings in (a smell, a pigeon), what in the story causes it.

A line with an empty answer gets rewritten or cut. Then read the whole narration as someone who knows
nothing about the plan. This holds for a nonsense film too: its premise may be absurd, but each line still
follows from the one before.

**The sketch, on every video** (draft.md, "The sketch"). Write a small script in the project
(`sketch/storyboard.py`) that draws the story with this skill's `scripts/sketch_sheet.py`: one rough panel
per narration line and per beat without a voice, in the video's shape, with the time, the line, the camera
move and the sound under it. Code only: no generated pictures, no downloads, no voice, and no rendered
scenes. It makes `out/sketch/storyboard-N.jpg`. Look at every sheet yourself before anyone else does: read
the panels in order without the captions, and fix the plan wherever the story can't be followed.

A Short follows draft.md's "The shape of a Short":
- at most 32 s and 75 words;
- one idea: a question opened in the first second, whose answer viewers can't guess;
- what happens shows on the character, big on a phone, from about 2 s to the end, and gets stranger at each beat;
- only the answer to the opening question waits for the last line; any other new thing gets its reason
  where it comes up, in a few words;
- no background line in seconds 3-10;
- something happening every 2-3 s, each beat growing out of the last;
- one continuous event, told in full sentences: every line has a subject and follows from the one before
  (then, but, so, if), and the picture moves on only in a way the viewer can follow;
- an action with a sound at frame 0.

**The draft review:** give the reviewer plan.md, script.md and the sketch sheets (review.md, "Starting
it"). Then:
- fix every defect it finds;
- take or turn down its suggestions;
- rework the line its cold read would swipe at, and every line its flow read names;
- redraw the sketch panels the fixes change;
- take its hook pick into the draft;
- log what you took and didn't in `out/review/decisions.md`.

Then send the user the sketch sheets and a short summary in chat, with a link to `plan.md`:
- the story in a few lines;
- the narration in full, as it will be said;
- the scenes as a compact list;
- anything you need them to decide;
- the length and the word count;
- the reviewer's verdict, in one line.

Ask for approval or changes, revise (the sketch too), and repeat until they say go. Do not record,
generate or animate anything before that - this is the first rule of the whole process. The sketch is the
one thing made before their yes, and it costs nothing.

If the story changes after the approval (a line rewritten, a beat added or dropped), run the flow check
on the new lines, redraw the panels and show the user before building on.

### 2. Voice (if narrated)

- A voice the user already picked for an earlier video needs no question. The first time, or for a new voice
  or style: `vk.py voice samples` → send the user the samples → ✋ user: they pick by ear (agents can't hear, so
  this one never goes to the reviewer). Set it in `video.json`, with `speed`. New projects start with Gemini
  "Sulafat", recorded calmly and played at `speed` 1.2.
- `vk.py voice record` (cached; identical lines are reused from other projects for free), then
  `vk.py words` (word timings + a check that each line says what the script says; listen to any it flags).
- **Check a Short's length now,** before anything is built: the recorded lines plus the pauses, divided by
  `speed`. If it runs over 32 s, cut words or pauses, never speed the voice up, and tell the user in a line what
  you cut.
- Gemini 402 = the prepaid credits ran out: stop and tell the user.

### 3. Look ✋ reviewer

- Make every asset the way the approved draft's asset list says (code, emoji, generated or existing):
  - existing sprites go in `CHARACTERS` / `PROP_DIRS` in `scripts/build.py`;
  - generated (only if approved): an image-generation tool such as Gemini, cut into transparent PNGs and
    brought in the same way (toolkit.md, "Generated pictures");
  - a character's actions with an item (reach, grip, squeeze, bite, release): a generated sequence with the item
    in the character's hand in every drawing. toolkit.md, "Actions with an item", says how:
    - one action per row of a sheet, with a reference picture of the item;
    - the head and body taken from one drawing, so the face doesn't flicker;
    - each drawing held 2-3 video frames, and the last one until the next pose;
    - the code version taking over where the character lets go;
  - emoji: `<Emoji char="🚀" .../>` (fx/emoji.tsx) with the scene's rim light and a contact shadow;
  - code: drawn in the scene with the fx library (LitSphere, Sun, shapes, DrawPath...).
- Build 3-4 **style frames** - the key moments of the draft, fully lit - as a contact sheet
  (`vk.py stills ...`) and send it to the reviewer ("A choice along the way"): approve the look or say what to
  change. Log the answer.

### 4. Build

1. `scripts/build.py`: fill in from the draft - pauses (a Short's start tight), cues (`c.at(line, 'phrase')`),
   `MOVES` (how each section arrives), `effects()` (a sound for every event), `music()` (mood, intensity arc,
   accents - or the composed score), `ambience()`, the YouTube text. Run `vk.py build`.
2. Scenes: one file per scene in `src/scenes/`, written in story seconds against the cues, using `src/fx`
   (camera, depth layers, lighting, particles, kinetic text, the character's track). List them in
   `src/Video.tsx` with their transitions. Keep the character inside the action (standing on, riding,
   pointing at, reacting to what's on screen) - a character just floating around reads as filler.
   Block every shot out first - placed, timed to its cues and moving - before the lighting and the
   richness pass. Moving means more than the character: from the blocking on, each shot has a camera that
   drifts or travels, `CamLayer` depth bands and something else in motion. A Short with a still world behind
   its character looks plain, however rich each frame is.

   For a Short, `src/Video.tsx` burns the captions in. Put the hook over the scenes too, for the first seconds:
   `<Header text="What happens if|you *stop blinking*?" t={t} hideAt={3} />` from `src/shorts/kit.tsx` (`|` starts
   a new line, and the words between stars are gold). If the voice says the same words then, leave that line out
   of `CAPS`.
3. **The animatic ✋ reviewer:** `vk.py animatic` renders the whole video at half size with its real
   sound and no motion blur (about 1.5 min for a 30 s Short) and runs the pacing checks on it. Send it to the
   reviewer (the animatic prompt). Fix the hook, the timing and the clarity now, before the polish.
4. Shorts (if "both"): specs in build.py via `kit.shorts.build`, a scene per Short in `src/shorts/`.
5. Richness pass: go shot by shot against "Make it rich" in `references/pro-look.md` and add effects wherever
   a shot is plain. Each shot needs:
   - a background with depth;
   - a light you can see;
   - the subject sitting in the world;
   - something in front;
   - a camera that never locks;
   - background life;
   - the finish;
   - the sound.

   Every video should feel rich, so this is part of the job, not an extra. Keep the restraint
   rules so it stays clean, and keep effects off the text.

### 5. Check (loop until clean)

`vk.py qa` renders every cue and every transition midpoint into contact sheets (`out/qa/`) and then runs the
**automatic checks** → `out/qa/<comp>_checks.md`:
- **the text,** measured on the page itself: under YouTube's or TikTok's buttons and titles, too small (under
  40 px in a Short, 28 in a long video), overlapping, or running off the frame;
- **the newest render:** stretches where the picture barely changes, shots where the background sits still
  (under 25% of the frame moving), one-frame pops (an odd frame, content swapping as a whip starts, two hard
  cuts within 1.2 s), a blur snapping on or off, gaps in the voice, uncovered strips along the frame's edge,
  the loop seam and the loudness;
- **the last build's sound:** effects buried so deep nobody can hear them.

Fix every problem it lists, and look at each "worth a look". Then go through the sheets against the checklist
in `references/pro-look.md` - transitions mid-way, lighting direction, the character in the scene, no plain
frames (anything that looks flat or empty gets enriched) - fix, and run it again (`vk.py qa --auto` reruns
only the checks, about a minute). Do a short test render (`vk.py render --frames 0-150`) to see real motion
and the render speed before the full render. Renders reuse every 4 s chunk whose frames didn't change, so
after a fix just run the render again (`--fresh` only after changing a canvas drawing or swapping a video
file).

### 6. Final ✋ reviewer

- `vk.py final` (and `vk.py final --comp Short-<id>` for each Short): 1080p H.264, backed up as v1/v2...,
  checked for size, fps, codecs, -14 LUFS and true peak. It's one file, for YouTube and TikTok alike: no
  separate TikTok cut, phone preview or 720p copy. Then `vk.py qa --auto` on it.
- **The final review** (review.md, "Rounds and when to stop"): the reviewer checks it against the
  checklist and picks the title.
  1. Fix every defect, and take or turn down its suggestions.
  2. Log the decisions.
  3. Render again.
  4. Send the new version with the previous one, for a check of the fixes.

  It passes when no defect is open. Stop after that check either way, and tell the user anything still
  open.
- The upload files:
  - for a long video, `captions.srt` (a Short's captions are in the picture);
  - one `captions_<code>.srt` for each extra language the brief asked for;
  - `youtube.md`, written by the build (kit/publish.py): the title, the description, the tags, a line of
    TikTok hashtags, and below them the notes and sources for reference. A Short's description is one
    paragraph; a long video's adds its chapters, the notes on the numbers and the sources;
  - for a long video, a thumbnail (`src/Thumbnail.tsx` → 1280×720 jpg) and, for the Shorts cut from it, a
    `shorts.md` that you write: each Short's title, description and tags.

### 7. Deliver

Give the user the finished video: send the file, or its path when it's too big to send. Summarise what's in
it scene by scene and how it checked out:
- what the reviews caught and you fixed;
- anything still open;
- the reviewer's channel notes (things about the channel as a whole - their call);
- that the reviewer judged the sound by meters only, so their own watch with sound is the last check;
- the upload notes.

Then leave a note for the next session: what was made, where, and what the user decided. The next Short's
brief reads this one's numbers (stage 0). If the user asks how it did sooner, add its rows to
`references/channel-numbers.md` then. Once a Short is posted, take its idea out of `references/topics.md` and
add how it turned. Give every posted video its row in `published-videos.md` (toolkit.md, "Tidying up a posted
video"). Once it's public, offer to run `vk.py tidy <folder> --yes`.

## Rules that always apply

`references/house-rules.md` has the standing rules - read it once per video. The short version:
never print the API key; no generated images without a yes; never download songs or put other artists' lyrics
on screen; "just asking" questions get answers, not builds; draft before building; a code-drawn sketch of
the story before any video; every narration line follows from the one before; 1080p only; the reviewer
answers the stage questions, while the brief, the draft, a new voice, money and anything public stay with
the user.

## References

- `references/review.md` - the reviewer agent: who decides what, the 10-item checklist, the prompts for
  each stage, the decision log, and when to stop.
- `references/draft.md` - how to write the draft (plan.md) and present it, including the flow check, the
  sketch and the shape of a Short (length, hook, pacing).
- `scripts/sketch_sheet.py` - draws the storyboard sheets: panels, stick figures, labelled props, arrows.
- `references/topics.md` - a template for keeping ideas for the next Shorts: checked facts, what we'd see, and
  how each story turns.
- `references/channel-numbers.md` - a template for the user's own YouTube numbers (stay rate per Short,
  retention curves, the picture test) and how to read Studio.
- `references/pro-look.md` - the professional standard: transitions, animation, lighting, particles, type,
  sound, quality checks, render performance, and the components for each.
- `references/toolkit.md` - videokit commands (the automatic checks, the animatic, tidying up), the project
  layout, the story clock, build.py hooks, captions, Shorts, music videos, Windows gotchas.
- `references/house-rules.md` - the standing rules and why.
