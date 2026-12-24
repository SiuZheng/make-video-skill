"""Tidying up after a video is posted: deletes what can be made again, so a finished Short keeps about 0.2 GB
instead of 3. Only with the user's yes: what it deletes is gone for good.

Goes, for good: node_modules, and in out/ the render's leftovers (GONE), the review's pictures and clips, and every
loose video (older cuts, animatics, test renders, the copies of the finished cuts).
Stays: the finished videos, script, plan, src, scripts, art, public (with the voice recordings, which cost money),
captions, youtube.md, the texts in out/review, and every other folder in out/ (prep, takes, backups).

published-videos.md is a table you keep beside the videokit folder, with a row for every posted video:
`| 1 | The title | what it's about |`. A video that isn't in it is refused, and so is one whose finished files don't
open. One project always keeps its node_modules: `vk.py new` copies the render browser from there.
"""
import filecmp
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from . import config

GONE = ('chunks', 'stills', 'qa', 'stems', '.bundles')  # folders in out/ that a render, a check or a build makes again
TEXT = {'.md', '.txt', '.json', '.py', '.srt', '.ts', '.tsx', '.mjs', '.cjs', '.log', '.csv'}  # kept in out/review
FULL = re.compile(r'(Main|Short-[^@_]+)\.mp4')  # a full render in out/: a copy of a finished video, or newer than it
GB = 2 ** 30


def _key(title):
    return re.sub(r'[\W_]+', '', title.lower())


def posted():
    """The titles in published-videos.md (scheduled ones too), without spaces and punctuation."""
    table = config.SIDE / 'published-videos.md'
    if not table.exists():
        sys.exit(f"nothing deleted: there is no {table} yet. Make it, with a row for every video you've posted:\n| 1 | The title | what it's about |")
    return {_key(t) for t in re.findall(r'^\| *\d+ *\| *(.+?) *\|', table.read_text(encoding='utf-8'), re.M)}


def _link(p):
    return bool(getattr(os.lstat(p), 'st_file_attributes', 0) & 0x400) or p.is_symlink()  # a junction counts too


def _long(p):
    """The path in the form that may be longer than 260 characters on Windows (node_modules goes deep)."""
    return '\\\\?\\' + str(p) if sys.platform == 'win32' else str(p)


def _files(folder):
    """Every file in a folder, never through a link to somewhere else."""
    for d, dirs, files in os.walk(_long(folder)):
        dirs[:] = [x for x in dirs if not _link(Path(d, x))]
        yield from (Path(d, f) for f in files)


def _size(p):
    return sum(os.lstat(f).st_size for f in _files(p)) if p.is_dir() else p.stat().st_size


def _opens(video):
    r = subprocess.run([config.FFPROBE, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width:format=duration',
                        '-of', 'csv=p=0', str(video)], capture_output=True, text=True)
    return r.returncode == 0 and not r.stderr.strip() and len(r.stdout.split()) == 2


def find(proj):
    """What can go: [paths], and what stays though it's in out/: [(path, why)]."""
    go, stay, out, done = [], [], proj / 'out', list(proj.glob('*.mp4'))
    if (proj / 'node_modules').is_dir():
        go.append(proj / 'node_modules')
    for p in sorted(out.iterdir()) if out.is_dir() else []:
        if p.is_dir() and p.name in GONE:
            go.append(p)
        elif p.is_dir() and p.name == 'review' and not _link(p):
            go += [p / f.relative_to(_long(p)) for f in _files(p) if f.suffix.lower() not in TEXT and not _link(f)]
        elif p.is_dir():
            stay.append((p, 'not a folder a render makes'))
        elif FULL.fullmatch(p.name) and not any(filecmp.cmp(p, f, shallow=False) for f in done):
            stay.append((p, 'differs from the finished video'))
        elif p.suffix.lower() == '.mp4':
            go.append(p)
    stay += [(p, 'a link to somewhere else') for p in go if _link(p)]
    return [p for p in go if not _link(p)], stay


def problem(proj, listed):
    """Why this folder may not be tidied, or None."""
    if proj.parent != config.SIDE or not (proj / 'video.json').is_file():
        return f'not a video project in {config.SIDE}'
    title = config.settings(proj).get('title', '')
    if _key(title) not in listed:
        return f'"{title}" is not in published-videos.md, so it may not be posted'
    done = list(proj.glob('*.mp4'))
    if not any(_key(f.stem) == _key(title) for f in done):
        return 'its finished video is not in the project folder'
    broken = [f.name for f in done if not _opens(f)]
    return f'does not open: {", ".join(broken)}' if broken else None


def _keeper(projects):
    """The project that has to keep its node_modules, because no other one would have the render browser left."""
    have = [p.parents[2] for p in config.SIDE.glob('*/node_modules/.remotion/chrome-headless-shell')]
    if not have or any(p not in projects for p in have):
        return None
    return max(have, key=lambda p: (p / 'node_modules').stat().st_mtime)


def _delete(p):
    def writable(again, path, _):
        os.chmod(path, stat.S_IWRITE)  # Windows won't delete a read-only file
        again(path)
    if p.is_dir():
        shutil.rmtree(_long(p), **{'onexc' if sys.version_info >= (3, 12) else 'onerror': writable})
    else:
        p.unlink()


def run(names, yes=False):
    """No names: every project and what could go. Names: what goes in each; with yes=True it's deleted for good."""
    listed = posted()
    if not names:
        if yes:
            sys.exit('name the folders to tidy:  vk.py tidy <folder> [<folder> ...] --yes')
        for f in sorted(config.SIDE.glob('*/video.json')):
            why = problem(f.parent, listed)
            size = sum(map(_size, find(f.parent)[0]))
            print(f'{size / GB:6.2f} GB  {f.parent.name:16} ' + (f'stays: {why}' if why else 'posted' if size > 0.01 * GB else 'posted, already tidy'))
        print('nothing deleted. To tidy one that is public:  vk.py tidy <folder> --yes')
        return
    projects, refused = [], 0
    for name in dict.fromkeys(names):
        proj = (config.SIDE / name).resolve()
        why = problem(proj, listed)
        if why:
            print(f'{name}: left alone, {why}')
            refused += 1
        else:
            projects.append(proj)
    keeper = _keeper(projects)
    for proj in projects:
        go, stay = find(proj)
        if proj == keeper:
            go = [p for p in go if p.name != 'node_modules']
            stay.insert(0, (proj / 'node_modules', 'the last one with the render browser, which the next video needs'))
        sizes = {p: _size(p) for p in go}
        groups = {}
        for p, size in sizes.items():
            rel = p.relative_to(proj).parts
            key = 'older cuts and test renders' if len(rel) == 2 and rel[0] == 'out' and p.is_file() else '/'.join(rel[:2])
            groups[key] = groups.get(key, 0) + size
        print(f'{proj.name}: {sum(sizes.values()) / GB:.2f} GB ' + ('to delete' if yes else 'can go'))
        for key, size in sorted(groups.items(), key=lambda g: -g[1]):
            print(f'    {size / GB:.2f} GB  {key}')
        for p, why in stay:
            print(f'    stays: {p.relative_to(proj).as_posix()} ({_size(p) / GB:.2f} GB, {why})')
        if not yes:
            continue
        before = {f: (f.stat().st_size, f.stat().st_mtime) for f in proj.glob('*.mp4')}
        for p in go:
            _delete(p)
        after = {f: (f.stat().st_size, f.stat().st_mtime) for f in proj.glob('*.mp4')}
        assert after == before and all(map(_opens, after)), f'the finished videos in {proj} changed'
        print(f'    deleted; {_size(proj) / GB:.2f} GB left, and {len(after)} finished videos still open')
    if projects:
        print(f'free on this drive: {shutil.disk_usage(config.SIDE).free / GB:.1f} GB' if yes else 'nothing deleted. Add --yes to delete these for good')
    if refused:
        sys.exit(1)
