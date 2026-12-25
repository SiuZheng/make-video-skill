# Reviews: the reviewer agent and the defect check

The user doesn't want to be the approval gate at every stage. They want a finished video they can be proud
of. So the questions you'd ask them along the way go to another agent, which also reviews the video, and they
get the video once no defect is open.

**There's no score.** The reviewer checks a fixed list of 10 items for defects. A score doesn't predict what
viewers do. What a review does catch is real errors, such as an unsupported fact in the draft or a diagram
drawn backwards, and catching those is the job.

Lessons that shaped it:
- **A fresh, "strict" reviewer every round drifts.** Judging each round against the best Shorts on YouTube, it
  marked down what no round could change (the AI voice, the mascot's style), gave no credit for fixes it had
  never seen the need for, and undid the previous reviewer's taste. That's why there's one reviewer per video,
  a decision log, and channel notes kept apart from defects.
- **A checklist can't see what viewers do.** Only the real numbers in `references/channel-numbers.md` show
  that.
- **Contact sheets hide stillness.** A Short can pass every frame and still look too plain in motion, because
  only the character and the labels move. So motion is judged from consecutive frames (see "How to watch").

## Who decides what

| Decision | Who |
|---|---|
| The brief (format, voice, look, characters, assets, music) | the user |
| The draft (plan.md, script.md and the sketch of the story) | the reviewer first, then the user approves it (with the sketch sheets and the reviewer's verdict) |
| A new narration voice | the user, by ear. Agents can't hear, so the reviewer never picks a voice. A voice the user already picked needs no question |
| Style frames, design choices along the way, the title | the reviewer |
| The animatic and the final cut | the reviewer, by the defect check |
| Anything that costs money beyond the approved draft (new generated pictures), posting, anything public | the user |
| Whether the final is good | the user, watching it with sound. Say so when you deliver: the reviewer judged the sound by meters only |

## One reviewer for the whole video

- **Start it once,** at the draft review, as a separate agent (a subagent, or a second session). Save how to
  reach it in `out/review/reviewer.txt`.
- **Continue that same agent** for every later question and review. It then remembers what it asked for and
  can compare versions.
- **Keep a record:**
  - each reply goes in `out/review/<stage>-r<N>.md`;
  - each round gets one line in `out/review/rounds.md`: the stage, the round, the defects found, the
    defects still open, and the file.
- **If the agent is gone** (a new session, a context reset), start a new one. Give it `rounds.md`,
  `decisions.md` and the latest reply, so it carries on instead of starting cold.
- **Give it the files, not your conclusions:**
  - plan.md, script.md and youtube.md (and any `captions_<code>.srt`);
  - the sketch sheets, `out/sketch/storyboard-N.jpg`;
  - the video, and the previous version;
  - `out/qa/<comp>_checks.md` (the automatic checks) and `decisions.md`.

  Never give it your own review notes, older drafts or chat summaries. They anchor it.

## The checklist (10 items)

For each item the reviewer reports:
- **Defects:** the item's rule is broken, or something is plainly wrong. Each one comes with a timestamp
  and a fix. Every defect gets fixed.
- **At most one suggestion:** something that would make it better without being wrong now. You decide
  whether to take it, and log the decision.

Judge what this video can change, by what this channel's tools make: code-drawn animation in Remotion, a
Gemini AI voice, the character sprites. Don't judge against a studio with animators and voice actors. Things
only a different toolset or channel style would fix (another voice, a new character style, the caption
template) go under **Channel notes**, never under defects.

| # | Item | It's a defect when |
|---|---|---|
| 1 | Hook | For a Short (draft.md, "The shape of a Short"), any of these: frame 0 isn't an action with a sound; frame 0 isn't big and readable at phone size (the character at a third to two-thirds of the frame's height, with the object); the first frame is dark, grainy or nearly empty; there's no surprising claim or open question by about 1 s; the hook or the header gives away the answer; most viewers could guess the answer from the first line; it opens on "Fun fact:", a number or an instruction. A long video gets 3 s. |
| 2 | One idea, length | A Short runs over 32 s or 75 words. It has more than one idea. Facts come after the answer. A fact is told twice. |
| 3 | Accuracy | A number, direction, scale or on-screen word is wrong or misleading, or doesn't match the narration. |
| 4 | Pacing, flow | A Short has a background line (history, a comparison, set-up) between 3 and 10 s. A line of a Short before the last answers the opening question, or is a whole line of explanation or history: only the answer to the opening question waits for the last line, and any other new thing gets its reason in a few words inside the line that brings it in ("so", "because"), which is not a defect. A voice pause runs over ~0.7 s without being a deliberate beat. Nothing new happens for over 3 s while explaining (no gag, pose change or new picture). Something is too quick to read. **It feels disjointed (draft.md, "One continuous event, told in full sentences"):** a line is a fragment with no subject ("Bad idea."); a line doesn't follow from the one before (it could swap places with another unnoticed); a beat starts a fresh gag instead of growing out of the last; the picture jumps where the viewer can't follow (an item appears from nowhere, a whip away and back, an overlay that splits the frame). **A line comes from nowhere, in any video, nonsense films included (draft.md, "The flow check"):** it isn't clear what the line is about; nothing said or shown before leads to it; it brings in a thing, detail or claim with no cause the viewer has heard or seen ("The second one is slightly longer, and smells of toast": nothing made toast); it could be taken out and nothing would be lost. An absurd premise is fine, and so is a surprise the viewer can trace back a second later. |
| 5 | Visuals explain | A line has no picture that shows it. The key idea is only said, not seen. A line needs decoding (a metaphor stacked on a fact). In a Short, what the question is about isn't on screen and big at phone size from about 2 s to the end, or a beat passes without it changing, or the same trouble just happens again instead of getting worse. |
| 6 | Readable | Text is under 44 px in a Short (30 in a long video), low in contrast, outside the safe zones, overlapping, or not up long enough to read. |
| 7 | Polish | Motion is unmotivated or not eased. The light has no visible source or changes direction. There's a glitch, pop, uncovered edge or frozen frame. The character doesn't act in the scene. Something the character holds or touches passes through a hand or the body, or the face flickers between the drawings of an action (toolkit.md, "Actions with an item"). **The character stays the same:** the pose, face and action don't change for more than about 3 s (a bob or a sway alone doesn't count). **A shot sits still:** the camera doesn't move (at least a drift), there's no parallax depth, or nothing besides the character moves. An automatic "background sits still" note that stands is a defect. |
| 8 | Sound | The voice isn't clear, or isn't about 12 dB over the music. An event has no sound. The loudness isn't -14 LUFS, the true peak is over -1 dBTP, or there's a click. Judged from measurements. |
| 9 | Ending | A Short doesn't end on the answer, or its loop seam can be seen or heard. |
| 10 | Personality | The script reads like a textbook: there's no "you", surprise, joke or opinion. |

**What gets checked at each stage:**
- **The draft:**
  - all 10 items from plan.md and script.md. Items 4, 6, 7 and 8 are checked as planned: does the plan
    cover them? For 7, every scene row must name its camera move, its depth layers, its visible light and
    what moves besides the character;
  - **the cold read:** first answer script.md's first line the way an ordinary viewer would, before
    reading on. You know more facts than they do, so ask whether most people scrolling past would
    already know or guess the answer (if so, that's an item 1 defect). Then read it as that viewer and
    name the line where you'd swipe, and why;
  - **the flow read:** read script.md's "> " lines alone, top to bottom, as someone who has seen no plan.
    For each line: what is it about, what earlier line leads to it, and does every new thing in it have a
    cause already heard or seen? Quote every line that fails, say what is missing and give a rewrite. Each
    is an item 4 defect. Don't trust plan.md's flow table: judge the lines yourself;
  - **the sketch:** look at the sheets in `out/sketch/`. With the captions covered, can the story be
    followed from the panels in order? Does every line have a panel that shows it (item 5)? Does anything
    appear in a panel with no way of having got there (item 4)? Judge the story and the framing only: the
    drawings are rough on purpose, so nothing about their look is a defect;
  - **the turn:** does the story turn the way the last Short's did (topics.md, "How the last ones turned")?
    That's a suggestion, not a defect.
- **The animatic:**
  - every item except 7, since the polish comes later. Still list any shot that sits still (only the
    character moves) under "anything in the plan to change now": camera moves and depth layers are
    structure, not polish;
  - the cold read again, on the animatic;
  - whether it still tells the story the approved sketch shows. A beat added, dropped or reordered since
    then goes under "anything in the plan to change now", for the user to see.
- **The final:** all 10 items.

**Pass (deliver):** no open defects.

## What the reviewer sends back

- **Defects:** worst first, each with a timestamp and its fix.
- **Suggestions:** at most three, ranked, each saying what, where and how. They're optional.
- **The cold read** (the draft and the animatic): the line where a viewer would swipe, and why.
- **The flow read** (the draft): every line that comes from nowhere, quoted, with what is missing and a
  rewrite; or "every line follows".
- **Channel notes:** points about the channel as a whole. You pass them to the user when you deliver.
- **From the second round:** which defects are fixed and which are still open.
- **What it couldn't judge.**

## The decision log (`out/review/decisions.md`)

Every suggestion you take or turn down gets one line: what, the round, and why. For example:

- `final r1 #4: hold the key number's label 1.2 s - done`
- `final r2 #7: drop the close-up of the map - kept: it's where the arrow shows the direction`

The reviewer reads the log each round and reopens a decision only when it causes a defect. This is what
stops the round-to-round drift.

## Rounds and when to stop

- **The draft:** one review. Fix the defects and decide on the suggestions. If the flow read named any
  line, send the reviewer the rewritten script once more, for the flow read only. Then show the user the
  draft, with the sketch sheets, the reviewer's verdict, its cold read and its hook pick.
- **The animatic:** one review, plus a second only if the first found structural problems: the hook, the
  order, dead stretches, or a background line in seconds 3-10. Fix the timing before the polish.
- **The final:** one review, then one check of the fixes:
  1. fix every defect, and take or turn down the suggestions;
  2. log the decisions;
  3. render (`vk.py final` keeps the previous version as out/<slug>-vN.mp4);
  4. run `vk.py qa --auto`;
  5. send the reviewer the new version and the previous one. It confirms each fix and looks for anything
     the fixes broke.
- **Stop** when no defects are open, or after that check of the fixes. Then deliver with:
  - the defects found and fixed,
  - anything still open, and why,
  - the channel notes.

## How to watch (the reviewer reads this)

- **Tools:**
  - ffmpeg is on PATH.
  - Python 3.11 has PIL, numpy and scipy.
  - Look at the pictures themselves with whatever tool shows you an image.
  - Write longer scripts to files: on Windows, multi-line `python -c` breaks in the shell.
- **Where to work:** scratch output goes in `<project>/out/review/` (create it). Change no other file, and
  install or download nothing.
- **Start from the automatic checks** (`out/qa/<comp>_checks.md`). Confirm or dismiss each flag: they're
  measurements, not verdicts.
- **Watch it properly:**
  - contact sheets every 0.25-0.5 s with timestamps;
  - full-resolution frames at the busiest moments;
  - 10-12 consecutive frames around every transition and fast move, to judge motion;
  - **for each shot, two frames 1 s apart side by side** (or the checks' "background sits still" notes). A
    sheet makes a still shot look rich. If the sky, the ground and the background are the same in both
    frames, the shot sits still.
- **As on a phone.** In a Short, YouTube's and TikTok's UI covers:
  - the top ~140 px (search, camera);
  - the right ~140 px from mid-height down (the buttons);
  - the bottom ~380 px (the title and channel name).

  Check text size, contrast, clutter, how long text stays up and how fast things change.
- **The science:** check what's on screen against the narration, including directions and motions
  (rotation and orbit directions, where the Sun rises, whether counters match the picture).
- **The sound, which you can't hear:**
  - judge it from measurements: ffmpeg ebur128 and astats, loudness over time, and the voice against the
    music in 250 ms windows (word timings are in src/timeline.json, on the story clock: divide by `speed`);
  - check the loop seam in the sound;
  - say plainly what you couldn't judge by ear.
- **The opening strip (Shorts):**
  1. Read `references/channel-numbers.md` first. It has the channel's real stay rates and retention curves
     (once the user has filled it in).
  2. Put the frames at 0, 0.25, 0.5, 1, 1.5, 2 and 3 s side by side. At 30 fps:
     `ffmpeg -i <video> -vf "select='eq(n\,0)+eq(n\,8)+eq(n\,15)+eq(n\,30)+eq(n\,45)+eq(n\,60)+eq(n\,90)',scale=300:-1,tile=7x1:padding=6:color=white" -frames:v 1 -fps_mode vfr out/review/opening.jpg`
  3. Judge them at phone size:
     - Does frame 0 move and make a sound?
     - Is the character big?
     - Is the first frame bright?
     - Is a question open by about 1 s, without the answer?
- **Seconds 3-10 (Shorts):** read what's said there in src/timeline.json (story clock: divide by `speed`).
  That's where Shorts lose people fastest, on the first line of background.
- **The thing the question is about (Shorts):** take one frame per beat, from 2 s to the end. Is it on
  screen in each, big at phone size, and has it changed since the beat before?
- **How often the character changes:** from frames every 0.5 s, list when the pose, face or action changes. A
  gap over about 3 s is an item 7 defect.
- **Where a hand meets an item:** look at 6-10 consecutive frames at full size around every grab, squeeze,
  bite and let-go.
  - The item sits in the grip: the fingers in front of it, the palm behind.
  - The face holds still from drawing to drawing.
  - Where the character lets go, the code item starts exactly where the drawn one was.
- **Judge** the hook, the pacing (dead time, stretches with nothing new) and whether the loop works.

## Prompts

Fill in the `<...>`s (`<make-video>` is the folder this workflow is in, as a full path) and keep each to what
the stage needs.

**Starting it, with the draft review:**

```
You're the reviewer for one YouTube <Short | long video> on <channel> (<what the channel is, its views>),
from the draft to the final cut. Over the next hours you'll be asked to review this draft, choose between
options (style frames, design choices, the title), review an animatic, and check the final cut until no
defects are open. Keep your judgments consistent from one step to the next. The decision log
(<project>/out/review/decisions.md, once it exists) lists what's settled.

First read <make-video>/references/review.md, sections "The checklist" and "What the reviewer sends back".
Then read <make-video>/references/channel-numbers.md (the channel's real stay rates and retention curves) and
<make-video>/references/draft.md, "The shape of a Short".

There's no score. Report defects (an item's rule broken, or something plainly wrong) and at most three
suggestions. Judge by what this channel's tools make, not by studios. Anything only a different toolset or
channel style would fix goes under Channel notes, never under defects.

Now the draft: <project>/plan.md, <project>/script.md and the sketch of the story, drawn in code, in
<project>/out/sketch/ (rough on purpose: judge the story and the framing, not the drawing). Read no other
notes. Check every fact against good sources. Send back:
1. Defects, worst first, each with its fix (items 4, 6, 7 and 8 as planned).
2. The cold read: before reading on, answer script.md's first line the way an ordinary viewer would.
   Would most people scrolling past already know or guess the answer? Then read it as that viewer. At
   which line would you swipe, and why?
3. The flow read: read script.md's "> " lines alone, in order, as someone who has seen no plan. Quote
   every line where it isn't clear what it's about, nothing before leads to it, or a new thing or detail
   has no cause the viewer has heard or seen. Say what's missing and give a rewrite. This goes for a
   nonsense film too: absurd is fine, unconnected is not.
4. The sketch: with the captions covered, can you follow the story from the panels? Which line has no
   panel that shows it? What appears from nowhere?
5. Suggestions: at most three, ranked.
6. The hook: pick one of these, or write a better one: <2-3 options, each a first line plus a first frame>.
7. Channel notes.
Keep it under about 800 words.
```

**A choice along the way:**

```
A choice for you (<stage>): <the question>. Options: <paths, one line each>. Pick one, say why in a line
or two, and say anything you'd change. The decision log has what's settled.
```

**The animatic:**

```
The animatic is ready: <project>/out/<comp>_animatic.mp4. It's half size with no motion blur yet; the
polish comes later. Judge the hook, the timing, the clarity and the sound. The automatic checks are in
out/qa/<comp>_checks.md. Watch it as review.md's "How to watch" says. Send back:
- defects for every item except 7, each with its fix;
- the cold read: the second where you'd swipe, and why;
- anything in the plan to change now, before the polish.
```

**The final, round 1:**

```
The final cut: <project>/<Title>.mp4 (<size>, <length> s<, made to loop>). The automatic checks are in
out/qa/<comp>_checks.md; the description and tags are in youtube.md. Send back:
1. Defects, worst first, with timestamps and fixes.
2. Suggestions: at most three, ranked.
3. The title. Keep "<working title>" or pick a better one: at most 60 characters, true to the video, and
   it makes people tap. Add 2 alternatives with a line each.
4. Channel notes.
5. What you couldn't judge.
Keep it under about 700 words.
```

**The final, the check of the fixes:**

```
Round 2: <project>/<Title>.mp4. The previous version is out/<slug>-v<K>.mp4. What changed: <list>; the
decision log has why. For each defect from round 1, say fixed or still open. Then list anything the fixes
broke. Don't reopen a logged decision unless it causes a defect.
```

## Delivering

Tell the user, in a few lines:
- what the reviews caught and you fixed, in a line (not every item);
- anything still open, and why;
- the reviewer's channel notes, as things they might change about the channel (their call);
- that the reviewer couldn't hear the video. Their own watch with sound is the last check.
