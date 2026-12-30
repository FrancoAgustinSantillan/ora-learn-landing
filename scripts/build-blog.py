#!/usr/bin/env python3
"""Regenera las tarjetas de blog (español e inglés).

Español: lee blog/*.html y rellena index.html, english-for-tech.html e ingles-para-futbolistas.html (3 más recientes) y blog.html (todas).
         guia-ingles-futbolistas.html lleva solo las 3 notas más recientes de la categoría Fútbol, con el marcado de ArticleCard.
Inglés:  lee en/blog/*.html y rellena en/index.html, en/english-for-tech.html y en/english-for-footballers.html (3 más recientes) y en/blog.html (todas).
         en/english-phrases-for-footballers.html lleva solo las 3 notas más recientes de la categoría Football, con el marcado de ArticleCard.

Toma los metadatos de cada artículo (og:title, description, og:image, article:section,
article:published_time y el "<time> · N min" del hero) y reemplaza lo que hay entre
<!-- BLOG-LATEST:START --> y <!-- BLOG-LATEST:END --> en cada archivo. Sin dependencias.
Uso: python3 scripts/build-blog.py
"""
import glob, io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COUNT_HOME = 3
START, END = '<!-- BLOG-LATEST:START -->', '<!-- BLOG-LATEST:END -->'


def meta(html, attr, name):
    m = re.search(r'<meta\s+%s="%s"\s+content="([^"]*)"' % (attr, re.escape(name)), html)
    return m.group(1) if m else None


def read_post(path, prefix):
    html = io.open(path, encoding='utf-8').read()
    slug = os.path.splitext(os.path.basename(path))[0]
    date = meta(html, 'property', 'article:published_time')
    title = meta(html, 'property', 'og:title')
    desc = meta(html, 'name', 'description')
    image = meta(html, 'property', 'og:image')
    section = meta(html, 'property', 'article:section')
    # sirve para "5 min de lectura" (es) y "5 min read" (en)
    when = re.search(r'<time datetime="[^"]*">([^<]*)</time>\s*·\s*(\d+)\s*min', html)
    if not (date and title and desc and image and section and when):
        print('AVISO: %s sin metadatos completos, se omite' % path, file=sys.stderr)
        return None
    return dict(prefix=prefix, slug=slug, date=date, title=title, desc=desc,
                image=re.sub(r'^https?://[^/]+', '', image), section=section,
                when='%s · %s min' % (when.group(1).strip(), when.group(2)))


CARD = '''      <a href="{prefix}/{slug}" class="blog-card">
        <img class="blog-thumb" src="{image}" alt="" loading="lazy" decoding="async">
        <div style="display:flex;flex-direction:column;gap:14px;padding:28px">
          <span style="align-self:flex-start;font-family:var(--font-body);font-size:11px;font-weight:600;letter-spacing:0.04em;color:var(--ora-deep-ocean);background:rgba(52,147,117,0.14);padding:5px 12px;border-radius:999px">{section}</span>
          <{h} style="margin:0;font-family:var(--font-display);font-weight:600;font-size:19px;line-height:1.3;letter-spacing:-0.01em;color:var(--ora-deep-ocean)">{title}</{h}>
          <p style="margin:0;font-family:var(--font-body);font-weight:300;font-size:14.5px;line-height:1.5;color:var(--text-muted)">{desc}</p>
          <span style="font-family:var(--font-body);font-size:12.5px;color:var(--text-muted)">{when}</span>
        </div>
      </a>
'''


# Landing de la guía: tarjeta con el marcado de ArticleCard (sistema de diseño), solo notas de Fútbol
GUIA_PAGE = 'guia-ingles-futbolistas.html'
GUIA_PAGE_EN = os.path.join('en', 'english-phrases-for-footballers.html')
GUIA_SECTION = 'Fútbol'
GUIA_SECTION_EN = 'Football'
# foto distinta a la de la nota (la del escudo)
GUIA_IMAGE = {'caso-de-exito-zte-fc': '/assets/blog/zte-fc-escudo-cancha.webp',
              'zte-fc-case-study': '/assets/blog/zte-fc-escudo-cancha.webp'}
GUIA_CARD = '''      <a href="{prefix}/{slug}" class="ora-glass ora-article ora-root">
        <img class="ora-article-media" src="{image}" alt="" width="600" height="190" loading="lazy" decoding="async">
        <div class="ora-article-body">
          <span class="ora-chip">{section}</span>
          <h3>{title}</h3>
          <p>{desc}</p>
          <span class="ora-meta">{when}</span>
        </div>
      </a>
'''


def guia_cards(posts, section=GUIA_SECTION):
    football = [p for p in posts if p['section'] == section][:COUNT_HOME]
    return '\n'.join(GUIA_CARD.format(**dict(p, image=GUIA_IMAGE.get(p['slug'], p['image']))) for p in football)


def inject(path, cards):
    html = io.open(path, encoding='utf-8', newline='').read()
    if START not in html or END not in html:
        sys.exit('ERROR: faltan los marcadores %s / %s en %s' % (START, END, path))
    nl = '\r\n' if '\r\n' in html else '\n'
    body = nl.join(cards.split('\n'))
    pattern = re.compile(re.escape(START) + r'.*?' + re.escape(END), re.S)
    new = pattern.sub(lambda _: START + nl + body + '      ' + END, html, count=1)
    if new != html:
        io.open(path, 'w', encoding='utf-8', newline='').write(new)


def load(folder, prefix):
    posts = [p for p in (read_post(f, prefix) for f in glob.glob(os.path.join(ROOT, folder, '*.html'))) if p]
    posts.sort(key=lambda p: p['date'], reverse=True)
    return posts


def cards(posts, heading):
    return '\n'.join(CARD.format(h=heading, **p) for p in posts)


def main():
    es = load('blog', '/blog')
    inject(os.path.join(ROOT, 'index.html'), cards(es[:COUNT_HOME], 'h3'))
    inject(os.path.join(ROOT, 'blog.html'), cards(es, 'h2'))
    inject(os.path.join(ROOT, 'english-for-tech.html'), cards(es[:COUNT_HOME], 'h3'))
    inject(os.path.join(ROOT, 'ingles-para-futbolistas.html'), cards(es[:COUNT_HOME], 'h3'))
    inject(os.path.join(ROOT, GUIA_PAGE), guia_cards(es))
    msg = 'ES: home %s | blog %d' % (', '.join(p['slug'] for p in es[:COUNT_HOME]), len(es))
    if os.path.isdir(os.path.join(ROOT, 'en', 'blog')):
        en = load(os.path.join('en', 'blog'), '/en/blog')
        inject(os.path.join(ROOT, 'en', 'index.html'), cards(en[:COUNT_HOME], 'h3'))
        inject(os.path.join(ROOT, 'en', 'blog.html'), cards(en, 'h2'))
        inject(os.path.join(ROOT, 'en', 'english-for-tech.html'), cards(en[:COUNT_HOME], 'h3'))
        inject(os.path.join(ROOT, 'en', 'english-for-footballers.html'), cards(en[:COUNT_HOME], 'h3'))
        inject(os.path.join(ROOT, GUIA_PAGE_EN), guia_cards(en, GUIA_SECTION_EN))
        msg += ' || EN: home %s | blog %d' % (', '.join(p['slug'] for p in en[:COUNT_HOME]), len(en))
    print(msg)


if __name__ == '__main__':
    main()
