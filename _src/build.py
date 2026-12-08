#!/usr/bin/env python3
"""Build the two language versions of the site from one bilingual template.

    python3 _src/build.py

_src/page.html holds both languages: every piece of text exists twice, as an
element with lang="en" and one with lang="uk". This script writes

    index.html     English, served at https://yourash.github.io/
    uk/index.html  Ukrainian, served at https://yourash.github.io/uk/

Each output keeps only the elements of its own language and gets its own
title, description, canonical URL and switcher state. Edit _src/page.html,
never the generated files. GitHub Pages ignores the _src folder.
"""
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://yourash.github.io'
CURRENT = ' aria-current="page"'

PAGES = {
    'en': {
        'out': 'index.html',
        'url': SITE + '/',
        'locale': 'en_US',
        'title': 'Anton Yurash (Антон Юраш) - entrepreneur, engineer, researcher',
        'description': 'Anton Yurash (Антон Юраш) - Kyiv-based entrepreneur and engineer. '
                       'Founder and CEO of Momentum Squads, founder of retreefy, co-founder and CTO '
                       'of Felen.io, PhD researcher building a control system for an active trailer.',
        'og_description': 'Founder and CEO of Momentum Squads, founder of retreefy, co-founder and CTO '
                          'of Felen.io, PhD researcher in active trailer control. Kyiv, Ukraine.',
    },
    'uk': {
        'out': 'uk/index.html',
        'url': SITE + '/uk/',
        'locale': 'uk_UA',
        'title': 'Антон Юраш (Anton Yurash) - підприємець, інженер, дослідник',
        'description': 'Антон Юраш (Anton Yurash) - підприємець та інженер з Києва. '
                       'Засновник і CEO Momentum Squads, засновник retreefy, співзасновник і технічний '
                       'директор Felen.io, аспірант, який розробляє систему керування активним причепом.',
        'og_description': 'Засновник і CEO Momentum Squads, засновник retreefy, співзасновник і CTO '
                          'Felen.io, аспірант: система керування активним причепом. Київ, Україна.',
    },
}

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
        'meta', 'source', 'track', 'wbr'}


class LangFilter(HTMLParser):
    """Copies the document verbatim, dropping every element in the other language."""

    def __init__(self, keep):
        super().__init__(convert_charrefs=False)
        self.keep = keep
        self.out = []
        self.skip = 0  # depth inside a dropped element

    def _foreign(self, tag, attrs):
        lang = dict(attrs).get('lang')
        return tag != 'html' and lang is not None and lang != self.keep

    def handle_starttag(self, tag, attrs):
        if self.skip:
            if tag not in VOID:
                self.skip += 1
            return
        if self._foreign(tag, attrs):
            if tag not in VOID:
                self.skip = 1
            return
        self.out.append(self.get_starttag_text())

    def handle_startendtag(self, tag, attrs):
        if self.skip or self._foreign(tag, attrs):
            return
        self.out.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        if self.skip:
            if tag not in VOID:
                self.skip -= 1
            return
        self.out.append('</%s>' % tag)

    def _text(self, text):
        if not self.skip:
            self.out.append(text)

    def handle_data(self, data): self._text(data)
    def handle_entityref(self, name): self._text('&%s;' % name)
    def handle_charref(self, name): self._text('&#%s;' % name)
    def handle_comment(self, data): self._text('<!--%s-->' % data)
    def handle_decl(self, decl): self._text('<!%s>' % decl)
    def handle_pi(self, data): self._text('<?%s>' % data)


def build():
    template = (ROOT / '_src' / 'page.html').read_text(encoding='utf-8')
    for lang, page in PAGES.items():
        html = template
        values = dict(page, lang=lang,
                      cur_en=CURRENT if lang == 'en' else '',
                      cur_uk=CURRENT if lang == 'uk' else '')
        for key, value in values.items():
            html = html.replace('{{%s}}' % key, value)
        if '{{' in html:
            raise SystemExit('unfilled placeholder in template: ' + html[html.index('{{'):][:40])
        parser = LangFilter(lang)
        parser.feed(html)
        parser.close()
        if parser.skip:
            raise SystemExit('unbalanced tags while filtering ' + lang)
        target = ROOT / page['out']
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(''.join(parser.out), encoding='utf-8')
        print('wrote', page['out'])


if __name__ == '__main__':
    build()
