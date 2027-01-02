"""Оновлює sitemap.xml: усі сторінки сайту з датою останньої зміни та їхні зображення.

Поруч пише sitemap-pages.xml: ті самі сторінки без зображень. Його подано в Search Console
під новою адресою, бо для sitemap.xml Google тримає стару помилку «Не получено».
Ще поруч sitemap.txt, простий список адрес: XML-карти сайтів на GitHub Pages Google часто не читає.

Запуск із кореня репозиторію: python3 tools/sitemap.py
"""
import datetime
import functools
import glob
import re
import subprocess

SITE = 'https://pavlenko-funduk.pp.ua/'


def git(*args):
    return subprocess.run(['git', *args], capture_output=True, text=True, check=True).stdout.strip()


def main(text):
    """Вміст сторінки без шапки, меню й службових тегів."""
    m = re.search(r'<main.*?</main>', text, re.S)
    return m[0] if m else text


@functools.lru_cache(None)
def changed(name):
    """Дата останньої зміни самого вмісту: правки тегів чи меню датою оновлення не вважаємо."""
    now, date = main(open(name, encoding='utf8').read()), None
    for row in git('log', '--format=%h %cs', '--', name).splitlines():
        commit, day = row.split()
        if main(git('show', f'{commit}:{name}')).strip() != now.strip():
            break
        date = day
    return date or datetime.date.today().isoformat()


def images(name):
    """Зображення сторінки без повторів, для пошуку картинок."""
    found = re.findall(r'<img[^>]*\bsrc="(?:\.\./)?(img/[^"]+)"', open(name, encoding='utf8').read())
    return ''.join(f'<image:image><image:loc>{SITE}{src}</image:loc></image:image>' for src in dict.fromkeys(found))


def build():
    names = sorted(set(glob.glob('*.html')) - {'404.html', 'index.html'})
    rows = [('', 'index.html')] + [(n, n) for n in names]
    rows += [('en/', 'en/index.html')] + [(n, n) for n in sorted(glob.glob('en/*.html')) if n != 'en/index.html']
    open('sitemap.xml', 'w', encoding='utf8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' +
        ''.join(f'<url><loc>{SITE}{url}</loc><lastmod>{changed(name)}</lastmod>{images(name)}</url>\n' for url, name in rows) + '</urlset>\n')
    open('sitemap-pages.xml', 'w', encoding='utf8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        ''.join(f'<url><loc>{SITE}{url}</loc><lastmod>{changed(name)}</lastmod></url>\n' for url, name in rows) + '</urlset>\n')
    open('sitemap.txt', 'w', encoding='utf8').write(''.join(f'{SITE}{url}\n' for url, _ in rows))


if __name__ == '__main__':
    build()
