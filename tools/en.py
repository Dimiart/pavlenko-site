"""Збирає англійську версію сайту в теці en/ з українських сторінок.

Запуск із кореня репозиторію:
  python3 tools/en.py                 зібрати en/ і показати, де бракує перекладу
  python3 tools/en.py list СТОРІНКА…  показати фрагменти без перекладу з номерами
  python3 tools/en.py add ФАЙЛ        додати переклади, по одному в рядку: номер|переклад

Переклади лежать у tools/en.json: український (або російський) фрагмент → англійський.
Теги всередині фрагмента замінено номерами: <1>текст</1>. Якщо змінити український текст,
скрипт попросить перекласти лише змінений фрагмент.
"""
import glob
import html
import json
import os
import re
import sys
import tempfile

SITE = 'https://pavlenko-funduk.pp.ua/'
MEMORY = 'tools/en.json'
IDS = os.path.join(tempfile.gettempdir(), 'pavlenko-en-ids.json')
INLINE = {'a', 'span', 'b', 'strong', 'em', 'i', 'abbr', 'sup', 'sub'}
VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'wbr', 'source', 'path'}
CYR = re.compile('[А-Яа-яЁёЄєІіЇїҐґ]')
TAG = re.compile(r'(<!--.*?-->|<(?:script|style|svg)\b.*?</(?:script|style|svg)>|<[^>]+>)', re.S)
# сторінки, де російський оригінал перекладаємо, бо українського перекладу поруч немає
WHOLE = {'zhyttievyi-shliakh.html'}

UNITS = {'г': 'g', 'кг': 'kg', 'см': 'cm', 'мм': 'mm', 'м': 'm', 'км': 'km', 'га': 'ha', 'т': 't', 'ц': 'centners',
         'руб': 'roubles', 'шт': 'pcs', 'р': 'r.'}

memory = json.load(open(MEMORY, encoding='utf8')) if os.path.exists(MEMORY) else {}
missing = {}


NOTES = {'Читати текст': 'Read the text', 'Відкрити скан': 'Open the scan', '>Рецензія<': '>Review<',
         'Розділи Павленка: с. ': 'Pavlenko’s chapters: pp. ', 'Розділ Павленка': 'Pavlenko’s chapter',
         '(відповідь читачеві)': '(reply to a reader)', 'За записом бібліотечного каталогу': 'From a library catalogue record',
         '(китайський переклад книги': '(Chinese translation of the book', 'Пекін: ': 'Beijing: ',
         'Назву відновлено за англійським рефератом': 'Title reconstructed from the English abstract',
         'Рекомендації розроблено під керівництвом Ф. А. Павленка': 'The recommendations were developed under F. A. Pavlenko'}


def tr(text, page):
    """Переклад фрагмента, а якщо його немає, сам фрагмент."""
    key = re.sub(r'\s+', ' ', text).strip()
    if not CYR.search(key):
        return text
    if key in memory:
        return memory[key]
    m = re.fullmatch(r'([\d\s,.–—×<>≈±-]*\d)\s?(%s)\.?' % '|'.join(UNITS), key)
    if m:
        return re.sub(r'(?<=\d),(?=\d)', '.', m[1]) + ' ' + UNITS[m[2]]
    missing.setdefault(page, {}).setdefault(key, True)
    return text


def plain(s):
    return re.sub(r'</?i>', '', s)


def tag_name(t):
    m = re.match(r'</?([a-zA-Z0-9]+)', t)
    return m[1].lower() if m else ''


def attrs(t, page):
    """Перекладає підписи всередині тега."""
    return re.sub(r'\b(alt|aria-label|placeholder|title|content)="([^"]*)"',
                  lambda m: f'{m[1]}="{html.escape(html.unescape(plain(tr(m[2], page))), quote=True)}"' if CYR.search(m[2]) else m[0], t)


def segment(parts, page):
    """Фрагмент із рядковими тегами: теги стають номерами, переклад повертає їх на місце."""
    tags, stack, key = {}, [], ''
    for p in parts:
        n = tag_name(p) if p.startswith('<') else ''
        if not n:
            key += p
        elif n == 'br':
            key += '<br>'
        elif p.startswith('</'):
            key += f'</{stack.pop()}>' if stack else ''
        else:
            i = len(tags) + 1
            tags[i] = (attrs(p, page), n)
            stack.append(i)
            key += f'<{i}>'
    lead, tail = re.match(r'\s*', key)[0], re.search(r'\s*$', key)[0]
    core = key.strip()
    if CYR.search(re.sub(r'<[^>]+>', '', core)):
        core = tr(core, page)
    elif re.fullmatch(r'[\d\s,.–—±×%+-]+', core):
        core = re.sub(r'(?<=\d),(?=\d)', '.', core)
    core = re.sub(r'<(\d+)>', lambda m: tags[int(m[1])][0], core)
    core = re.sub(r'</(\d+)>', lambda m: f'</{tags[int(m[1])][1]}>', core)
    return lead + core + tail


def body(src, page):
    out, run, depth, i = [], [], 0, 0
    toks = [t for t in TAG.split(src) if t]
    fold = 0  # усередині «оригіналу» чужомовний текст не чіпаємо
    whole = page.startswith('pratsia') or page in WHOLE

    def flush():
        nonlocal run
        if run:
            out.append(segment(run, page))
            run = []
    while i < len(toks):
        t = toks[i]
        n = tag_name(t) if t.startswith('<') else ''
        if t.startswith(('<!--', '<script', '<style', '<svg')):
            flush()
            out.append(t)
        elif not n:
            if depth == 0 and '\n' in t:
                pieces = re.split(r'(\n)', t)
                for p in pieces:
                    if p == '\n':
                        flush()
                        out.append(p)
                    elif p:
                        run.append(p)
            else:
                run.append(t)
        elif n in INLINE or n == 'br':
            if n != 'br':
                depth += -1 if t.startswith('</') else 1
            run.append(t)
        else:
            flush()
            depth = 0
            foreign = re.search(r'\blang="(ru|uk|en)"', t)
            opaque = ('class="work"' in t and page.startswith('literatura')) or (
                foreign and not t.startswith('</') and n not in VOID and (not whole or in_orig(out)) and foreign[1] != 'uk')
            if opaque:
                j, d = i + 1, 1
                while d and j < len(toks):
                    if tag_name(toks[j]) == n:
                        d += -1 if toks[j].startswith('</') else 1
                    j += 1
                chunk = ''.join(toks[i:j])
                if 'class="work"' in t:
                    chunk = re.sub(r'aria-label="(Джерело|Згадка|Скан)', lambda m: 'aria-label="' + LABEL[m[1]], chunk)
                    chunk = re.sub(r'>(Джерело|Згадка|Скан)<', lambda m: '>' + LABEL[m[1]] + '<', chunk)
                out.append(chunk)
                i = j
                continue
            if whole and foreign:
                t = re.sub(r'\s*\blang="(ru|uk)"', '', t)
            out.append(attrs(t, page))
        i += 1
    flush()
    return ''.join(out)


LABEL = {'Джерело': 'Source', 'Згадка': 'Cited in', 'Скан': 'Scan'}


def in_orig(out):
    """Чи відкрито зараз блок class="orig" (оригінал поруч із перекладом)."""
    s = ''.join(out)
    k = s.rfind('class="orig"')
    if k < 0:
        return False
    rest = s[k:]
    return rest.count('<div') + 1 > rest.count('</div>')


def head(src, page):
    def ld(m):
        def walk(v, k=''):
            if isinstance(v, dict):
                return {a: walk(b, a) for a, b in v.items()}
            if isinstance(v, list):
                out = [walk(b, k) for b in v]
                return list(dict.fromkeys(out)) if all(isinstance(b, str) for b in out) else out
            if isinstance(v, str):
                if k == 'inLanguage':
                    return 'en'
                if v == SITE or re.match(re.escape(SITE) + r'[\w-]+\.html', v):
                    return v.replace(SITE, SITE + 'en/', 1)
                return plain(tr(v, page)) if CYR.search(v) else v
            return v
        return m[1] + json.dumps(walk(json.loads(m[2])), ensure_ascii=False) + m[3]
    src = re.sub(r'<meta name="citation_[^>]*>\n', '', src)
    src = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, src, flags=re.S)
    src = re.sub(r'(<title>)(.*?)(</title>)', lambda m: m[1] + html.escape(html.unescape(plain(tr(m[2], page))), quote=False) + m[3], src)
    src = re.sub(r'<meta [^>]*>', lambda m: attrs(m[0], page), src)
    src = src.replace('uk_UA', 'en_GB').replace('-cyrillic-400.woff2', '-latin-400.woff2')
    return re.sub(r'((?:rel="canonical" href|property="og:url" content)=")' + re.escape(SITE), r'\1' + SITE + 'en/', src)


def paths(s):
    """Стилі, скрипти, шрифти й зображення лежать на рівень вище."""
    s = re.sub(r'\b(href|src|srcset)="(?=(?:img|fonts)/|site\.css|favicon|[\w-]+\.js")', r'\1="../', s)
    s = re.sub(r'(?<=w, )(?=img/)', '../', s)  # решта адрес у srcset
    for f in SCRIPTS:
        s = s.replace(f'"../{f}"', f'"{f}"')
    return s.replace('url(img/', 'url(../img/')


SCRIPTS = ('bibliohrafiia.js', 'literatura.js', 'fotoarkhiv.js')
WORDS = {"'Знайдено праць: '": "'Works found: '", "'Показати всі: '": "'Show all: '", "'Показати ще '": "'Show more: '",
         'Нічого не знайдено. Спробуйте інше слово або зніміть фільтри.': 'Nothing found. Try another word or clear the filters.',
         "'Згадка'": "'Cited in'", "' із '": "' of '", 'Література про фундук\\r\\nПраць у списку: ': 'Hazelnut literature\\r\\nWorks in the list: '}


def scripts():
    """Англійські копії скриптів, у яких є написи."""
    for f in SCRIPTS:
        s = open(f, encoding='utf8').read()
        for a, b in WORDS.items():
            s = s.replace(a, b)
        open('en/' + f, 'w', encoding='utf8').write(s)


def pages():
    return sorted(set(glob.glob('*.html')) - {'404.html'})


def url(page):
    return '' if page == 'index.html' else page


def switch(s, page, en):
    """Посилання на іншу мовну версію: у head для пошуку, у меню для людей."""
    s = re.sub(r'<link rel="alternate" hreflang=[^>]*>\n', '', s)
    s = re.sub(r'<a [^>]*class="tap lang"[^>]*>[^<]*</a>\n', '', s)
    alt = ''.join(f'<link rel="alternate" hreflang="{h}" href="{SITE}{d}{url(page)}">\n'
                  for h, d in (('uk', ''), ('en', 'en/'), ('x-default', '')))
    s = re.sub(r'(<link rel="canonical"[^>]*>\n)', lambda m: m[1] + alt, s, count=1)
    link = (f'<a href="../{url(page)}" hreflang="uk" lang="uk" aria-label="Українська версія" class="tap lang">UA</a>\n' if en else
            f'<a href="en/{url(page)}" hreflang="en" lang="en" aria-label="English version" class="tap lang">EN</a>\n')
    k = s.index('</nav>')
    return s[:k] + link + s[k:]


def note(s, page):
    """Примітка про переклад на сторінках із повними текстами."""
    if not page.startswith(('pratsia-', 'presa-')):
        return s
    k = s.index('</div>\n</header>')
    return (s[:k] + f'<p class="small">English translation made for this site. <a href="../{page}" hreflang="uk" style="color: inherit">'
            'Read the original</a></p>\n' + s[k:])


def build(page):
    s = open(page, encoding='utf8').read()
    new = switch(s, page, False)
    if new != s:
        open(page, 'w', encoding='utf8').write(new)
    k = s.index('<body')
    t = head(s[:k], page).replace('<html lang="uk"', '<html lang="en"') + body(s[k:], page)
    t = note(switch(paths(t), page, True), page)
    # у буклеті 1992 року є власний англійський текст: пояснюємо, що далі не наш переклад
    own = '<h2 lang="en" class="h3">'
    t = t.replace(own, '<p class="text" style="border-top: 1px solid; padding-top: 24px"><i>The booklet also has its own English text. It is given below as printed in 1992.</i></p>\n' + own, 1)
    os.makedirs('en', exist_ok=True)
    open('en/' + page, 'w', encoding='utf8').write(t)


if __name__ == '__main__':
    if sys.argv[1:2] == ['add']:
        ids = json.load(open(IDS, encoding='utf8'))
        for line in open(sys.argv[2], encoding='utf8'):
            if re.match(r'\d+\|', line):
                n, text = line.rstrip('\n').split('|', 1)
                src = ids[n]
                if re.fullmatch(r'=\d+', text):  # той самий текст з іншою пунктуацією
                    text = memory[ids[text[1:]]]
                if text.startswith('+'):  # запис бібліографії: оригінал лишається, переклад назви додаємо в дужках
                    k = src.rindex('</2>')
                    text = src[:k].rstrip() + f' [{text[1:]}]' + src[k:]
                    for a, b in NOTES.items():
                        text = text.replace(a, b)
                a, b = (sorted(re.findall(r'</?\d+>', x)) for x in (src, text))
                if a != b:
                    print('теги не збігаються:', n, a, b)
                memory[src] = text.strip()
        json.dump(memory, open(MEMORY, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)
    else:
        for p in pages():
            build(p)
        scripts()
        want = sys.argv[2:] if sys.argv[1:2] == ['list'] else []
        ids = json.load(open(IDS, encoding='utf8')) if os.path.exists(IDS) else {}
        back = {v: k for k, v in ids.items()}
        for p in want:
            print('##', p)
            for key in missing.get(p, {}):
                if key not in back:
                    back[key] = str(len(back) + 1)
                print(back[key] + '|' + key)
        json.dump({v: k for k, v in back.items()}, open(IDS, 'w', encoding='utf8'), ensure_ascii=False)
        if not want:
            for p, m in missing.items():
                print(p, 'без перекладу:', len(m))
