# -*- coding: utf-8 -*-
"""Plain-text input: one or more songs written as text.

    題名:私たちのこの口は          (also: タイトル: / Title:)
    (blank line = verse break)
    私《わたし》たちのこの口《くち》は...   furigana optional, in brackets right after the kanji: 漢字《かな》 （） () 「」 [] ［］ 【】 〈〉

Several songs can follow each other; each starts with its own 題名: line."""
import re
from .lib import *
from . import extract as E

TITLE_RE = re.compile(u'^\\s*(?:題名|タイトル|title)\\s*[:\uff1a]\\s*(.+?)\\s*$', re.I)
RUBY_RE = re.compile(u'([\u4e00-\u9fff\u3005]+)\u300a([^\u300b]+)\u300b')

def parse_line(s):
    items = []; pos = 0
    for m in RUBY_RE.finditer(s):
        if m.start() > pos: items.append(('t', s[pos:m.start()]))
        items.append(('r', m.group(1), m.group(2).replace(' ', ''))); pos = m.end()
    if pos < len(s): items.append(('t', s[pos:]))
    items, _ = paren_to_ruby(merge_text(items))
    return items

def text_to_songs(text, max_em=None, title=None, first_line_title=True):
    """title: if given, the whole text is the lyrics of that one song (no 題名: line needed).
    Otherwise songs start at 題名: lines; with first_line_title the first line is used when there is none."""
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    chunks = []; cur = None
    if title and title.strip():
        chunks = [{'title': title.strip(), 'lines': text.split('\n')}]
    else:
        for ln in text.split('\n'):
            m = TITLE_RE.match(ln)
            if m: cur = {'title': m.group(1), 'lines': []}; chunks.append(cur)
            elif cur is None:
                if ln.strip() and first_line_title: cur = {'title': ln.strip(), 'lines': []}; chunks.append(cur)
            else: cur['lines'].append(ln)
        if not chunks and text.strip() and not first_line_title:
            raise ValueError(u'Enter a song title (or start the text with a 題名: line).')
    songs = []
    for c in chunks:
        raw = [parse_line(l.strip()) if l.strip() else None for l in c['lines']]
        lines, notes, v = E.process_block({'src': 0, 'raw': raw, 'notes': []}, max_em)
        if not [l for l in lines if l]: E.warn(u'No lyrics found under the title "%s".' % c['title'])
        songs.append({'section': c['title'], 'src': [0], 'blocks': [{'src': 0, 'lines': lines, 'notes': notes}],
                      'title_lines': [c['title']], 'bracket': None, 'title_found': True, 'title_slide_src': None, 'lyric_src': [0], 'notes': []})
    if not songs: E.warn('The text file is empty.')
    return songs
