"""Check the reading edition, local links and illustrated cards after a build."""
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'


class Page(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.ids, self.links, self.cards = [], [], []
        self.current_card = None
        self.article = False
        self.paragraph = None
        self.paragraphs = []
        self.body_links = []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get('class', '').split()
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        for key in ['href', 'src']:
            if key in attrs:
                self.links.append(attrs[key])
        if tag == 'article':
            self.article = 'article' in classes
            if 'card' in classes:
                self.current_card = {'sprite': None, 'image': None}
        if self.current_card is not None and 'sprite' in classes:
            self.current_card['sprite'] = (attrs.get('data-sprite'), attrs.get('data-theme'), attrs.get('style'))
        if self.current_card is not None and self.current_card['sprite'] and tag == 'img':
            self.current_card['image'] = attrs.get('src')
        if self.article and tag == 'p' and 'source-credit' not in classes:
            self.paragraph = []
        if self.paragraph is not None and tag == 'a':
            self.body_links.append(attrs['href'])

    def handle_data(self, data):
        if self.paragraph is not None:
            self.paragraph.append(data)

    def handle_endtag(self, tag):
        if tag == 'p' and self.paragraph is not None:
            self.paragraphs.append(''.join(self.paragraph))
            self.paragraph = None
        if tag == 'article':
            self.article = False
            if self.current_card is not None:
                self.cards.append(self.current_card)
                self.current_card = None


def clean(text):
    return text.replace('\u2014', ', ').replace('\u2013', '-').replace('ready SET Co-op', 'Ready SET Co-op')


pages = {}
for path in PUBLIC.glob('*.html'):
    markup = path.read_text(encoding='utf-8')
    assert '\u2014' not in markup, path.name
    assert not re.search(r'https://auraofintelligence\.github\.io/strange-but-true(?:/|["?#])', markup), path.name
    assert 'brand-name' not in markup, path.name
    pages[path.name] = Page(markup)
for name, page in pages.items():
    assert len(page.ids) == len(set(page.ids)), f'Duplicate IDs: {name}'
    assert all(c['image'] for c in page.cards), f'Card missing a sprite: {name}'
    illustrations = {(c['image'], c['sprite']) for c in page.cards}
    assert len(illustrations) == len(page.cards), f'Repeated card illustration: {name}'
    for link in page.links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        target = unquote(url.path) or name
        assert (PUBLIC / target).is_file(), f'Missing file: {name} -> {target}'
        if url.fragment and target in pages:
            assert unquote(url.fragment) in pages[target].ids, f'Missing fragment: {name} -> {link}'
chapters = json.loads((ROOT / 'chapters.json').read_text(encoding='utf-8'))
for c in chapters:
    page = pages[c['filename']]
    assert page.paragraphs == [clean(p['text']) for p in c['paragraphs']], f'Changed text: {c["filename"]}'
    expected_links = [html.unescape(u) for p in c['paragraphs'] for u in re.findall(r'href="([^"]+)"', p['html'])]
    assert page.body_links == expected_links, f'Changed links: {c["filename"]}'
assert len(list(PUBLIC.glob('chapter-*.html'))) == sum(c['number'] > 0 for c in chapters)
assert all('journey-nav' in (PUBLIC/c['filename']).read_text(encoding='utf-8') for c in chapters)
print(f'Passed: {len(pages)} pages, {len(chapters)} reading sections, '
      f'{sum(len(c["paragraphs"]) for c in chapters)} manuscript paragraphs, '
      f'{sum(len(pages[c["filename"]].body_links) for c in chapters)} source links, '
      f'{sum(len(p.cards) for p in pages.values())} illustrated cards.')
