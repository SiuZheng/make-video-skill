# Writing the draft (plan.md)

The draft is the contract: the user approves it, then you build exactly that. It has to be concrete enough
that they can picture every shot and hear every sound - and that you can build it without guessing. The
template is in every new project (`plan.md`, from `<videokit>/template/plan.md`).

## Before writing

- Know the facts. Check numbers against good sources (NASA, ESA, papers, encyclopedias); write down where
  each comes from. Flag anything that depends on the date (e.g. "the world's tallest building"
  stops being true once a taller one opens).
- Write `script.md` first: the narration is the spine. ~150 words a minute at speed 1.2. One "> " line per
  recorded clip (a sentence or two that belong together); "## " sections are chapters and the places the
  camera moves on.
- A hook in the first 3 seconds of a long video: a question, a surprising number, an image that doesn't make
  sense yet. Shorts follow "The shape of a Short" below. Write 2-3 hook options (a first line and a first
  frame each); the reviewer picks one in the draft review.
- **The shape of a Short.** These rules come from the retention curves of real Shorts. The plan has to show
  every one. Check them against the user's own numbers (`references/channel-numbers.md`), and change a rule
  when their numbers stop agreeing with it:
  - **A question whose answer you can see.** Check the topic against four things before writing:
    1. **Viewers can't guess what happens.** If most viewers could answer the first line at once, pick
       another question. "Do fish sleep?" is a yes or a no, and then there's nothing to stay for. "What
       happens if you stop blinking?" has no obvious answer.
    2. **It shows on the character, big on a phone.** Something happening to a body or a face works best. A
       change of a few percent can't be seen, and anything small in the frame is tiny at phone size. Frame it
       close.
    3. **It stays on screen from about 2 s to the end and keeps changing.** The eyes sting, turn red, flood,
       blur. Each beat is the next stage, and the trouble gets worse, so people keep watching to see what it
       does next. When the same trouble just happens again and again, they leave.
    4. **Only the last line says why.** Every other line says what happens next.

    If what happens can't be seen, or would be small, pick another topic. Each new Short gets a row in
    channel-numbers.md's picture test, so these rules keep being checked.
  - **At most 32 seconds and 75 words; aim for 25-30 s.** That's about 55-65 words at speed 1.2, pauses
    included. People who stay tend to watch for about as long whatever the length, and the shorter Shorts
    get replayed more. If the recorded voice runs over, cut lines; don't speed the voice up.
  - **One idea: one question and its answer.** Extra facts are Shorts of their own. Nothing comes after
    the answer.
  - **Open a question in the first second; keep the why for the end.** The first line is under about
    10 words: a question nobody can answer yet, or a surprising claim that leaves something open.
    - Good: "What happens if you stop blinking?" or "An octopus has three hearts. One stops when it swims."
    - Not: a closed fact, such as "An octopus has three hearts", or a question with an obvious answer.

    The header poses the claim or the question, never the answer. What happens plays out on screen as the
    Short goes; why it happens lands in the last seconds, and the loop starts the question again.
  - **Seconds 3-10: no background.** That's where Shorts lose people fastest, on the first line of background
    after the hook: some history ("In 1928, a doctor noticed...") or a comparison ("Normally, your eyes...").
    Put something happening there instead: the character tries it, it goes wrong, it gets stranger.
    Background the story really needs comes later, in one line, acted out.
  - **While explaining, something happens every 2-3 seconds:** a new pose, a new picture, a gag. Make it
    the next stage of the same event (the thing grows, spreads, hits someone), not a new gag from nowhere:
    see the next rule. Retention curves go flat on gags and drop on dense explanation. Say it plainly: many
    viewers have English as a second language, so don't stack a metaphor on a fact.
  - **One continuous event, told in full sentences.** Squeezing a gag into every 2-3 s tempts you to cut the
    lines into fragments and to jump the picture with them, and the Short feels disjointed: "Dry eyes? Ouch!",
    "And the tears? Everywhere!", "Rub them? Worse!"
    - Every line is a full sentence with a clear subject: you, the water, the people it happens to. No
      fragments.
    - Each line follows from the one before, with "then", "but", "so" or "if", so the narration tells one
      event in order. The test: if a line could swap places with another and nobody would notice, it isn't
      connected yet.
    - Each beat grows out of the last: the same thing changing, or what it causes. Not a fresh gag that
      starts from nothing.
    - The picture moves on only in a way the viewer can follow: the tears run down the face, and the
      camera follows them to the floor in the same shot. Things don't appear from nowhere, the camera doesn't whip
      away and back, and no overlay splits the frame in two.

    The same idea told as one event, 61 words: "What happens if you stop blinking? First your eyes start to
    sting. Then they turn red, and so many tears pour out that they run down your face! But the tears don't
    help, so everything goes blurry, until your eyes just slam shut! Every blink wipes fresh tears across
    your eyes, and you need about fourteen thousand of them a day."
  - **Frame 0 is an action with a sound,** big and readable on a phone: the character at a third to two-thirds
    of the frame's height, with the familiar object. It's bright, never dark, grainy or nearly empty. No
    "Fun fact:", number or instruction opener.
  - **Loop on an action:** end on the answer and cut straight into frame 0's action, so frame 0 isn't
    quiet.
  - **Topic angle:** something that happens to a person, with a "wait, what?", holds viewers better than a fact
    about size or distance. Don't make two in a row whose stories turn the same way.
- Give it a voice: a "you", a surprise, an opinion or a joke. The reviewer checks "personality", and a
  textbook script reads as AI.

## Each section of plan.md

1. **The brief** - the answers from stage 0, in a table.
2. **The story** - a one-sentence logline, the hook, and the shape. For a long video: set-up → build →
   turn → payoff → ending. For a Short: the question → what happens, stranger at each beat, on screen →
   why, in one line → the loop. One line per section on what happens and why it matters.
3. **Scene by scene** - the table. One row per shot (a section usually has 2-4 shots). Columns:
   - *Time* (film time, roughly) and *Narration* (or the words on screen).
   - *What we see* - the picture and what the character is doing in it (riding, pointing at, standing on,
     reacting to something on screen).
   - *Camera & animation* - the move (push in, pull back, track, whip, orbit, hold with drift; never a
     locked camera), how things arrive (stagger, pop with overshoot, rise from a mask), the parallax layers
     (which `CamLayer`s: far range, near range, ground, foreground), and what moves besides the character (a
     second figure, props, screen chrome). On the gag and reveal beats, name the camera's beat: a crash zoom,
     a punch-in, a dutch angle, a kick.
   - *In → out* - the transition at each end, chosen by meaning (see pro-look.md).
   - *Lighting & colour* - where the key light comes from and how you see it (the sun's glare and flare, a
     lamp's shafts, glints, flashes on impacts), what glows, rays / flare / leak, the grade.
   - The richness layers belong in these columns too: what's in the background, the foreground and the
     ambient motion of each shot (pro-look.md "Make it rich"). A draft whose rows each name only one
     object will look plain on screen - enrich it before showing it.
   - *Sound effects* - one for every visible event (a whoosh with the move, a riser into an impact on a
     reveal, plips as things appear, ticks with a counter...).
   - *Music* - mood and how full it is here (quiet pad → full), any accent.
4. **Look** - palette (hex), type sizes, what's drawn in code vs pictures, how the character is used.
5. **Motion** - the easing, stagger, squash/stretch, parallax and hold rules for this video.
6. **Lighting** - the light's direction and colour per section, what blooms, the grades.
7. **Transitions** - the vocabulary used and where, with the reason.
8. **Sound** - the music's arc, the sound-effect palette and where each goes, ambience beds, the mix target.
9. **Quality** - resolution, fps (30; 60 only for lots of fast motion, and it doubles render time), codec,
   loudness, text sizes and safe areas, the checks you'll run, what gets delivered (with any extra caption
   tracks the brief asked for).
10. **Shorts** (if "both") - 3-5, each: hook header, which lines, the visual idea, length.
11. **Facts & sources.**
12. **Assets & cost** - a table of every asset (characters, props, icons, backgrounds): how it's made
    (drawn in code / emoji / generated / existing sprite), where it appears, and its cost. Follow the brief's
    answer; where it was "a mix", propose the source per asset here. List each action a character does with
    an item as a generated sequence (its frames, the sheets, the cost: SKILL.md, "The brief"). Then the costs:
    Gemini voice lines (cents), generated pictures (only if approved), and the render time (on the GPU: ~3-3.5 s
    of render per second of video when every shot is richly lit, 0.5-2 s for a typical mix; later fixes
    re-render only the chunks they change).
13. **Questions** - anything you need them to decide.

## Presenting it

First the draft review (review.md): the reviewer reads plan.md and script.md. It checks the facts and
the checklist as planned, and reads the script cold: where would a viewer swipe? Before the user sees the
draft, fix its defects, decide on its suggestions and take its hook pick.

In chat, give:
- the logline;
- the story in 4-6 lines;
- the scenes as a compact numbered list, one line each: what we see, the transition, the standout light
  or sound idea;
- the length and the word count;
- for a Short, the picture test in a line: why viewers can't guess it, and what we see on the character;
- the reviewer's verdict in one line: what it caught, and its cold read;
- the questions;
- a link to plan.md for the full table.

Ask "approve, or what would you change?". Revise plan.md (bump "v2", "v3") until they say go. Keep the
drafts short enough to read on a phone - the table carries the detail.
