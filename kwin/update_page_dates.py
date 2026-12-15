from pathlib import Path
import re

ROOT = Path(__file__).parent
DATES = {
    'index.html': '2026-04-24',
    'game-bai.html': '2026-05-08',
    'no-hu.html': '2026-06-23',
    'ban-ca.html': '2026-07-01',
    'xo-so.html': '2026-07-22',
    'da-ga.html': '2026-08-17',
    'khuyen-mai-kwin.html': '2026-09-24',
    'tin-tuc.html': '2026-09-15',
    'gioi-thieu.html': '2026-10-30',
    'dieu-khoan-dieu-kien.html': '2026-11-09',
    'chinh-sach-bao-mat.html': '2026-11-17',
    'mien-tru-trach-nhiem.html': '2026-11-26',
}

def display_date(iso):
    year, month, day = map(int, iso.split('-'))
    return f'ngày {day} tháng {month} năm {year}'

for filename, iso in DATES.items():
    root_page = ROOT / filename
    slug = '' if filename == 'index.html' else root_page.stem
    targets = [root_page]
    if slug:
        route = ROOT / slug / 'index.html'
        if route.is_file():
            targets.append(route)
    shown = display_date(iso)
    for path in targets:
        html = path.read_text(encoding='utf-8')
        # Update the page's visible last-updated date and machine-readable time.
        html, time_count = re.subn(
            r'<time datetime="[0-9]{4}-[0-9]{2}-[0-9]{2}">.*?</time>',
            f'<time datetime="{iso}">{shown}</time>',
            html,
            count=1,
        )
        if not time_count:
            html = re.sub(
                r'(<p class="page-updated">Cập nhật lần cuối:\s*)[^<]*(</p>)',
                rf'\g<1><time datetime="{iso}">{shown}</time>\g<2>',
                html,
                count=1,
            )
        html = re.sub(
            r'(<meta property="article:modified_time" content=")[0-9]{4}-[0-9]{2}-[0-9]{2}(">)',
            rf'\g<1>{iso}\2', html,
        )
        html = re.sub(
            r'("dateModified"\s*:\s*")[0-9]{4}-[0-9]{2}-[0-9]{2}(\")',
            rf'\g<1>{iso}\2', html,
        )
        # Pages without Article/WebPage modified-date metadata receive both forms.
        if 'property="article:modified_time"' not in html:
            html = html.replace('</head>', f'<meta property="article:modified_time" content="{iso}"></head>', 1)
        if '"dateModified"' not in html:
            script = f'<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebPage","dateModified":"{iso}"}}</script>'
            html = html.replace('</head>', script + '</head>', 1)
        path.write_text(html, encoding='utf-8')

# Keep sitemap lastmod values aligned with the requested page dates.
sitemap = ROOT / 'sitemap.xml'
xml = sitemap.read_text(encoding='utf-8')
for filename, iso in DATES.items():
    slug = '' if filename == 'index.html' else Path(filename).stem
    url = 'https://kwingame.co.com/' if not slug else f'https://kwingame.co.com/{slug}'
    pattern = rf'(<loc>{re.escape(url)}</loc><lastmod>)[^<]+'
    xml, count = re.subn(pattern, rf'\g<1>{iso}', xml, count=1)
    if not count:
        xml = xml.replace('</urlset>', f'  <url><loc>{url}</loc><lastmod>{iso}</lastmod></url>\n</urlset>')
sitemap.write_text(xml, encoding='utf-8')

print(f'Updated {len(DATES)} pages and their clean URL copies, plus sitemap lastmod values.')
