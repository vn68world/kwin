from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from html import escape
import json, re

ROOT = Path(__file__).parent
DOC = ROOT / 'articles/top-game-bai-doi-thuong.docx'
TODAY = '2026-12-02'
DISPLAY_DATE = '2 tháng 12 năm 2026'
W = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
R = {'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'

with ZipFile(DOC) as z:
    doc = ET.fromstring(z.read('word/document.xml'))
    relroot = ET.fromstring(z.read('word/_rels/document.xml.rels'))
rels = {x.attrib['Id']: x.attrib.get('Target', '') for x in relroot.findall(f'{{{REL}}}Relationship')}
paras = doc.findall('.//w:body/w:p', W)
texts = [''.join(t.text or '' for t in p.findall('.//w:t', W)).strip() for p in paras]

def after_label(prefix):
    for i, value in enumerate(texts):
        if value.startswith(prefix):
            return next((x for x in texts[i+1:] if x), '')
    return ''

title = after_label('3、title')
description = after_label('4、description')
images = [
    ('top-game-bai-doi-thuong-tieu-chi-danh-gia.webp', 'Top Game Bài Đổi Thưởng và tiêu chí đánh giá khách quan'),
    ('top-game-bai-doi-thuong-kiem-tra-luat-choi.webp', 'Top Game Bài Đổi Thưởng: kiểm tra luật chơi từng phiên bản'),
    ('top-game-bai-doi-thuong-tra-cuu-thong-tin.webp', 'Top Game Bài Đổi Thưởng: tra cứu thông tin trên điện thoại'),
]
for filename, _ in images:
    if not (ROOT / 'assets' / filename).is_file():
        raise FileNotFoundError(ROOT / 'assets' / filename)

def inline(p):
    out = []
    for child in p:
        if child.tag.endswith('}r'):
            text = ''.join(t.text or '' for t in child.findall('.//w:t', W))
            if not text:
                continue
            safe = escape(text)
            prop = child.find('w:rPr', W)
            if prop is not None:
                if prop.find('w:b', W) is not None: safe = f'<strong>{safe}</strong>'
                if prop.find('w:i', W) is not None: safe = f'<em>{safe}</em>'
            out.append(safe)
        elif child.tag.endswith('}hyperlink'):
            rid = child.attrib.get(f'{{{R["r"]}}}id', '')
            href = rels.get(rid, '')
            label = ''.join(''.join(t.text or '' for t in r.findall('.//w:t', W)) for r in child.findall('w:r', W))
            if href.startswith('https://kwingame.co.com'):
                href = re.sub(r'\.html/?$', '', href).rstrip('/')
                if href == 'https://kwingame.co.com': href += '/'
                out.append(f'<a href="{escape(href, quote=True)}">{escape(label)}</a>')
            elif href:
                out.append(f'<a href="{escape(href, quote=True)}" rel="nofollow noopener noreferrer">{escape(label)}</a>')
            else:
                out.append(escape(label))
    return ''.join(out)

start = next(i for i, t in enumerate(texts) if '正文' in t and '----' in t) + 1
body_paras = paras[start:]
items = []
for p in body_paras:
    text = ''.join(t.text or '' for t in p.findall('.//w:t', W)).strip()
    if not text: continue
    style = p.find('w:pPr/w:pStyle', W)
    style = style.attrib.get(f'{{{W["w"]}}}val', '') if style is not None else ''
    if style.lower().startswith('heading2'): kind = 'h2'
    elif style.lower().startswith(('heading3', 'heading4')): kind = 'h3'
    elif style.lower().startswith('heading1'): continue
    else:
        ppr = p.find('w:pPr', W)
        indent = ppr.find('w:ind', W) if ppr is not None else None
        left = int(indent.attrib.get(f'{{{W["w"]}}}left', '0')) if indent is not None else 0
        right = int(indent.attrib.get(f'{{{W["w"]}}}right', '0')) if indent is not None else 0
        has_border = ppr is not None and ppr.find('w:pBdr', W) is not None
        kind = 'quote' if has_border or left >= 400 or right >= 400 or 'quote' in style.lower() else 'p'
    items.append((kind, text, inline(p)))

heading = 'Cách Đánh Giá Top Game Bài Đổi Thưởng Và Kiểm Chứng Thông Tin'
anchors, toc = {}, []
faq_mode = False
for i, (kind, text, _) in enumerate(items):
    if kind == 'h2':
        faq_mode = 'câu hỏi thường gặp' in text.lower()
    if kind in ('h2', 'h3') and not (faq_mode and kind == 'h3'):
        anchor = f'article-section-{len(toc)+1}'
        anchors[i] = anchor
        toc.append((kind, anchor, text))
toc_markup = '<details class="article-toc"><summary>Mục lục bài viết</summary><nav aria-label="Mục lục bài viết"><ol>' + ''.join(
    f'<li class="toc-level-{2 if kind == "h2" else 3}"><a href="#{anchor}">{escape(text)}</a></li>' for kind, anchor, text in toc
) + '</ol></nav></details>'

def figure(index):
    filename, subject = images[index]
    return f'<figure class="article-figure"><img src="assets/{filename}" alt="{escape(subject, quote=True)}" title="{escape(subject, quote=True)}" data-subject="{escape(subject, quote=True)}" loading="lazy"><figcaption>{escape(subject)}</figcaption></figure>'

rendered = [f'<header class="article-heading"><h1>{escape(heading)}</h1><p class="page-updated">Cập nhật lần cuối: <time datetime="{TODAY}">{DISPLAY_DATE}</time></p></header>', figure(0)]
faq_mode = False
faq_open = False
toc_added = False
for i, (kind, text, content) in enumerate(items):
    if kind == 'h2':
        if not toc_added:
            rendered.append(toc_markup); toc_added = True
        if faq_open: rendered.append('</div></details>'); faq_open = False
        faq_mode = 'câu hỏi thường gặp' in text.lower()
        rendered.append(f'<h2 id="{anchors[i]}">{content}</h2>')
        if text == 'Các Dòng Game Bài Phổ Biến Và Đặc Điểm Riêng Cần Biết': rendered.append(figure(1))
        if text == 'Lưu Ý Về Pháp Lý, Tài Khoản Và Trải Nghiệm Có Trách Nhiệm': rendered.append(figure(2))
    elif kind == 'h3' and faq_mode:
        if faq_open: rendered.append('</div></details>')
        rendered.append(f'<details class="faq-item"><summary>{content}</summary><div class="faq-answer">')
        faq_open = True
    elif kind == 'h3':
        rendered.append(f'<h3 id="{anchors[i]}">{content}</h3>')
    elif kind == 'quote':
        rendered.append(f'<blockquote>{content}</blockquote>')
    else:
        rendered.append(f'<p>{content}</p>')
if faq_open: rendered.append('</div></details>')

faq_items=[]; in_faq=False; question=None; answer=[]
for kind, text, _ in items:
    if kind == 'h2':
        if in_faq: break
        in_faq = 'câu hỏi thường gặp' in text.lower()
    elif in_faq and kind == 'h3':
        if question: faq_items.append({'@type':'Question','name':question,'acceptedAnswer':{'@type':'Answer','text':' '.join(answer)}})
        question = re.sub(r'^\d+\.\s*', '', text); answer=[]
    elif in_faq and kind == 'p' and question:
        answer.append(re.sub(r'<[^>]+>', '', _))
if question: faq_items.append({'@type':'Question','name':question,'acceptedAnswer':{'@type':'Answer','text':' '.join(answer)}})

canonical = 'https://kwingame.co.com/top-game-bai-doi-thuong'
article_schema = {'@context':'https://schema.org','@type':'Article','headline':heading,'description':description,'image':['https://kwingame.co.com/assets/'+images[0][0]],'datePublished':TODAY,'dateModified':TODAY,'inLanguage':'vi-VN','mainEntityOfPage':canonical,'publisher':{'@type':'Organization','name':'KWIN','url':'https://kwingame.co.com/'}}
faq_schema = {'@context':'https://schema.org','@type':'FAQPage','mainEntity':faq_items}
schema = ''.join(f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>' for obj in (article_schema, faq_schema))
header = (ROOT/'templates/header.html').read_text(encoding='utf-8')
footer = (ROOT/'templates/footer.html').read_text(encoding='utf-8')
telegram = '<a class="telegram-float" href="https://t.me/vn123apps" target="_blank" rel="nofollow noopener noreferrer" aria-label="Liên hệ KWIN qua Telegram" title="Liên hệ KWIN qua Telegram"><img src="assets/telegream.png" alt="Telegram KWIN" title="Liên hệ KWIN qua Telegram" data-subject="Biểu tượng Telegram hỗ trợ KWIN"></a>'
head = f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title><meta name="description" content="{escape(description, quote=True)}"><meta name="robots" content="follow, index, max-snippet:-1, max-video-preview:-1, max-image-preview:large"><link rel="canonical" href="{canonical}"><meta name="theme-color" content="#8c2bbf"><link rel="icon" href="assets/favicon-48x48.webp" type="image/webp"><meta property="og:locale" content="vi_VN"><meta property="og:type" content="article"><meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:description" content="{escape(description, quote=True)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="KWIN"><meta property="og:image" content="https://kwingame.co.com/assets/{images[0][0]}"><meta property="og:image:alt" content="{escape(images[0][1], quote=True)}"><meta property="article:published_time" content="{TODAY}"><meta property="article:modified_time" content="{TODAY}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(title, quote=True)}"><meta name="twitter:description" content="{escape(description, quote=True)}"><meta name="twitter:image" content="https://kwingame.co.com/assets/{images[0][0]}"><link rel="stylesheet" href="assets/site.min.css?v=20261211-mobile-two-card-carousel"><script defer src="assets/site.js?v=20261211-mobile-two-card-carousel"></script>{schema}</head><body>{header}<main class="content-wrap"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">KWIN</a><span aria-hidden="true">›</span><a href="/game-bai">Game Bài KWIN</a><span aria-hidden="true">›</span><span>Top Game Bài Đổi Thưởng</span></nav><article>{''.join(rendered)}</article></main>{footer}{telegram}</body></html>'''
(ROOT/'top-game-bai-doi-thuong.html').write_text(head, encoding='utf-8')
route=ROOT/'top-game-bai-doi-thuong'; route.mkdir(exist_ok=True)
route_html=head.replace('<head>', '<head><script>if(location.protocol==="file:"){document.write(\'<base href="../">\')}else{document.write(\'<base href="/">\')}</script>', 1)
(route/'index.html').write_text(route_html, encoding='utf-8')

# Add the new article card to Tin Tức without changing its authored article copy.
card=f'''<div class="blog-post-card" data-blog-post="top-game-bai-doi-thuong"><a class="blog-post-image" href="/top-game-bai-doi-thuong"><img src="assets/{images[0][0]}" alt="{escape(images[0][1], quote=True)}" title="{escape(images[0][1], quote=True)}" data-subject="{escape(images[0][1], quote=True)}" loading="lazy"></a><div><p class="page-updated">Cập nhật: {DISPLAY_DATE}</p><h3><a href="/top-game-bai-doi-thuong">{escape(title)}</a></h3><p>{escape(description)}</p><a class="blog-read-more" href="/top-game-bai-doi-thuong">Đọc bài viết <span aria-hidden="true">→</span></a></div></div>'''
for filename in ('tin-tuc.html', 'tin-tuc/index.html'):
    path=ROOT/filename; html=path.read_text(encoding='utf-8')
    html=html.replace('class="blog-post-list"','class="blog-post-list blog-archive-grid"',1)
    if '/top-game-bai-doi-thuong' not in html:
        match=re.search(r'<section class="blog-post-list[^>]*>.*?</section>',html,re.S)
        if match:
            section=match.group(0)
            section=re.sub(r'<div class="blog-post-card" data-blog-post="top-game-bai-doi-thuong">.*?</div></div>','',section,flags=re.S)
            section=re.sub(r'(<h2[^>]*>.*?</h2>)',r'\1'+card,section,count=1,flags=re.S)
            html=html[:match.start()]+section+html[match.end():]
        else:
            html=html.replace('</article>','<section class="blog-post-list blog-archive-grid" aria-labelledby="blog-posts-title"><h2 id="blog-posts-title">Bài viết mới</h2>'+card+'</section></article>',1)
    path.write_text(html, encoding='utf-8')

# Keep the utility carousel sync from adding the site carousel to child blog posts.
sync=ROOT/'sync_blog_carousel.py'; script=sync.read_text(encoding='utf-8')
script=script.replace("BLOG_POSTS={'cach-nhan-code-tan-thu'}", "BLOG_POSTS={'cach-nhan-code-tan-thu', 'top-game-bai-doi-thuong'}")
sync.write_text(script, encoding='utf-8')

# Register the clean route and sitemap URL.
redirects=ROOT/'_redirects'; redirect_text=redirects.read_text(encoding='utf-8')
redirect_rules=[line for line in redirect_text.splitlines() if not (line.startswith('/top-game-bai-doi-thuong ') or line.startswith('/top-game-bai-doi-thuong/ '))]
fallback_index=next((i for i,line in enumerate(redirect_rules) if line.startswith('/* ')),len(redirect_rules))
redirect_rules[fallback_index:fallback_index]=[
    '/top-game-bai-doi-thuong/ /top-game-bai-doi-thuong/index.html 200',
    '/top-game-bai-doi-thuong /top-game-bai-doi-thuong/index.html 200',
]
redirects.write_text('\n'.join(redirect_rules)+'\n', encoding='utf-8')
sitemap=ROOT/'sitemap.xml'; xml=sitemap.read_text(encoding='utf-8')
if 'https://kwingame.co.com/top-game-bai-doi-thuong' not in xml:
    xml=xml.replace('</urlset>', '  <url><loc>https://kwingame.co.com/top-game-bai-doi-thuong</loc><lastmod>'+TODAY+'</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>\n</urlset>')
sitemap.write_text(xml, encoding='utf-8')
print('Built article, route, Tin Tức card, redirects, and sitemap entry.')

# Keep the generated child article in the shared blog layout.
import runpy
runpy.run_path(str(ROOT / 'sync_blog_archive.py'))
runpy.run_path(str(ROOT / 'update_page_dates.py'))
runpy.run_path(str(ROOT / 'sync_blog_sidebar.py'))
runpy.run_path(str(ROOT / 'sync_blog_carousel.py'))
