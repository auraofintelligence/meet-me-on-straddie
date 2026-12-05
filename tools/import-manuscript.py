"""Import the supplied narration DOCX without losing text or hyperlink targets.

Usage: python tools/import-manuscript.py path/to/manuscript.docx
The source document is read only. No Office installation or dependencies needed.
"""
import argparse
import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def website_url(url):
    return re.sub(r'^https://auraofintelligence\.github\.io/strange-but-true(?=/|$|[?#])',
                  'https://strangebuttrue.xyz', url)


def extract(source):
    with zipfile.ZipFile(source) as archive:
        document = ET.fromstring(archive.read('word/document.xml'))
        relationships = ET.fromstring(archive.read('word/_rels/document.xml.rels'))
    rels = {r.get('Id'): r.get('Target') for r in relationships}
    body = document.find(W + 'body')
    if any(c.tag not in (W + 'p', W + 'sectPr') for c in body):
        raise ValueError('Review tables or other body content before importing.')
    for tag in ['ins', 'del', 'drawing', 'fldSimple', 'instrText', 'footnoteReference', 'endnoteReference', 'numPr']:
        if document.find('.//' + W + tag) is not None:
            raise ValueError('Review unsupported document content: ' + tag)
    paragraphs = body.findall(W + 'p')
    # Word bookmarks become links to the corresponding reading page.
    bookmarks = {}
    for p in paragraphs:
        text = ''.join(p.itertext())
        match = re.match(r'Chapter (\d+)\. ', text)
        for bookmark in p.findall(W + 'bookmarkStart'):
            if not match:
                raise ValueError('Review bookmark outside a chapter heading.')
            bookmarks[bookmark.get(W + 'name')] = f'chapter-{int(match[1]):02d}.html'

    def inline(element):
        pieces = []
        for child in element:
            tag = child.tag.removeprefix(W)
            if tag == 't':
                pieces.append(html.escape(child.text or '', quote=True))
            elif tag == 'r':
                pieces.append(inline(child))
            elif tag == 'hyperlink':
                anchor = child.get(W + 'anchor')
                url = bookmarks[anchor] if anchor else website_url(rels[child.get(R + 'id')])
                if not (url.startswith('https://') or url.startswith('chapter-')):
                    raise ValueError('Review unsupported hyperlink: ' + url)
                pieces.append('<a href="' + html.escape(url, quote=True) + '">' + inline(child) + '</a>')
            elif tag not in ('pPr', 'rPr', 'bookmarkStart', 'bookmarkEnd'):
                raise ValueError('Review unsupported inline content: ' + tag)
        return ''.join(pieces)

    book = dict(title='', subtitle='', audience='', metadata=[], listening_note=[],
                introduction={}, prologue={}, parts=[], chapters=[])
    target = book['metadata']
    nonempty = []
    part = None
    for p in paragraphs:
        text = ''.join(p.itertext()).strip()
        if not text:
            continue
        nonempty.append(text)
        style_node = p.find('./' + W + 'pPr/' + W + 'pStyle')
        style = style_node.get(W + 'val') if style_node is not None else ''
        if style == 'Title':
            book['title'] = text
        elif style == 'Subtitle':
            book['subtitle'] = text
        elif text == 'LISTENING NOTE':
            target = book['listening_note']
        elif text.startswith(('INTRODUCTION. ', 'PROLOGUE. ')):
            key, title = text.split('. ', 1)
            key = key.lower()
            book[key] = dict(title=title.capitalize(), slug=key, paragraphs=[])
            target = book[key]['paragraphs']
        elif style == 'Heading1' and text.startswith('PART '):
            part = dict(title=text, slug=slug(text), chapters=[])
            book['parts'].append(part)
            target = None
        elif style == 'Heading2' and re.match(r'Chapter \d+\. ', text):
            number, title = re.match(r'Chapter (\d+)\. (.+)', text).groups()
            number = int(number)
            if part is None or number != len(book['chapters']) + 1:
                raise ValueError('Chapters must be sequential within parts.')
            chapter = dict(number=number, title=title, slug=f'{number:02d}-{slug(title)}',
                           part=part['title'], part_slug=part['slug'], paragraphs=[])
            book['chapters'].append(chapter)
            part['chapters'].append(number)
            target = chapter['paragraphs']
        elif style.startswith('Heading'):
            raise ValueError('Review unrecognised heading: ' + text)
        elif not book['audience'] and target is book['metadata']:
            book['audience'] = text
        else:
            if target is None:
                raise ValueError('Review text between part and chapter headings.')
            target.append(dict(text=text, html=inline(p).strip()))
    assert book['title'] and book['chapters'] and book['introduction'] and book['prologue']
    book.update(word_count=sum(len(t.split()) for t in nonempty), paragraph_count=len(nonempty),
                source_filename=source.name, source_date='December 2026',
                source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
    reading = []
    for key, number in [('introduction', 0), ('prologue', -1)]:
        reading.append(dict(book[key], number=number, filename=key + '.html',
                            part='Begin here', part_number='begin'))
    for chapter in book['chapters']:
        part_number = next(i for i, p in enumerate(book['parts'], 1) if chapter['number'] in p['chapters'])
        reading.append(dict(chapter, part_number=str(part_number), filename=f"chapter-{chapter['number']:02d}.html"))
    return book, reading


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    book, reading = extract(args.source)
    for filename, data in [('manuscript.json', book), ('chapters.json', reading)]:
        (ROOT / filename).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Imported {len(book['chapters'])} chapters in {len(book['parts'])} parts; {book['paragraph_count']} non-empty paragraphs.")
