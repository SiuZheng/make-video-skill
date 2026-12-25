# make-video

A workflow and a toolkit for making YouTube videos and Shorts end to end: narrated, code-animated videos in
1080p (16:9 or 9:16), with captions and an upload sheet. It's written for an AI coding assistant to follow. You
give it a topic, and it takes the video through the whole process.

1. **The brief.** Format, voice, look, characters, assets, music and captions.
2. **The draft** (`plan.md`). Every scene's picture, camera, transitions, lighting, sound and music. A
   reviewer agent checks it for defects first, and nothing is built until you approve it. With it come a
   check that every narration line follows from the one before, and a storyboard of the story sketched in
   code.
3. **The voice.** Gemini TTS, cached per line, then word timings with faster-whisper.
4. **The build:**
   - a timeline on a "story clock";
   - sound effects for every event;
   - an original or note-by-note composed score;
   - a mix mastered to -14 LUFS.
5. **The animation.** [Remotion](https://www.remotion.dev) scenes with an effects library:
   - transitions with motion blur;
   - a camera and parallax depth layers;
   - textured light (glows, god rays, lens flares, film leaks);
   - particles, kinetic type and a character system;
   - an old-TV archive look and comic sound words.
6. **The animatic.** A fast, half-size render the reviewer checks for the hook, the pacing and the clarity.
7. **The checks.** Contact sheets plus automatic checks:
   - text in the platform safe zones, big enough and not overlapping;
   - still stretches, and shots whose background sits still;
   - one-frame pops, and blurs that snap on or off;
   - gaps in the voice, and sound effects nobody can hear;
   - uncovered edges;
   - a clean loop seam;
   - loudness.
8. **The final.** A chunked GPU render that only re-renders the 4 s chunks that changed. The reviewer checks it
   against a 10-item checklist, and it's done when no defect is open. You get one file, for YouTube and TikTok
   alike, with captions and `youtube.md` (title, description, tags and hashtags).
9. **Tidying up.** Once a video is public, one command takes its folder from about 3 GB to 0.2 GB.

## What's here

```
make-video/   the workflow: SKILL.md is the process, step by step; references/ has the review checklist, the
              draft guide with the shape of a Short, the "pro look" standard, the toolkit manual, the house
              rules, and templates for your topics and your channel's numbers
videokit/     the toolkit: vk.py (the command line), kit/ (Python: voice, words, timeline, sound, captions,
              qa, render...), template/ (the Remotion project every new video starts from), assets/
```

## Setup (Windows)

The toolkit was built and tested on Windows 10 with an NVIDIA GPU. It falls back to the CPU without one.

1. **Install the programs:**
   - an AI coding assistant that can read files and run commands;
   - Node.js 18+;
   - Python 3.11;
   - [ffmpeg](https://ffmpeg.org/download.html), on your PATH.
2. **Clone this repo** wherever your videos should live. New projects are created next to the `videokit`
   folder, so inside this repo's folder; `.gitignore` keeps them out of git.
3. **Install the Python packages:**
   `pip install -r videokit/requirements.txt`
4. **Add the two free third-party files.** They aren't in the repo because of their own licences:
   - **The font:** [Inter](https://github.com/rsms/inter/releases) (the variable TTF), saved as
     `videokit/template/public/fonts/Inter.ttf`.
   - **The SoundFont** for the scores: [GeneralUser GS](https://schristiancollins.com/generaluser.php),
     saved as `videokit/assets/GeneralUser-GS.sf2`.
5. **Set your Gemini key:** a `GEMINI_API_KEY` environment variable, from
   [Google AI Studio](https://aistudio.google.com/apikey). Voice lines cost a few cents each; generated
   pictures cost more and are only made when you say yes.
6. **Tell it where the toolkit is.** The docs write its location as `<videokit>`. You can replace that with the
   full path of your `videokit` folder; if you don't, your assistant asks you once.
7. **Optional, character sprites:** put them in `videokit/sprites/<name>/` (see `videokit/sprites/README.md`).
   Without them, characters can be drawn in code or made from emoji.

## Use

Open this folder in your assistant and ask for a video, for example: *"Follow make-video/SKILL.md and make a
Short about why the sky is blue."* It asks the brief questions, writes the draft for your approval, and then
works through the stages.

You can also run the toolkit yourself; the top of `videokit/vk.py` explains every command (`new`, `characters`,
`voice`, `words`, `build`, `stills`, `qa`, `animatic`, `render`, `final`, `report`, `gpu`, `tidy`, `install`).
For example: `python -X utf8 videokit/vk.py new my-video --title "My video" --format short`.

`tidy <folder> --yes` deletes files for good, so run it without `--yes` first to see what would go. It only
touches videos you've listed as posted; `make-video/references/toolkit.md` says exactly what goes and what stays.

## Licences

- **This repo:** MIT (see `LICENSE`).
- **Remotion**, which renders the videos and is installed by npm in each project, has its own licence. It's
  free for individuals and for companies of up to 3 people; larger companies need a company licence. See
  [remotion.dev/license](https://www.remotion.dev/license).
- **Inter** (SIL Open Font License) and **GeneralUser GS** (its own free licence) are downloaded separately,
  under their own terms.
- **Gemini:** voices and pictures made with it are subject to Google's terms. The platforms ask about AI-made
  content when you upload; the upload sheet reminds you to answer.
