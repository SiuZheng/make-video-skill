# The standing rules

They come from lessons learned on earlier videos; keep to them on every video unless the user says
otherwise.

- **Draft first.** No voice recording, image generation or animation until the user has approved plan.md
  (the story and every scene's transitions, animation, lighting, sound and quality), because rework after
  a render is slow.
- **Sketch the story first, in code.** A storyboard of rough code-drawn panels, one per beat with its
  line, goes to the user with the draft. No generated pictures or downloads for it. Nothing is recorded or
  built until they approve it (draft.md, "The sketch").
- **What it says has to flow.** No line may suddenly say something weird or meaningless: every line of
  every video goes through the flow check, and the reviewer reads the script for it (draft.md, "The flow
  check"). It covers nonsense films as well.
- **The reviewer agent answers the questions along the way,** and the user gets the video once no defect is
  open. One reviewer per video reviews the draft and its sketch, the style frames, the animatic and the final, and picks the
  title.
  - It checks for defects by the fixed checklist in review.md, and it doesn't score.
  - Deliver after at most one check of the fixes, and say what's still open.
  - The brief, the draft, a new voice (by ear), anything that costs money and anything public stay with the
    user.
- **Shorts run about 30 s at most:** at most 32 s and 75 words, one idea, and the answer at the end (draft.md,
  "The shape of a Short").
- **One video file.** `vk.py final` makes one 1080p file, and the same file goes on YouTube and TikTok. Don't
  make a separate TikTok cut.
- **Ask, don't assume,** in the brief: short or long, narration and voice, the look, how the characters and
  the other assets are made, the music.
- **Ask how every asset is made** - characters and all other assets (props, icons, backgrounds): drawn in
  code, emoji, or generated with a tool such as Gemini. Ask it in every brief, and the draft lists each asset
  with its source.
- **Generated pictures cost money** - only when the user said yes to generating them. Voice lines are expected
  once narration is approved (cents each; reuse cached lines).
- **Never print or paste the Gemini API key**, or write it to a file. It's in GEMINI_API_KEY (on Windows,
  also read from the registry).
- **"Just asking" means answer in words.** Questions about ideas, YouTube, money, or "how would you do X"
  get an answer, not a build. Build when they say go.
- **Songs:** never download songs from YouTube; the user supplies audio and lyrics. Never put another
  artist's lyrics on screen. For a Short with someone else's song, deliver the SFX-only cut; they add the
  song with YouTube's "Add sound".
- **1080p only:** deliver the 1920×1080 (or 1080×1920) file. No 720p "phone preview" copies.
- **Keep the old versions until it's posted:** `vk.py final` moves the previous file to out/<name>-vN.mp4.
- **Tidy up once it's posted, with a yes.** `vk.py tidy <folder> --yes` permanently deletes what can be made
  again (node_modules, the render's leftovers) and the older cuts. Say what will go and ask, unless the user
  has said to do it every time. Ask before deleting anything else: an unposted video's files, a finished
  video, another folder.
- **Every shot is alive.** A world that sits still behind the character looks plain in motion, however rich
  each frame is. Every shot gets:
  - a moving camera;
  - parallax depth;
  - a light you can see;
  - something besides the character moving.

  Build all of it from the first build, not as a fix after delivery (pro-look.md, "Make it rich").
- **The character is part of the story** - riding, standing on, pointing at, reacting to what's on screen;
  a character just floating around looks like filler.
- **Facts are checked**, sources listed in youtube.md, date-dependent facts flagged.
- **A one-paragraph description for a Short.** youtube.md has it at the top; the notes, the sources and the
  credits sit below it, for reference or to add. A long video's description carries them all.
- **The apps' AI questions are answered truthfully.** YouTube asks about altered or synthetic content that looks
  realistic, and TikTok has an AI-generated content switch. Read what each one asks at the time, and let the
  user answer for the video at hand.
- **Language:** if they ask for one language only, every on-screen word follows it.
- **Image-generation tools** are used only when the user says so.
- After finishing, leave a note of what was made and decided, so the next session knows what exists.
