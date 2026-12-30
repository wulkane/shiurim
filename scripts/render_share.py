"""Renders the picture a link to one lesson shows in a chat (WhatsApp status and messages).

Writes docs/og/l/<id>.jpg from art/template.html and points the lesson's share page (docs/l/<id>.html)
at it. Existing images are kept; pass --force to redo all, or lesson ids to redo only those.
Runs on GitHub after the bot publishes a lesson (.github/workflows/share-images.yml).
Run: python scripts/render_share.py [--force] [l1a2b3c ...]
"""
import json, re, sys

from common import ROOT, load_config
from render_art import find_browser, render

SERIES = {'emuna'}   # podcasts whose lessons get their own picture
DOCS = ROOT / 'docs'


def main():
    args = sys.argv[1:]
    force = '--force' in args
    only = {a for a in args if a.startswith('l')}
    site = load_config()['site_url'].rstrip('/') + '/'
    data = json.loads((DOCS / 'data.js').read_text(encoding='utf-8').split('=', 1)[1].strip().rstrip(';'))
    browser = find_browser()
    (DOCS / 'og' / 'l').mkdir(parents=True, exist_ok=True)
    for pod in data:
        if pod['key'] not in SERIES:
            continue
        for lesson in (l for s in pod['seasons'] for l in s['lessons']):
            lid = lesson['id']
            out = DOCS / 'og' / 'l' / f'{lid}.jpg'
            if force or lid in only or not out.exists():
                render({'kind': 'share', 'icon': pod['icon'], 'pod': pod['name'], 'big': lesson['title']}, out, 1000, browser)
                print('share image', out.name, flush=True)
            page = DOCS / 'l' / f'{lid}.html'
            if page.exists():
                old = page.read_bytes().decode('utf-8')
                new = re.sub(r'(<meta property="og:image" content=")[^"]*', rf'\g<1>{site}og/l/{lid}.jpg', old)
                if new != old:
                    page.write_bytes(new.encode('utf-8'))


if __name__ == '__main__':
    main()
