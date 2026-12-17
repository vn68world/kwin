from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from html import escape
import json, re
from docx_table import render_docx_table
from url_clean import clean_url

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / 'articles/meo-ban-ca.docx'
PUBLISHED = '2026-12-11'
MODIFIED = '2026-12-17'
DISPLAY_DATE = '17 tháng 12 năm 2026'
W = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
R = {'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'

with ZipFile(DOC) as z:
    doc = ET.fromstring(z.read('word/document.xml'))
    relroot = ET.fromstring(z.read('word/_rels/document.xml.rels'))
rels = {x.attrib['Id']:x.attrib.get('Target','') for x in relroot.findall(f'{{{REL}}}Relationship')}
paragraphs = doc.findall('.//w:body/w:p', W)
texts = [''.join(t.text or '' for t in p.findall('.//w:t', W)).strip() for p in paragraphs]

def labeled(prefix):
    for i, value in enumerate(texts):
        if value.startswith(prefix):
            return next((v for v in texts[i+1:] if v), '')
    return ''

title = labeled('3、title')
description = labeled('4、description')
h1 = 'Mẹo Bắn Cá: Cách Quan Sát Mục Tiêu Và Kiểm Soát Nhịp Chơi'
images = [
    ('meo-ban-ca-quan-sat-ca.webp','Quan sát hướng di chuyển của cá trong game Bắn Cá KWIN','Mẹo Bắn Cá KWIN: quan sát hướng di chuyển của cá','Quan sát hướng di chuyển của cá trong game Bắn Cá KWIN'),
    ('meo-ban-ca-quan-sat-boss.webp','Quan sát Boss và mục tiêu lớn trong game Bắn Cá KWIN','Mẹo Bắn Cá KWIN: theo dõi Boss trước khi ngắm bắn','Quan sát Boss và mục tiêu lớn trong game Bắn Cá KWIN'),
    ('meo-ban-ca-chon-vu-khi.webp','Lựa chọn vũ khí và kiểm soát đạn trong game Bắn Cá KWIN','Mẹo Bắn Cá KWIN: chọn vũ khí và phân bổ đạn','Lựa chọn vũ khí và kiểm soát đạn trong game Bắn Cá KWIN'),
]
for filename, *_ in images:
    if not (ROOT/'assets'/filename).is_file(): raise FileNotFoundError(filename)

def inline(p):
    out=[]
    for child in p:
        if child.tag.endswith('}r'):
            txt=''.join(t.text or '' for t in child.findall('.//w:t',W))
            if not txt: continue
            safe=escape(txt); props=child.find('w:rPr',W)
            if props is not None:
                if props.find('w:b',W) is not None: safe=f'<strong>{safe}</strong>'
                if props.find('w:i',W) is not None: safe=f'<em>{safe}</em>'
            out.append(safe)
        elif child.tag.endswith('}hyperlink'):
            rid=child.attrib.get(f'{{{R["r"]}}}id',''); href=clean_url(rels.get(rid,''))
            label=''.join(''.join(t.text or '' for t in r.findall('.//w:t',W)) for r in child.findall('w:r',W))
            if href.startswith('https://kwingame.co.com'):
                href=re.sub(r'\.html/?$','',href).rstrip('/')
                if href=='https://kwingame.co.com': href+='/'
                out.append(f'<a href="{escape(href,quote=True)}">{escape(label)}</a>')
            elif href: out.append(f'<a href="{escape(href,quote=True)}" rel="nofollow noopener noreferrer">{escape(label)}</a>')
            else: out.append(escape(label))
    return ''.join(out)

items=[]
in_article=False
for block in doc.find('w:body', W):
    if block.tag.endswith('}tbl'):
        if in_article:
            table_html=render_docx_table(block,W,inline)
            if table_html: items.append(('table','',table_html))
        continue
    if not block.tag.endswith('}p'): continue
    p=block
    txt=''.join(t.text or '' for t in p.findall('.//w:t',W)).strip()
    if not in_article:
        if '正文' in txt and '----' in txt: in_article=True
        continue
    if not txt: continue
    style=p.find('w:pPr/w:pStyle',W); style=style.attrib.get(f'{{{W["w"]}}}val','').lower() if style is not None else ''
    ppr=p.find('w:pPr',W); ind=ppr.find('w:ind',W) if ppr is not None else None
    left=int(ind.attrib.get(f'{{{W["w"]}}}left','0')) if ind is not None else 0
    right=int(ind.attrib.get(f'{{{W["w"]}}}right','0')) if ind is not None else 0
    is_list=ppr is not None and ppr.find('w:numPr',W) is not None
    border=ppr is not None and ppr.find('w:pBdr',W) is not None
    if style.startswith('heading1'): kind='h1'
    elif style.startswith('heading2'): kind='h2'
    elif style.startswith(('heading3','heading4')): kind='h3'
    elif border or left>=400 or right>=400 or 'quote' in style: kind='quote'
    else: kind='list' if is_list else 'p'
    items.append((kind,txt,inline(p)))

# Heading anchors and collapsible article contents list.
anchors={}; toc=[]; faq_section=False
for i,(kind,txt,_) in enumerate(items):
    if kind=='h2': faq_section='câu hỏi thường gặp' in txt.lower()
    if kind=='h2' or (kind=='h3' and not faq_section):
        anchor=f'article-section-{len(toc)+1}'; anchors[i]=anchor; toc.append((kind,anchor,txt))
toc_html='<details class="article-toc"><summary>Mục lục bài viết</summary><nav aria-label="Mục lục bài viết"><ol>'+''.join(f'<li class="toc-level-{2 if k=="h2" else 3}"><a href="#{a}">{escape(t)}</a></li>' for k,a,t in toc)+'</ol></nav></details>'

def figure(index):
    filename,alt,imgtitle,subject=images[index]
    return f'<figure class="article-figure"><img src="assets/{filename}" alt="{escape(alt,quote=True)}" title="{escape(imgtitle,quote=True)}" data-subject="{escape(subject,quote=True)}" loading="lazy"><figcaption>{escape(subject)}</figcaption></figure>'

body=[f'<header class="article-heading"><h1>{escape(h1)}</h1><p class="page-updated">Ngày đăng: <time datetime="{PUBLISHED}">11 tháng 12 năm 2026</time></p></header>',figure(0)]
faq=False; toc_added=False; list_open=False; faq_open=False
for i,(kind,txt,html) in enumerate(items):
    if kind=='h1': continue
    if kind=='h2':
        if faq_open: body.append('</div></details>'); faq_open=False
        if not toc_added: body.append(toc_html); toc_added=True
        if list_open: body.append('</ul>'); list_open=False
        faq='câu hỏi thường gặp' in txt.lower()
        body.append(f'<h2 id="{anchors[i]}">{html}</h2>')
        if 'Cách lựa chọn và kết hợp vũ khí' in txt: body.append(figure(1))
        if 'Những sai lầm cần tránh' in txt: body.append(figure(2))
    elif kind=='h3' and faq:
        if faq_open: body.append('</div></details>')
        if list_open: body.append('</ul>'); list_open=False
        body.append(f'<details class="faq-item"><summary>{html}</summary><div class="faq-answer">')
        faq_open=True
    elif kind=='h3':
        if list_open: body.append('</ul>'); list_open=False
        body.append(f'<h3 id="{anchors[i]}">{html}</h3>')
    elif kind=='list':
        if not list_open: body.append('<ul class="doc-list">'); list_open=True
        body.append(f'<li>{html}</li>')
    elif kind=='quote':
        if list_open: body.append('</ul>'); list_open=False
        body.append(f'<blockquote>{html}</blockquote>')
    elif kind=='table':
        if list_open: body.append('</ul>'); list_open=False
        body.append(html)
    else:
        if list_open: body.append('</ul>'); list_open=False
        if txt.startswith('Tình huống thực tế:'):
            body.append(f'<blockquote>{html}</blockquote>')
        else:
            body.append(f'<p>{html}</p>')
if list_open: body.append('</ul>')
if faq_open: body.append('</div></details>')
rendered=''.join(body)

faq_items=[]; question=None; answer=[]; in_faq=False
for kind,txt,_ in items:
    if kind=='h2':
        if in_faq: break
        in_faq='câu hỏi thường gặp' in txt.lower()
    elif in_faq and kind=='h3':
        if question: faq_items.append({'@type':'Question','name':question,'acceptedAnswer':{'@type':'Answer','text':' '.join(answer)}})
        question=txt; answer=[]
    elif in_faq and question and kind=='p': answer.append(txt)
if question: faq_items.append({'@type':'Question','name':question,'acceptedAnswer':{'@type':'Answer','text':' '.join(answer)}})

header=(ROOT/'templates/header.html').read_text(); footer=(ROOT/'templates/footer.html').read_text()
telegram='<a class="telegram-float" href="https://t.me/vn123apps" target="_blank" rel="nofollow noopener noreferrer" aria-label="Liên hệ KWIN qua Telegram" title="Liên hệ KWIN qua Telegram"><img src="assets/telegream.png" alt="Telegram KWIN" title="Liên hệ KWIN qua Telegram" data-subject="Biểu tượng Telegram hỗ trợ KWIN"></a>'
canonical='https://kwingame.co.com/meo-ban-ca'
article_schema={'@context':'https://schema.org','@type':'Article','headline':h1,'description':description,'image':['https://kwingame.co.com/assets/'+images[0][0]],'datePublished':PUBLISHED,'dateModified':MODIFIED,'inLanguage':'vi-VN','mainEntityOfPage':canonical,'publisher':{'@type':'Organization','name':'KWIN','url':'https://kwingame.co.com/'}}
faq_schema={'@context':'https://schema.org','@type':'FAQPage','mainEntity':faq_items}
schema=''.join(f'<script type="application/ld+json">{json.dumps(obj,ensure_ascii=False)}</script>' for obj in (article_schema,faq_schema))
page=f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><script>if(location.protocol!=="file:"){{document.write('<base href="/">')}}</script><title>{escape(title)}</title><meta name="description" content="{escape(description,quote=True)}"><meta name="robots" content="follow, index, max-snippet:-1, max-video-preview:-1, max-image-preview:large"><link rel="canonical" href="{canonical}"><meta name="theme-color" content="#8c2bbf"><link rel="icon" href="assets/favicon-48x48.webp" type="image/webp"><meta property="og:locale" content="vi_VN"><meta property="og:type" content="article"><meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(description,quote=True)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="KWIN"><meta property="og:image" content="https://kwingame.co.com/assets/{images[0][0]}"><meta property="og:image:alt" content="{escape(images[0][1],quote=True)}"><meta property="article:published_time" content="{PUBLISHED}"><meta property="article:modified_time" content="{MODIFIED}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(title,quote=True)}"><meta name="twitter:description" content="{escape(description,quote=True)}"><meta name="twitter:image" content="https://kwingame.co.com/assets/{images[0][0]}"><link rel="stylesheet" href="assets/site.min.css?v=20261217-article-tables"><script defer src="assets/site.js?v=20261217-article-tables"></script>{schema}</head><body>{header}<main class="content-wrap"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">KWIN</a><span aria-hidden="true">›</span><a href="/ban-ca">Bắn Cá KWIN</a><span aria-hidden="true">›</span><span>Mẹo Bắn Cá</span></nav><div class="blog-layout"><article>{rendered}</article></div></main>{footer}{telegram}</body></html>'''
(ROOT/'meo-ban-ca.html').write_text(page,encoding='utf-8')
route=ROOT/'meo-ban-ca';route.mkdir(exist_ok=True)
route_html=page.replace('if(location.protocol!=="file:"){document.write(\'<base href="/">\')}', 'if(location.protocol==="file:"){document.write(\'<base href="../">\')}else{document.write(\'<base href="/">\')}')
(route/'index.html').write_text(route_html,encoding='utf-8')

# Tin Tức keeps existing cards and adds this child post at the beginning.
tin_path=ROOT/'tin-tuc.html'; tin=tin_path.read_text(encoding='utf-8')
card=f'''<div class="blog-post-card" data-blog-post="meo-ban-ca"><a class="blog-post-image" href="/meo-ban-ca"><img src="assets/{images[0][0]}" alt="{escape(images[0][1],quote=True)}" title="{escape(images[0][2],quote=True)}" data-subject="{escape(images[0][3],quote=True)}" loading="lazy"></a><div><p class="page-updated">Cập nhật: {DISPLAY_DATE}</p><h3><a href="/meo-ban-ca">{escape(h1)}</a></h3><p>{escape(description)}</p><a class="blog-read-more" href="/meo-ban-ca">Đọc bài viết <span aria-hidden="true">→</span></a></div></div>'''
section_match=re.search(r'<section class="blog-post-list".*?</section>',tin,re.S)
if section_match:
    section=section_match.group(0)
    section=section.replace('class="blog-post-list"','class="blog-post-list blog-archive-grid"',1)
    section=re.sub(r'<div class="blog-post-card" data-blog-post="meo-ban-ca">.*?</div></div>','',section,flags=re.S)
    section=re.sub(r'(<h2[^>]*>.*?</h2>)',r'\1'+card,section,count=1,flags=re.S)
    tin=tin[:section_match.start()]+section+tin[section_match.end():]
else:
    tin=tin.replace('</article>','<section class="blog-post-list" aria-labelledby="blog-posts-title"><h2 id="blog-posts-title">Bài viết mới</h2>'+card+'</section></article>',1)
tin_path.write_text(tin,encoding='utf-8')
tin_route=ROOT/'tin-tuc';tin_route.mkdir(exist_ok=True)
base_script='''<script>if(location.protocol==="file:"){document.write('<base href="../">')}else{document.write('<base href="/">')}</script>'''
(tin_route/'index.html').write_text(tin.replace('<head>','<head>'+base_script,1),encoding='utf-8')

# Register clean URL and sitemap entry.
sitemap=ROOT/'sitemap.xml'; xml=sitemap.read_text(encoding='utf-8')
if canonical not in xml: xml=xml.replace('</urlset>',f'  <url><loc>{canonical}</loc><lastmod>{PUBLISHED}</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>\n</urlset>')
xml=re.sub(r'(<loc>'+re.escape(canonical)+r'</loc><lastmod>)[^<]+', lambda m: m.group(1)+MODIFIED, xml)
sitemap.write_text(xml,encoding='utf-8')
redirects=ROOT/'_redirects'; lines=redirects.read_text(encoding='utf-8').splitlines()
lines=[line for line in lines if not line.startswith('/meo-ban-ca')]
pos=next((i for i,line in enumerate(lines) if line.startswith('/* ')),len(lines))
lines[pos:pos]=['/meo-ban-ca/ /meo-ban-ca/index.html 200','/meo-ban-ca /meo-ban-ca/index.html 200']
redirects.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('Created meo-ban-ca article, Tin Tức card, clean route, and sitemap entry.')

import runpy
runpy.run_path(str(ROOT / 'tools' / 'sync_blog_archive.py'))
runpy.run_path(str(ROOT / 'tools' / 'sync_blog_sidebar.py'))
runpy.run_path(str(ROOT / 'tools' / 'sync_blog_carousel.py'))
