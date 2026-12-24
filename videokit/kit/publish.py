"""The upload sheet: youtube.md with the title, the description to paste, tags and the notes that go with an
upload.

A Short's description is one paragraph. The notes on the numbers, the sources and the credit line sit below it in
youtube.md, for reference or to add. A long video's description carries them all, and its chapters. The notes also
remind whoever uploads it to answer the apps' questions about AI-made content.

Chapters come from the sections, in film time; YouTube shows them when the first is 0:00, there are at least
three, and each is at least 10 seconds long. A Short (short=True) gets no chapters or thumbnail, and its own
captions are burned in. `subtitles` lists caption files to upload as extra languages (from
kit.captions.write_pieces). extra_notes are for whoever uploads it. The same tags also go out as one line of
TikTok hashtags (#whyweblink #eyes ...), without YouTube's own ones.
"""
import re
from pathlib import Path


def stamp(t):
    t = int(t)
    return f'{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}' if t >= 3600 else f'{t // 60}:{t % 60:02d}'


def chapters(sections, speed=1.0, names=None, lead=0.8):
    """[(film seconds, name)] from the sections (start a little before each so the cut is in view)."""
    names = names or {}
    out = []
    for s in sections:
        t = 0 if not out else max(0.0, s['start'] / speed - lead)
        if out and t - out[-1][0] < 10:  # too close to the last one for YouTube
            continue
        out.append((t, names.get(s['n'], s['title'])))
    return out


YOUTUBE_ONLY = {'shorts', 'youtubeshorts', 'ytshorts'}


def hashtags(tags):
    """'why we blink', 'eyes' -> '#whyweblink #eyes': spaces and punctuation go, repeats and YouTube's own tags too."""
    out = []
    for t in tags:
        h = re.sub(r'[^\w]', '', t.lower())
        if h and h not in YOUTUBE_ONLY and h not in out:
            out.append(h)
    return ' '.join('#' + h for h in out)


# How a caption file in another language goes up in YouTube Studio.
LANGUAGE_STEPS = ('Studio → the video → Languages. If it asks for the video\'s language, pick it and untick "Make '
                  'this the default for my channel". Then Add language → {lang} → Subtitles: Add → Upload file → With '
                  'timing → `{file}` → Publish.')


def youtube_md(path, *, title, description, chapter_list=(), notes_on_facts=(), sources=(), tags=(), ai_voice=True,
               ai_art=False, length=None, extra_notes=(), short=False, subtitles=()):
    """ai_voice / ai_art: the narrator is an AI voice, some pictures were made with Gemini (credited).
    subtitles: [(language, file name)] to upload beside the video, e.g. [('Spanish', 'captions_es.srt')]."""
    name = re.sub(r'[\\/:*?"<>|]', '', title).strip()  # the file's name, as kit.render.final saves it
    files = [f'- Video: `{name}.mp4`' + (f' ({length})' if length else '')]
    if short:
        files += ['- The captions are burned into the picture, so a Short uploads no file for them.']
    else:
        files += ['- Thumbnail: `thumbnail.jpg` (1280×720)', '- Subtitles: `captions.srt` (Subtitles → English → Upload file → With timing)']
    files += [f'- {lang} subtitles: `{f}` (the notes say how)' for lang, f in subtitles]
    parts = [f'# YouTube upload: {title}', '', 'Files:', *files, '', '## Title', '', title, '',
             ('## Description (one paragraph)' if short else '## Description'), '', description.strip(), '']
    credit = (('Narration: AI voice (Google Gemini text-to-speech). ' if ai_voice else '')
              + ('Some of the artwork: AI-generated (Google Gemini). ' if ai_art else '') + 'Animation, music and sound effects: original.')
    if not short:
        if chapter_list:
            parts += [f'{stamp(t)} {name}' for t, name in chapter_list] + ['']
        if notes_on_facts:
            parts += ['A few notes on the numbers:'] + [f'• {n}' for n in notes_on_facts] + ['']
        if sources:
            parts += ['Sources: ' + ', '.join(sources) + '.', '']
        parts += [credit, '']
    parts += ['## Tags', '', ', '.join(tags), '']
    if tags:
        parts += ['## TikTok hashtags', '', hashtags(tags), '']
    made = ' and '.join(what for what, on in (('the narrator is an AI voice', ai_voice), ('some pictures are AI-generated', ai_art)) if on)
    parts += ['## Notes', '',
              '- AI questions: YouTube asks about altered or synthetic content that looks realistic, and TikTok has an AI-generated '
              'content switch. Read what each one asks, and answer for this video' + (f' ({made}).' if made else '.'),
              '- Upload it like any video: vertical and under 3 minutes, it becomes a Short by itself.' if short
              else '- Chapters only show if the first is 0:00 and there are at least three.']
    parts += [f'- {lang} subtitles: ' + LANGUAGE_STEPS.format(lang=lang, file=f) for lang, f in subtitles]
    parts += [f'- {n}' for n in extra_notes]
    if short:
        parts += ['', '## For reference (add any of it to the description)', '']
        if notes_on_facts:
            parts += ['A few notes on the numbers:'] + [f'- {n}' for n in notes_on_facts] + ['']
        if sources:
            parts += ['Sources:'] + [f'- {s}' for s in sources] + ['']
        parts += [credit]
    Path(path).write_text('\n'.join(parts) + '\n', encoding='utf-8')
