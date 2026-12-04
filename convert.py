#!/usr/bin/env python3
"""Convert upstream CHINA-IPTV text lists to Extended M3U."""
import argparse
import re
import shutil
from pathlib import Path
from urllib.parse import quote

SOURCE = 'https://github.com/xisohi/CHINA-IPTV'
LOGO = 'https://chinaiptv.pages.dev/logo/'
ROOTS = ('Unicast', 'Multicast', 'TV')
SCHEME = re.compile(r'^(?:https?|rtp|rtsp|udp|rtmp|rtmps|srt|mms|mmsh|mmst)://\S', re.I)


def parse(text):
    group = '未分类'
    for raw in text.splitlines():
        line = raw.strip().lstrip('\ufeff')
        if not line or line.startswith(('#', '【来源】')):
            continue
        name, sep, url = line.partition(',')
        name, url = name.strip(), url.strip()
        if not sep or not name:
            continue
        if url.lower() == '#genre#':
            group = name
        elif SCHEME.match(url):
            yield group, name, url


def read_text(path):
    data = path.read_bytes()
    for encoding in ('utf-8-sig', 'gb18030'):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            pass
    raise ValueError(f'Unsupported text encoding: {path}')


def attr(s):
    return s.replace('"', '＂').replace('\r', ' ').replace('\n', ' ')


def write_m3u(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ['#EXTM3U', f'# Source: {SOURCE}']
    seen = set()
    for group, name, url in rows:
        key = (name, url)
        if key in seen:
            continue
        seen.add(key)
        logo = LOGO + quote(name, safe='') + '.png'
        lines += [f'#EXTINF:-1 tvg-name="{attr(name)}" tvg-logo="{logo}" group-title="{attr(group)}",{name}', url]
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return len(seen)


def convert(source, dest):
    if not all((source / name).is_dir() for name in ROOTS):
        raise SystemExit('Upstream directory structure changed; refusing to publish.')
    # The staging directory must not overlap the checkout.
    source, dest = source.resolve(), dest.resolve()
    if source == dest or source in dest.parents or dest in source.parents:
        raise SystemExit('Source and destination must be separate directories.')
    if dest.exists():
        raise SystemExit('Destination must be new or absent.')
    dest.mkdir(parents=True)
    index = ['# 自动转换播放列表', '', f'上游：{SOURCE}', '', '| 文件 | 频道条目 |', '|---|---:|']
    total = 0
    for root in ROOTS:
        combined = []
        for path in sorted((source / root).rglob('*.txt')):
            rel = path.relative_to(source)
            rows = list(parse(read_text(path)))
            output = rel.with_suffix('.m3u')
            n = write_m3u(dest / output, rows)
            total += n
            index.append(f'| [{output.as_posix()}]({quote(output.as_posix(), safe="/")}) | {n} |')
            prefix = '/'.join(rel.with_suffix('').parts[1:])
            combined.extend((f'{prefix} / {group}', name, url) for group, name, url in rows)
        n = write_m3u(dest / f'{root}.m3u', combined)
        index.append(f'| [{root}.m3u]({root}.m3u) | {n} |')
    if not total:
        raise SystemExit('No playable-format URLs found; refusing to publish.')
    if (source / 'e.xml').is_file():
        shutil.copyfile(source / 'e.xml', dest / 'e.xml')
    (dest / 'README.md').write_text('\n'.join(index) + '\n', encoding='utf-8')
    print(f'Converted {total} source entries (including entries repeated across files).')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('source', type=Path)
    p.add_argument('destination', type=Path)
    args = p.parse_args()
    convert(args.source, args.destination)
