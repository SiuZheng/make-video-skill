"""Art for the animation: characters' poses and prop pictures, copied into public/art with their sizes
written to src/art/ for the code.

Characters live in sprite folders with a manifest.json (canvas width/height, the feet `baseline` and
`centerX`, and what each pose is) in videokit/sprites/<name>/ - see sprites/README.md. Make new ones with
an image model of your choice (e.g. Gemini Nano Banana), which costs money: only with the user's yes.
"""
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import config


def characters_available():
    """{name: {pose: description}} for every character sprite folder there is."""
    out = {}
    for m in config.SPRITES.glob('*/manifest.json'):
        data = json.loads(m.read_text(encoding='utf-8'))
        if data.get('poses') and 'width' in data:
            out[m.parent.name] = data['poses']
    return out


def overview(out=None, cols=9, rows=5, tile=220):
    """Every drawing in videokit/sprites on labelled contact sheets -> videokit/out/drawings/drawings_N.png: each sprite
    folder starts a row, with the folder and the drawing's name under each. Only the finished poses (the manifests'): no raw
    sheets or previews, and no backup folders (a dot in the name: mascot.old)."""
    out = Path(out or config.KIT / 'out' / 'drawings')
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('drawings_*.png'):
        old.unlink()
    lines = []  # each row of a page: [(folder, drawing), ...]
    for name, poses in sorted(characters_available().items()):
        have = [p for p in poses if (config.SPRITES / name / f'{p}.png').exists()]
        if '.' not in name:
            lines += [[(name, p) for p in have[k:k + cols]] for k in range(0, len(have), cols)]
    font = ImageFont.load_default(size=17)
    pages = []
    for k in range(0, len(lines), rows):
        part = lines[k:k + rows]
        page = Image.new('RGB', (cols * tile, len(part) * (tile + 50)), (206, 212, 220))
        draw = ImageDraw.Draw(page)
        for r, line in enumerate(part):
            for c, (name, pose) in enumerate(line):
                im = Image.open(config.SPRITES / name / f'{pose}.png').convert('RGBA')
                im = im.crop(im.getchannel('A').getbbox())
                im.thumbnail((tile - 12, tile - 8), Image.LANCZOS)
                x, y = c * tile, r * (tile + 50)
                page.paste(im, (x + (tile - im.width) // 2, y + 4 + tile - 8 - im.height), im)
                for j, text in enumerate((name, pose)):
                    draw.text((x + tile / 2, y + tile + 2 + 20 * j), text, fill=(20, 24, 36), font=font, anchor='ma')
        pages.append(out / f'drawings_{len(pages) + 1}.png')
        page.save(pages[-1])
    print(f'{sum(map(len, lines))} drawings from {len({ln[0][0] for ln in lines})} folders on {len(pages)} pages:')
    print('\n'.join(map(str, pages)))
    return pages


def sync(proj, characters=None, prop_dirs=()):
    """characters: {name: [poses]} (or a sprite folder path instead of a name) -> public/art/<name>/,
    src/art/characters.json. prop_dirs: folders of prop PNGs -> public/art/props/, src/art/props.json."""
    proj = Path(proj)
    art = proj / 'public' / 'art'
    meta = proj / 'src' / 'art'
    meta.mkdir(parents=True, exist_ok=True)
    chars = {}
    for name, poses in (characters or {}).items():
        src = Path(name) if Path(name).is_dir() else config.SPRITES / name
        key = src.name
        m = json.loads((src / 'manifest.json').read_text(encoding='utf-8'))
        (art / key).mkdir(parents=True, exist_ok=True)
        for p in poses:
            shutil.copy2(src / f'{p}.png', art / key / f'{p}.png')
        chars[key] = {'width': m['width'], 'height': m['height'], 'baseline': m['baseline'], 'centerX': m['centerX'], 'poses': list(poses)}
    (meta / 'characters.json').write_text(json.dumps(chars, indent=1), encoding='utf-8')
    props = {}
    for d in prop_dirs:
        d = Path(d)
        (art / 'props').mkdir(parents=True, exist_ok=True)
        for png in d.glob('*.png'):
            if png.name.startswith(('sheet_', 'preview')):
                continue
            shutil.copy2(png, art / 'props' / png.name)
            props[png.stem] = list(Image.open(png).size)
    (meta / 'props.json').write_text(json.dumps(props, indent=1), encoding='utf-8')
    return chars, props
