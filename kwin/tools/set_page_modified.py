"""Synchronize a page's visible modified date, metadata and sitemap lastmod."""
from datetime import date
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent


def main():
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python3 tools/set_page_modified.py <slug|/> YYYY-MM-DD')
    slug, value = sys.argv[1:]
    if slug == '/':
        slug = ''
    elif not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        raise SystemExit('Invalid slug')
    date.fromisoformat(value)
    year, month, day = map(int, value.split('-'))
    url = 'https://kwingame.co.com/' + slug
    sitemap = ROOT / 'sitemap.xml'
    xml = sitemap.read_text(encoding='utf-8')
    entries = ET.fromstring(xml).findall('{*}url')
    if not any(e.findtext('{*}loc') == url for e in entries):
        raise SystemExit(f'URL not found in sitemap: {url}')
    paths = [ROOT / (slug + '.html' if slug else 'index.html')]
    if slug:
        paths.append(ROOT / slug / 'index.html')
    changes = {}
    for path in paths:
        html = path.read_text(encoding='utf-8')
        html, count = re.subn(
            r'(<p class="page-updated">Cập nhật lần cuối:\s*)<time datetime="\d{4}-\d{2}-\d{2}">.*?</time>',
            rf'\g<1><time datetime="{value}">ngày {day} tháng {month} năm {year}</time>',
            html, count=1, flags=re.S)
        if not count:
            raise SystemExit(f'Visible modified date not found in {path}')
        html = re.sub(r'(<meta property="article:modified_time" content=")\d{4}-\d{2}-\d{2}(")',
                      rf'\g<1>{value}\2', html)
        html = re.sub(r'("dateModified"\s*:\s*")\d{4}-\d{2}-\d{2}(")',
                      rf'\g<1>{value}\2', html)
        changes[path] = html
    pattern = rf'(<loc>{re.escape(url)}</loc><lastmod>)[^<]+'
    xml, count = re.subn(pattern, rf'\g<1>{value}', xml, count=1)
    if not count:
        raise SystemExit('Sitemap lastmod not found')
    ET.fromstring(xml)
    for path, content in changes.items():
        path.write_text(content, encoding='utf-8')
    sitemap.write_text(xml, encoding='utf-8')
    print(f'Updated {url} to {value}')


if __name__ == '__main__':
    main()
