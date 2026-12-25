"""Збирає сторінку «Література про фундук» і сторінки за темами з tools/literatura.json.

Запуск із кореня репозиторію: python3 tools/literatura.py
Поля запису: y рік (0 — без року), c тема, ua пов'язано з Україною, t опис, doi, l інші посилання.
"""
import datetime
import html
import json
import re

import sitemap

SITE = 'https://pavlenko-funduk.pp.ua/'
TOPICS = {  # код: (файл, заголовок, вступ, англійський опис)
    'sel': ('selektsiia', 'Селекція й генетика фундука',
            'Виведення сортів, гібридизація, колекції, походження ліщини та розпізнавання сортів за ДНК.',
            'hazelnut breeding and genetics'),
    'var': ('sorty', 'Сорти фундука та врожайність',
            'Описи, порівняння й випробування сортів у різних умовах.',
            'hazelnut cultivars and yield'),
    'flo': ('tsvitinnia', 'Цвітіння й запилення фундука',
            'Біологія цвітіння, пилок, добір запилювачів і розвиток плодів.',
            'hazelnut flowering and pollination'),
    'pro': ('rozmnozhennia', 'Розмноження фундука',
            'Відсадки, живцювання, щеплення, мікроклональне розмноження та вирощування саджанців.',
            'hazelnut propagation'),
    'gro': ('vyroshchuvannia', 'Вирощування фундука й догляд',
            'Закладання саду, обрізування, живлення, зрошення, стійкість до морозу й посухи.',
            'hazelnut orchard management'),
    'pes': ('khvoroby-shkidnyky', 'Хвороби й шкідники фундука',
            'Борошниста роса, гриб Anisogramma anomala, віруси, ліщиновий довгоносик, клопи й кліщі та захист від них.',
            'hazelnut diseases and pests'),
    'nut': ('yakist-horikhiv', 'Якість і переробка горіхів фундука',
            'Склад ядра, олія, білок, зберігання, сушіння та обсмажування.',
            'hazelnut quality, storage and processing'),
    'for': ('lishchyna', 'Види ліщини, ліс і парки',
            'Ведмежий горіх та інші види ліщини, лісові культури, захисні смуги й озеленення.',
            'hazel species, forestry and landscaping'),
    'gen': ('istoriia-rynok', 'Історія, огляди й ринок фундука',
            'Загальні праці, історія культури, виробництво та економіка.',
            'hazelnut history, reviews and market'),
}
q = html.escape
rows = json.load(open('tools/literatura.json', encoding='utf8'))
today = datetime.date.today().isoformat()


def read(name):
    return open(name, encoding='utf8').read()


def write(name, text):
    open(name, 'w', encoding='utf8').write(text)


def works(n):
    word = 'праця' if n % 10 == 1 and n % 100 != 11 else 'праці' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'праць'
    return f'{n} {word}'


LATIN = (  # службові слова й назви ліщини, за якими впізнається мова назви латиницею
    ('en', r'of|the|and|for|from|with|by|hazels?|hazelnuts?|filberts?'),
    ('tr', r'fındı\w*|findik|çeşi\w+|üzerin\w*|bahçe\w*|belirlenmesi'),
    ('it', r'nocciol\w*|coril\w+|della|delle|degli|nella|sull[ao]|coltura|cultivar di|ricerche|effetti|attività'),
    ('pl', r'leszczyn\w*|orzech\w*|odmian\w*'),
    ('fr', r'noiset\w+|du|des|chez|une?|culture du'),
    ('de', r'hasel\w*|baumhasel|der|und|über|ueber|bei|vermehrung'),
    ('es', r'avellanos?|la avellana|del|los|las|efectos?|morfología'),
    ('ca', r'avellaner'),
    ('sr', r'lesk[ae]|plodova'),
    ('nl', r'hazelaar'),
)

def lang(text):
    title = text.split(' // ')[0]
    if 'ə' in title:
        return ' lang="az"'
    if 'Alunul' in title:
        return ' lang="ro"'
    if not re.search('[а-яіїєґ]', title, re.I):
        for code, words in LATIN:
            if re.search(rf'\b(?:{words})\b', title, re.I):
                return f' lang="{code}"'
        return ' lang="en"'
    if re.search('[қғҳў]', title, re.I):
        return ' lang="uz"'
    return ' lang="ru"' if re.search('[ыэъё]', title, re.I) else ''


def item(r):
    doi = ''
    if r.get('doi'):
        url = q('https://doi.org/' + r['doi'])
        doi = f' <a href="{url}">{url}</a>'
    short = q(re.split(r' // | / ', r['t'])[0][:110])
    more = ''.join(f'<a href="{q(u)}" aria-label="{q(name)}: {short}">{q(name)}</a>' for name, u in r.get('l', []))
    return (f'<li class="work" data-c="{r["c"]}" data-o="{"ua" if r["ua"] else "w"}"><b>{r["y"] or "б. р."}</b>'
            f'<span{lang(r["t"])}>{q(r["t"], quote=False)}{doi}</span>{more}</li>')


def items(part):
    return '<ul class="works">\n' + '\n'.join(map(item, part)) + '\n</ul>'


def sub(pattern, repl, text, count=1):
    text, n = re.subn(pattern, lambda m: repl, text, count=count, flags=re.S)
    assert n, pattern
    return text


def head(page, name, title, desc, crumbs):
    url = SITE + name
    page = sub(r'<title>.*?</title>', f'<title>{q(title)}</title>', page)
    page = sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{q(desc)}">', page)
    page = sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{q(title)}">', page)
    page = sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{q(desc)}">', page)
    page = sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', page)
    page = sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', page)
    page = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', page, flags=re.S)
    data = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', 'name': title.split(' | ')[0], 'description': desc, 'url': url, 'inLanguage': 'uk',
         'dateModified': today, 'about': {'@type': 'Thing', 'name': 'Фундук', 'alternateName': ['Hazelnut', 'Corylus', 'Ліщина']},
         'isPartOf': {'@type': 'WebSite', 'name': 'Федір Андріанович Павленко', 'url': SITE}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(crumbs)]}]}
    ld = f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>\n'
    return page.replace('</head>', ld + '</head>', 1)


HOME = ('Головна', '')
ALL = ('Література про фундук', 'literatura.html')
count = {c: sum(r['c'] == c for r in rows) for c in TOPICS}
ua = sum(r['ua'] for r in rows)


def topic_links(skip=None):
    return '<ul class="topics">\n' + '\n'.join(
        f'<li><a href="literatura-{f}.html">{h}</a> <span>{works(count[c])}</span></li>'
        for c, (f, h, _, _) in TOPICS.items() if c != skip) + '\n</ul>'


# Головний список
page = read('literatura.html')
page = head(page, 'literatura.html', f'Література про фундук і ліщину: {works(len(rows))} | Hazelnut bibliography',
            f'{works(len(rows))} різних авторів про фундук і ліщину, {ua} пов’язані з Україною. Сорти, селекція, розмноження, '
            'догляд, хвороби, якість горіхів. Пошук, фільтри й посилання на джерела.', [HOME, ALL])
page = sub(r'<p style="font-size: 19px">\d+ прац\S* різних авторів.*?</p>',
           f'<p style="font-size: 19px">{works(len(rows))} різних авторів про фундук і ліщину, {ua} із них пов’язані з Україною.</p>', page)
page = sub(r'Праць у списку: \d+', f'Праць у списку: {len(rows)}', page)
page = sub(r'<ul id="works"[^>]*>.*?</ul>', '<ul id="works" class="works">\n' + '\n'.join(map(item, rows)) + '\n</ul>', page)
block = f'''<!--теми-->
<section class="sec-white" id="temy">
<div class="wrap">
<h2 class="h2">Списки за темами</h2>
{topic_links()}
<div lang="en" class="col" style="gap: 10px"><h3 class="h3">Hazelnut bibliography</h3>
<p class="text">This page lists {len(rows)} publications on hazelnut and hazel (Corylus), {ua} of them related to Ukraine: breeding, cultivars, pollination, propagation, orchard management, diseases and pests, nut quality and economics. Entries link to the DOI or the source page. You can search by author, title, journal, year or DOI, in Ukrainian or in Latin script.</p></div>
</div>
</section>
<!--/теми-->
'''
page = re.sub(r'<!--теми-->.*?<!--/теми-->\n', '', page, flags=re.S).replace('</main>', block + '</main>', 1)
write('literatura.html', page)

# Сторінки за темами
top, rest = page.split('<main id="main">')
bottom = rest[rest.index('</main>'):].replace('<script src="literatura.js"></script>\n', '')
for c, (f, h, intro, en) in TOPICS.items():
    name = f'literatura-{f}.html'
    part = [r for r in rows if r['c'] == c]
    own, other = [r for r in part if r['ua']], [r for r in part if not r['ua']]
    lists = ''.join(f'<div class="col" style="gap: 22px"><h2 class="h2">{t}: {works(len(p))}</h2>\n{items(p)}</div>\n'
                    for t, p in (('Пов’язані з Україною', own), ('З інших країн', other)) if p)
    main = f'''<main id="main"><header style="background: #5b2419; color: #f6ece0; padding: 40px clamp(20px, 5vw, 64px) clamp(52px, 7vw, 92px)">
<div class="dk" style="max-width: 1152px; margin: 0 auto; display: flex; flex-direction: column; gap: 22px">
<p><a href="literatura.html">Уся література про фундук</a></p>
<h1 style="font-family: Oranienbaum, Georgia, serif; font-weight: 400; font-size: clamp(40px, 5.4vw, 70px); line-height: 1.04">{h}</h1>
<p style="font-size: 19px; max-width: 40em">{intro} У списку {works(len(part))} різних авторів, спочатку найновіші.</p>
<p lang="en" style="max-width: 40em">Bibliography: {en}, {len(part)} publications.</p>
</div>
</header>
<section class="sec-paper">
<div class="wrap" style="gap: 64px">
{lists}</div>
</section>
<section class="sec-white">
<div class="wrap">
<h2 class="h2">Інші теми</h2>
{topic_links(c)}
<p><a href="literatura.html" class="more">Пошук у всьому списку, {works(len(rows))}</a></p>
</div>
</section>
'''
    t = head(re.sub(r'<style>.*?</style>\n', '', top, flags=re.S), name, f'{h}: література, {works(len(part))} | Hazelnut', f'{intro} Список літератури: {works(len(part))} різних авторів із посиланнями на джерела.',
             [HOME, ALL, (h, name)])
    write(name, t.replace('href="literatura.html" aria-current="page"', 'href="literatura.html" aria-current="true"') + main + bottom)

# Скільки праць, на сторінці «Наукова робота»
nr = read('naukova-robota.html')
write('naukova-robota.html', sub(r'\d+ прац\S* різних авторів про сорти', f'{works(len(rows))} різних авторів про сорти', nr))
sitemap.build()
print(len(rows), count)
