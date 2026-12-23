"""Оновлює sitemap.xml: усі сторінки сайту з датою останньої зміни.

Запуск із кореня репозиторію: python3 tools/sitemap.py
"""
import datetime
import glob
import subprocess

SITE = 'https://pavlenko-funduk.pp.ua/'


def git(*args):
    return subprocess.run(['git', *args], capture_output=True, text=True, check=True).stdout.strip()


def changed(name):
    """Дата останнього коміту файла, а для ще не збережених змін сьогоднішня."""
    date = '' if git('status', '--porcelain', '--', name) else git('log', '-1', '--format=%cs', '--', name)
    return date or datetime.date.today().isoformat()


def build():
    names = sorted(set(glob.glob('*.html')) - {'404.html', 'index.html'})
    rows = [('', 'index.html')] + [(n, n) for n in names]
    open('sitemap.xml', 'w', encoding='utf8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        ''.join(f'<url><loc>{SITE}{url}</loc><lastmod>{changed(name)}</lastmod></url>\n' for url, name in rows) + '</urlset>\n')


if __name__ == '__main__':
    build()
