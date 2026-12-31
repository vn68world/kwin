from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from html import escape
from datetime import date
import json, os, re, runpy
from docx_table import render_docx_table
from url_clean import clean_url

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / 'articles/01-kwin-official.docx'
TODAY = '2026-12-31'
PUBLISHED = '2026-12-31'
YEAR, MONTH, DAY = map(int, TODAY.split('-'))
DISPLAY_DATE = f'{DAY} tháng {MONTH} năm {YEAR}'
W = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
R = {'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'

with ZipFile(DOC) as z:
    doc = ET.fromstring(z.read('word/document.xml'))
    relroot = ET.fromstring(z.read('word/_rels/document.xml.rels'))
rels = {x.attrib['Id']: x.attrib.get('Target', '') for x in relroot.findall(f'{{{REL}}}Relationship')}
paragraphs = doc.findall('.//w:body/w:p', W)
texts = [''.join(t.text or '' for t in p.findall('.//w:t', W)).strip() for p in paragraphs]

def labeled(prefix):
    for i, value in enumerate(texts):
        if value.startswith(prefix):
            return next((v for v in texts[i+1:] if v), '')
    return ''

title = 'Website KWIN Chính Thức – Cách Kiểm Tra Tên Miền Trên Web'
description = 'Website KWIN Chính Thức – Cách Kiểm Tra Tên Miền Trên Web. Đối chiếu tên miền, thông tin thương hiệu và trạng thái HTTPS để nhận biết trang KWIN đang mở.'
slug = 'kwin-official'
h1 = texts[0]
image_files = [f'kwin-official-hinh-{i}.webp' for i in (1, 2, 3)]
images = [
    (image_files[0], 'Sơ đồ minh họa tên miền chính thức KWIN trên thanh địa chỉ', 'Sơ đồ minh họa tên miền chính thức KWIN trên thanh địa chỉ', 'Tên miền chính thức KWIN trên thanh địa chỉ'),
    (image_files[1], 'Bảng đối chiếu thông tin thương hiệu và đơn vị vận hành', 'Thông tin thương hiệu và đơn vị vận hành', 'Thông tin thương hiệu và thông tin đơn vị vận hành'),
    (image_files[2], 'Thẻ hỏi đáp khi thông tin đối chiếu chưa thống nhất', 'Xử lý khi thông tin đối chiếu chưa thống nhất', 'Xử lý khi thông tin đối chiếu chưa thống nhất'),
]
for filename, *_ in images:
    if not (ROOT / 'assets' / filename).is_file():
        raise FileNotFoundError(ROOT / 'assets' / filename)

# Preserve document text and inline emphasis/links while rendering its structure.
def inline(p):
    out = []
    for child in p:
        if child.tag.endswith('}r'):
            txt = ''.join(t.text or '' for t in child.findall('.//w:t', W))
            if not txt:
                continue
            safe = escape(txt)
            props = child.find('w:rPr', W)
            if props is not None:
                if props.find('w:b', W) is not None:
                    safe = f'<strong>{safe}</strong>'
                if props.find('w:i', W) is not None:
                    safe = f'<em>{safe}</em>'
            out.append(safe)
        elif child.tag.endswith('}hyperlink'):
            rid = child.attrib.get(f'{{{R["r"]}}}id', '')
            href = clean_url(rels.get(rid, ''))
            label = ''.join(''.join(t.text or '' for t in r.findall('.//w:t', W)) for r in child.findall('w:r', W))
            if href.startswith('https://kwingame.co.com'):
                href = re.sub(r'\.html/?$', '', href).rstrip('/')
                if href == 'https://kwingame.co.com':
                    href += '/'
                out.append(f'<a href="{escape(href, quote=True)}">{escape(label)}</a>')
            elif href:
                out.append(f'<a href="{escape(href, quote=True)}" rel="nofollow noopener noreferrer">{escape(label)}</a>')
            else:
                out.append(escape(label))
    return ''.join(out)

items = []
in_article = False
for block in doc.find('w:body', W):
    if block.tag.endswith('}tbl'):
        if in_article:
            table_html = render_docx_table(block, W, inline)
            if table_html:
                items.append(('table', '', table_html))
        continue
    if not block.tag.endswith('}p'):
        continue
    p = block
    text = ''.join(t.text or '' for t in p.findall('.//w:t', W)).strip()
    if text.startswith('Thông tin xuất bản'):
        break
    if not in_article:
        if text == h1:
            in_article = True
        continue
    if not text:
        continue
    style_el = p.find('w:pPr/w:pStyle', W)
    style = style_el.attrib.get(f'{{{W["w"]}}}val', '').lower() if style_el is not None else ''
    ppr = p.find('w:pPr', W)
    indent = ppr.find('w:ind', W) if ppr is not None else None
    left = int(indent.attrib.get(f'{{{W["w"]}}}left', '0')) if indent is not None else 0
    right = int(indent.attrib.get(f'{{{W["w"]}}}right', '0')) if indent is not None else 0
    kind = 'h1' if style.startswith('heading1') else 'h2' if style.startswith('heading2') else 'h3' if style.startswith(('heading3', 'heading4')) else 'quote' if (ppr is not None and ppr.find('w:pBdr', W) is not None) or left >= 400 or right >= 400 or 'quote' in style else 'list' if ppr is not None and ppr.find('w:numPr', W) is not None else 'p'
    items.append((kind, text, inline(p)))

# Add subheadings within the HTTPS section without changing the source DOCX.
subheadings = (
    ('HTTPS và dữ liệu trên đường truyền', 'HTTPS bảo vệ kết nối như thế nào?'),
    ('Cấu trúc của một tên miền', 'Cấu trúc và cách đối chiếu tên miền'),
    ('Khi so sánh địa chỉ,', 'Kiểm tra liên kết và bảo vệ mã xác thực'),
)
expanded = []
in_https_section = False
for kind, text, content in items:
    if kind == 'h2':
        in_https_section = text == 'Phân biệt HTTPS và danh tính khi kiểm tra thông tin website'
    if in_https_section:
        for prefix, heading in subheadings:
            if text.startswith(prefix):
                expanded.append(('h3', heading, escape(heading)))
                break
    expanded.append((kind, text, content))
items = expanded

anchors, toc, faq_section = {}, [], False
for i, (kind, text, _) in enumerate(items):
    if kind == 'h2':
        faq_section = 'câu hỏi thường gặp' in text.lower()
    if kind in ('h2', 'h3'):
        anchor = f'article-section-{len(toc)+1}'
        anchors[i] = anchor
        toc.append((kind, anchor, text))
def nested_toc(entries):
    parts = ['<details class="article-toc article-toc--nested"><summary>Mục lục bài viết</summary><nav aria-label="Mục lục bài viết"><ol>']
    opened = False
    nested = False
    for kind, anchor, text in entries:
        link = f'<a href="#{anchor}">{escape(text)}</a>'
        if kind == 'h2':
            if nested:
                parts.append('</ol>')
                nested = False
            if opened:
                parts.append('</li>')
            parts.append('<li>' + link)
            opened = True
        elif opened:
            if not nested:
                parts.append('<ol>')
                nested = True
            parts.append('<li>' + link + '</li>')
    if nested:
        parts.append('</ol>')
    if opened:
        parts.append('</li>')
    parts.append('</ol></nav></details>')
    return ''.join(parts)


toc_html = nested_toc(toc)


def figure(index):
    filename, alt, image_title, subject = images[index]
    return f'<figure class="article-figure"><img src="assets/{filename}" alt="{escape(alt, quote=True)}" title="{escape(image_title, quote=True)}" data-subject="{escape(subject, quote=True)}" loading="lazy"><figcaption>{escape(subject)}</figcaption></figure>'

rendered = [f'<header class="article-heading"><h1>{escape(h1)}</h1><p class="page-updated">Cập nhật lần cuối: <time datetime="{TODAY}">{DISPLAY_DATE}</time></p></header>', figure(0)]
faq_mode = faq_open = toc_added = False
list_tag = None
for i, (kind, text, content) in enumerate(items):
    if kind == 'h1':
        continue
    if kind == 'h2':
        if faq_open:
            rendered.append('</div></details>'); faq_open = False
        if not toc_added:
            rendered.append(toc_html); toc_added = True
        if list_tag:
            rendered.append(f'</{list_tag}>'); list_tag = None
        faq_mode = 'câu hỏi thường gặp' in text.lower()
        rendered.append(f'<h2 id="{anchors[i]}">{content}</h2>')
        if text == 'Thông tin thương hiệu và thông tin đơn vị vận hành':
            rendered.append(figure(1))
        if text.startswith('Xử lý khi thông tin đối chiếu chưa thống nhất'):
            rendered.append(figure(2))
    elif kind == 'h3' and faq_mode:
        if faq_open:
            rendered.append('</div></details>')
        if list_tag:
            rendered.append(f'</{list_tag}>'); list_tag = None
        rendered.append(f'<details class="faq-item" id="{anchors[i]}"><summary>{content}</summary><div class="faq-answer">')
        faq_open = True
    elif kind == 'h3':
        if list_tag:
            rendered.append(f'</{list_tag}>'); list_tag = None
        rendered.append(f'<h3 id="{anchors[i]}">{content}</h3>')
    elif kind in ('list', 'ordered'):
        target_tag = 'ol' if kind == 'ordered' else 'ul'
        if list_tag != target_tag:
            if list_tag:
                rendered.append(f'</{list_tag}>')
            rendered.append(f'<{target_tag} class="doc-list">')
            list_tag = target_tag
        rendered.append(f'<li>{content}</li>')
    elif kind == 'quote':
        if list_tag:
            rendered.append(f'</{list_tag}>'); list_tag = None
        rendered.append(f'<blockquote>{content}</blockquote>')
    elif kind == 'table':
        if list_tag:
            rendered.append(f'</{list_tag}>'); list_tag = None
        rendered.append(content)
    else:
        if list_tag:
            rendered.append(f'</{list_tag}>'); list_tag = None
        if text.startswith('Tình huống minh họa:'):
            rendered.append(f'<blockquote>{content}</blockquote>')
        else:
            rendered.append(f'<p>{content}</p>')
if list_tag:
    rendered.append(f'</{list_tag}>')
if faq_open:
    rendered.append('</div></details>')

faq_items, question, answer, in_faq = [], None, [], False
for kind, text, content in items:
    if kind == 'h2':
        if in_faq:
            break
        in_faq = 'câu hỏi thường gặp' in text.lower()
    elif in_faq and kind == 'h3':
        if question:
            faq_items.append({'@type':'Question','name':question,'acceptedAnswer':{'@type':'Answer','text':' '.join(answer)}})
        question, answer = text, []
    elif in_faq and question and kind == 'p':
        answer.append(re.sub(r'<[^>]+>', '', content))
if question:
    faq_items.append({'@type':'Question','name':question,'acceptedAnswer':{'@type':'Answer','text':' '.join(answer)}})

header = (ROOT / 'templates/header.html').read_text(encoding='utf-8')
footer = (ROOT / 'templates/footer.html').read_text(encoding='utf-8')
telegram = '<a class="telegram-float" href="https://t.me/vn123apps" target="_blank" rel="nofollow noopener noreferrer" aria-label="Liên hệ KWIN qua Telegram" title="Liên hệ KWIN qua Telegram"><img src="assets/telegream.png" alt="Telegram KWIN" title="Liên hệ KWIN qua Telegram" data-subject="Biểu tượng Telegram hỗ trợ KWIN"></a>'
canonical = f'https://kwingame.co.com/{slug}'
article_schema = {'@context':'https://schema.org','@type':'Article','headline':h1,'description':description,'image':['https://kwingame.co.com/assets/'+image_files[0]],'datePublished':PUBLISHED,'dateModified':TODAY,'inLanguage':'vi-VN','mainEntityOfPage':canonical,'publisher':{'@type':'Organization','name':'KWIN','url':'https://kwingame.co.com/'}}
faq_schema = {'@context':'https://schema.org','@type':'FAQPage','mainEntity':faq_items}
schema = ''.join(f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>' for obj in (article_schema, faq_schema))
page = f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><script>if(location.protocol!=="file:"){{document.write('<base href="/">')}}</script><title>{escape(title)}</title><meta name="description" content="{escape(description, quote=True)}"><meta name="robots" content="follow, index, max-snippet:-1, max-video-preview:-1, max-image-preview:large"><link rel="canonical" href="{canonical}"><meta name="theme-color" content="#8c2bbf"><link rel="icon" href="assets/favicon-48x48.webp" type="image/webp"><meta property="og:locale" content="vi_VN"><meta property="og:type" content="article"><meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:description" content="{escape(description, quote=True)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="KWIN"><meta property="og:image" content="https://kwingame.co.com/assets/{image_files[0]}"><meta property="og:image:alt" content="{escape(images[0][1], quote=True)}"><meta property="article:published_time" content="{PUBLISHED}"><meta property="article:modified_time" content="{TODAY}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(title, quote=True)}"><meta name="twitter:description" content="{escape(description, quote=True)}"><meta name="twitter:image" content="https://kwingame.co.com/assets/{image_files[0]}"><link rel="stylesheet" href="assets/site.min.css?v=20261217-article-tables"><script defer src="assets/site.js?v=20261231-faq-anchors"></script>{schema}</head><body>{header}<main class="content-wrap"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">KWIN</a><span aria-hidden="true">›</span><a href="/gioi-thieu">Giới Thiệu KWIN</a><span aria-hidden="true">›</span><span aria-current="page">KWIN Official</span></nav><div class="blog-layout"><article>{''.join(rendered)}</article></div></main>{footer}{telegram}</body></html>'''
(ROOT / f'{slug}.html').write_text(page, encoding='utf-8')
route = ROOT / slug
route.mkdir(exist_ok=True)
route_html = page.replace('if(location.protocol!=="file:"){document.write(\'<base href="/">\')}', 'if(location.protocol==="file:"){document.write(\'<base href="../">\')}else{document.write(\'<base href="/">\')}')
(route / 'index.html').write_text(route_html, encoding='utf-8')

# Add a dated article card to Tin Tức; archive sync will put it in date order.
card = f'''<div class="blog-post-card" data-blog-post="{slug}"><a class="blog-post-image" href="/{slug}"><img src="assets/{image_files[0]}" alt="{escape(images[0][1], quote=True)}" title="{escape(images[0][2], quote=True)}" data-subject="{escape(images[0][3], quote=True)}" loading="lazy"></a><div><p class="page-updated">Cập nhật: {DISPLAY_DATE}</p><h3><a href="/{slug}">{escape(title)}</a></h3><p>{escape(description)}</p><a class="blog-read-more" href="/{slug}">Đọc bài viết <span aria-hidden="true">→</span></a></div></div>'''
for path in (ROOT / 'tin-tuc.html', ROOT / 'tin-tuc/index.html'):
    archive = path.read_text(encoding='utf-8')
    section = re.search(r'<section class="blog-post-list[^>]*>.*?</section>', archive, re.S)
    if not section:
        raise RuntimeError(f'News archive section missing from {path}')
    section_html = section.group(0)
    section_html = re.sub(rf'<div class="blog-post-card" data-blog-post="{re.escape(slug)}">.*?</div></div>', '', section_html, flags=re.S)
    section_html = re.sub(r'(<h2\b[^>]*>.*?</h2>)', lambda m: m.group(1) + card, section_html, count=1, flags=re.S)
    archive = archive[:section.start()] + section_html + archive[section.end():]
    path.write_text(archive, encoding='utf-8')

# Add the clean route before the site's catch-all 404 rule.
redirects = ROOT / '_redirects'
rules = [line for line in redirects.read_text(encoding='utf-8').splitlines() if not (line.startswith(f'/{slug} ') or line.startswith(f'/{slug}/ '))]
fallback = next((i for i, line in enumerate(rules) if line.startswith('/* ')), len(rules))
rules[fallback:fallback] = [f'/{slug}/ /{slug}/index.html 200', f'/{slug} /{slug}/index.html 200']
redirects.write_text('\n'.join(rules) + '\n', encoding='utf-8')

# Keep only one sitemap entry and mark it with the article's real publication date.
sitemap = ROOT / 'sitemap.xml'
xml = sitemap.read_text(encoding='utf-8')
xml = re.sub(rf'\s*<url>\s*<loc>https://kwingame\.co\.com/{re.escape(slug)}</loc>.*?</url>', '', xml, flags=re.S)
xml = xml.replace('</urlset>', f'  <url><loc>{canonical}</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>\n</urlset>')
sitemap.write_text(xml, encoding='utf-8')

# Refresh archive order, latest carousel, and the latest-article sidebar.
runpy.run_path(str(ROOT / 'tools' / 'sync_blog_archive.py'))
runpy.run_path(str(ROOT / 'tools' / 'sync_blog_carousel.py'))
runpy.run_path(str(ROOT / 'tools' / 'sync_blog_sidebar.py'))
print(f'Built {slug} from the original DOCX, updated Tin Tức, carousel, sidebar, route, and sitemap ({TODAY}).')
