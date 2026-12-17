from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from html import escape
import json, re
from url_clean import clean_url

ROOT=Path(__file__).resolve().parent.parent
DOC=ROOT/'articles/cach-nhan-code-tan-thu.docx'
ASSETS=ROOT/'assets'
TODAY='2026-11-25'
DISPLAY_DATE='25 tháng 11 năm 2026'
W={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
R={'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
REL='http://schemas.openxmlformats.org/package/2006/relationships'

def read_docx():
    with ZipFile(DOC) as z:
        root=ET.fromstring(z.read('word/document.xml'))
        relroot=ET.fromstring(z.read('word/_rels/document.xml.rels'))
    rels={x.attrib['Id']:x.attrib.get('Target','') for x in relroot.findall(f'{{{REL}}}Relationship')}
    body=root.find('w:body',W)
    def run_html(run):
        text=''.join(t.text or '' for t in run.findall('.//w:t',W))
        if not text: return ''
        out=escape(text)
        props=run.find('w:rPr',W)
        if props is not None:
            if props.find('w:b',W) is not None: out=f'<strong>{out}</strong>'
            if props.find('w:i',W) is not None: out=f'<em>{out}</em>'
        return out
    def p_info(p):
        text=''.join(t.text or '' for t in p.findall('.//w:t',W)).strip()
        pstyle=p.find('w:pPr/w:pStyle',W)
        style=pstyle.attrib.get(f'{{{W["w"]}}}val','') if pstyle is not None else ''
        pp=p.find('w:pPr',W)
        is_list=pp is not None and pp.find('w:numPr',W) is not None
        ind=pp.find('w:ind',W) if pp is not None else None
        left=int(ind.attrib.get(f'{{{W["w"]}}}left','0')) if ind is not None else 0
        right=int(ind.attrib.get(f'{{{W["w"]}}}right','0')) if ind is not None else 0
        quote=bool(pp is not None and pp.find('w:pBdr',W) is not None) or (left>=400 and right>=400) or 'quote' in style.lower()
        parts=[]
        for child in p:
            if child.tag.endswith('}r'):
                parts.append(run_html(child))
            elif child.tag.endswith('}hyperlink'):
                rid=child.attrib.get(f'{{{R["r"]}}}id')
                href=clean_url(rels.get(rid,''))
                label=''.join(run_html(r) for r in child.findall('w:r',W))
                if href.startswith('https://kwingame.co.com'):
                    href=re.sub(r'\.html/?$', '', href).rstrip('/')
                    if href=='https://kwingame.co.com': href='https://kwingame.co.com/'
                    parts.append(f'<a href="{escape(href,quote=True)}">{label}</a>')
                elif href:
                    parts.append(f'<a href="{escape(href,quote=True)}" rel="nofollow noopener noreferrer">{label}</a>')
                else: parts.append(label)
        return text,style,''.join(parts),is_list,quote
    items=[];started=False
    for el in body:
        if el.tag.endswith('}p'):
            text,style,content,is_list,is_quote=p_info(el)
            if not started:
                if '正文' in text and '----' in text: started=True
                continue
            if not text: items.append(('blank','','',False,False));continue
            if style.lower().startswith('heading1'):
                items.append(('h1',text,content,False,False))
            elif style.lower().startswith('heading2'):
                items.append(('h2',text,content,False,False))
            elif style.lower().startswith(('heading3','heading4')):
                items.append(('h3',text,content,False,False))
            else: items.append(('p',text,content,is_list,is_quote))
    return items

items=read_docx()
# Read curated title/description and image metadata from the pre-body section directly from the DOCX.
with ZipFile(DOC) as z:
    doc=ET.fromstring(z.read('word/document.xml'))
texts=[''.join(t.text or '' for t in p.findall('.//w:t',W)).strip() for p in doc.findall('.//w:p',W)]

def value_after_label(pattern):
    for i,t in enumerate(texts):
        if re.match(pattern,t.strip(),re.I):
            return next((candidate for candidate in texts[i+1:] if candidate.strip()),'')
    return ''
title=value_after_label(r'^3[、.]\s*title') or 'Cách Nhận Code Tân Thủ KWIN: Nhận Mã Đúng Cách, Tránh Lỗi'
description=value_after_label(r'^4[、.]\s*description') or 'Chưa rõ điều kiện nhận mã hay vì sao code không dùng được? Tìm hiểu Cách Nhận Code Tân Thủ KWIN, cách nhập và kiểm tra trạng thái để tránh thao tác sai.'
imgs=[
 ('cach-nhan-code-tan-thu-kwin-trang-uu-dai.webp','Cách Nhận Code Tân Thủ KWIN trên trang chương trình ưu đãi','Hướng dẫn Cách Nhận Code Tân Thủ KWIN qua trang ưu đãi KWIN','Cách Nhận Code Tân Thủ KWIN trên trang chương trình ưu đãi'),
 ('cach-nhan-code-tan-thu-kwin-dieu-kien.webp','Điều kiện Cách Nhận Code Tân Thủ KWIN dành cho tài khoản mới','Cách Nhận Code Tân Thủ KWIN và kiểm tra trạng thái tài khoản','Điều kiện Cách Nhận Code Tân Thủ KWIN dành cho tài khoản mới'),
 ('cach-nhan-code-tan-thu-kwin-kiem-tra-trang-thai.webp','Kiểm tra Cách Nhận Code Tân Thủ KWIN sau khi gửi yêu cầu','Cách Nhận Code Tân Thủ KWIN và kiểm tra trạng thái tài khoản','Kiểm tra Cách Nhận Code Tân Thủ KWIN sau khi gửi yêu cầu'),
]
for name,*_ in imgs:
    if not (ASSETS/name).is_file(): raise FileNotFoundError(ASSETS/name)

def figure(i):
    src,alt,imtitle,subject=imgs[i]
    return f'<figure class="article-figure"><img src="assets/{src}" alt="{escape(alt,quote=True)}" title="{escape(imtitle,quote=True)}" data-subject="{escape(subject,quote=True)}" loading="lazy"><figcaption>{escape(subject)}</figcaption></figure>'
body=[];used=set();h1='Cách Nhận Code Tân Thủ KWIN – Điều Kiện, Các Bước Và Cách Kiểm Tra'
body.append(f'<header class="article-heading"><h1>{escape(h1)}</h1><p class="page-updated">Cập nhật lần cuối: {DISPLAY_DATE}</p></header>')
body.append(figure(0));used.add(0)
heading_ids={};toc_entries=[];toc_faq=False;heading_number=0
for item_index,(item_type,item_text,*_) in enumerate(items):
    if item_type=='h2':
        heading_number+=1;anchor=f'article-section-{heading_number}'
        heading_ids[item_index]=anchor;toc_entries.append((2,anchor,item_text))
        toc_faq='câu hỏi thường gặp' in item_text.lower()
    elif item_type=='h3' and not toc_faq:
        heading_number+=1;anchor=f'article-section-{heading_number}'
        heading_ids[item_index]=anchor;toc_entries.append((3,anchor,item_text))
toc_links=''.join(f'<li class="toc-level-{level}"><a href="#{anchor}">{escape(label)}</a></li>' for level,anchor,label in toc_entries)
toc_markup=f'<details class="article-toc"><summary>Mục lục bài viết</summary><nav aria-label="Mục lục bài viết"><ol>{toc_links}</ol></nav></details>' if toc_entries else ''
toc_inserted=False
faq_active=False;faq_open=False;list_open=False;para_index=0

def close_list():
    global list_open
    if list_open: body.append('</ul>');list_open=False

def close_faq():
    global faq_open
    close_list()
    if faq_open: body.append('</div></details>');faq_open=False

for item_index,(typ,text,content,is_list,is_quote) in enumerate(items):
    if typ=='h1': continue
    if typ=='blank': continue
    if typ=='h2':
        if not toc_inserted and toc_markup:
            close_list();body.append(toc_markup);toc_inserted=True
        close_faq();close_list();faq_active='câu hỏi thường gặp' in text.lower();body.append(f'<h2 id="{heading_ids[item_index]}">{content}</h2>');continue
    if typ=='h3' and faq_active:
        close_faq();body.append(f'<details class="faq-item"><summary>{content}</summary><div class="faq-answer">');faq_open=True;continue
    if typ=='h3':
        close_faq();close_list();body.append(f'<h3 id="{heading_ids[item_index]}">{content}</h3>');continue
    if is_list:
        if not list_open: body.append('<ul class="doc-list">');list_open=True
        body.append(f'<li>{content}</li>')
    elif is_quote:
        close_list();body.append(f'<blockquote>{content}</blockquote>')
    else:
        close_list();body.append(f'<p>{content}</p>')
    if faq_open:
        pass
    para_index+=1
    # The image placement heading recorded in the DOCX is absent from its body.
    # Place the condition and status illustrations with the closest matching sections.
    if typ=='p' and 'Các thông tin cần lưu ý thường gồm trạng thái tài khoản' in text and 1 not in used:
        close_list();body.append(figure(1));used.add(1)
    if typ=='p' and 'Tránh tin vào những lời hứa xử lý hộ' in text and 2 not in used:
        close_list();body.append(figure(2));used.add(2)
close_faq();close_list()
for i in range(len(imgs)):
    if i not in used: body.append(figure(i))

# Build FAQ JSON-LD from rendered FAQ headings and answers.
faq=[];faq_question=None;faq_answer=[];inside=False
for typ,text,content,is_list,is_quote in items:
    if typ=='h2':
        if inside: break
        inside='câu hỏi thường gặp' in text.lower()
    elif inside and typ=='h3':
        if faq_question: faq.append({'@type':'Question','name':faq_question,'acceptedAnswer':{'@type':'Answer','text':' '.join(faq_answer)}})
        faq_question=text;faq_answer=[]
    elif inside and typ=='p' and faq_question: faq_answer.append(text)
if faq_question: faq.append({'@type':'Question','name':faq_question,'acceptedAnswer':{'@type':'Answer','text':' '.join(faq_answer)}})

header=(ROOT/'templates/header.html').read_text()
footer=(ROOT/'templates/footer.html').read_text()
telegram='<a class="telegram-float" href="https://t.me/vn123apps" target="_blank" rel="nofollow noopener noreferrer" aria-label="Liên hệ KWIN qua Telegram" title="Liên hệ KWIN qua Telegram"><img src="assets/telegream.png" alt="Telegram KWIN" title="Liên hệ KWIN qua Telegram" data-subject="Biểu tượng Telegram hỗ trợ KWIN"></a>'
canonical='https://kwingame.co.com/cach-nhan-code-tan-thu'
article_schema={'@context':'https://schema.org','@type':'Article','headline':h1,'description':description,'image':['https://kwingame.co.com/assets/'+imgs[0][0]],'datePublished':TODAY,'dateModified':TODAY,'inLanguage':'vi-VN','mainEntityOfPage':canonical,'publisher':{'@type':'Organization','name':'KWIN','url':'https://kwingame.co.com/'}}
faq_schema={'@context':'https://schema.org','@type':'FAQPage','mainEntity':faq}
schema=''.join(f'<script type="application/ld+json">{json.dumps(obj,ensure_ascii=False)}</script>' for obj in (article_schema,faq_schema) if obj.get('mainEntity') or obj.get('@type')=='Article')
html_doc=f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><script>if(location.protocol!=="file:"){{document.write('<base href="/">')}}</script><title>{escape(title)}</title><meta name="description" content="{escape(description,quote=True)}"><meta name="robots" content="follow, index, max-snippet:-1, max-video-preview:-1, max-image-preview:large"><link rel="canonical" href="{canonical}"><meta name="theme-color" content="#8c2bbf"><link rel="icon" href="assets/favicon-48x48.webp" type="image/webp"><meta property="og:locale" content="vi_VN"><meta property="og:type" content="article"><meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(description,quote=True)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="KWIN"><meta property="og:image" content="https://kwingame.co.com/assets/{imgs[0][0]}"><meta property="og:image:alt" content="{escape(imgs[0][1],quote=True)}"><meta property="article:published_time" content="{TODAY}"><meta property="article:modified_time" content="{TODAY}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(title,quote=True)}"><meta name="twitter:description" content="{escape(description,quote=True)}"><meta name="twitter:image" content="https://kwingame.co.com/assets/{imgs[0][0]}"><link rel="stylesheet" href="assets/site.min.css?v=20261217-article-tables"><script defer src="assets/site.js?v=20261217-article-tables"></script>{schema}</head><body>{header}<main class="content-wrap"><nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">KWIN</a><span aria-hidden="true">›</span><a href="/khuyen-mai-kwin">Khuyến Mãi KWIN</a><span aria-hidden="true">›</span><span>Cách Nhận Code Tân Thủ</span></nav><article>{''.join(body)}</article></main>{footer}{telegram}</body></html>'''
(ROOT/'cach-nhan-code-tan-thu.html').write_text(html_doc,encoding='utf-8')
route=ROOT/'cach-nhan-code-tan-thu';route.mkdir(exist_ok=True)
route_doc=html_doc.replace("if(location.protocol!==\"file:\"){document.write('<base href=\"/\">')}", "if(location.protocol===\"file:\"){document.write('<base href=\"../\">')}else{document.write('<base href=\"/\">')}")
(route/'index.html').write_text(route_doc,encoding='utf-8')

# Add a clear blog card to the existing Tin Tức article while leaving its authored copy intact.
tin_path=ROOT/'tin-tuc.html';tin=tin_path.read_text()
card=f'''<div class="blog-post-card" data-blog-post="cach-nhan-code-tan-thu"><a class="blog-post-image" href="/cach-nhan-code-tan-thu"><img src="assets/{imgs[0][0]}" alt="{escape(imgs[0][1],quote=True)}" title="{escape(imgs[0][2],quote=True)}" data-subject="{escape(imgs[0][3],quote=True)}" loading="lazy"></a><div><p class="page-updated">Cập nhật: {DISPLAY_DATE}</p><h3><a href="/cach-nhan-code-tan-thu">{escape(h1)}</a></h3><p>{escape(description)}</p><a class="blog-read-more" href="/cach-nhan-code-tan-thu">Đọc bài viết <span aria-hidden="true">→</span></a></div></div>'''
if 'class="blog-post-list' in tin:
    match=re.search(r'<section class="blog-post-list[^>]*>.*?</section>',tin,re.S)
    section=match.group(0).replace('class="blog-post-list"','class="blog-post-list blog-archive-grid"',1)
    section=re.sub(r'<div class="blog-post-card" data-blog-post="cach-nhan-code-tan-thu">.*?</div></div>','',section,flags=re.S)
    section=re.sub(r'(<h2[^>]*>.*?</h2>)',r'\1'+card,section,count=1,flags=re.S)
    tin=tin[:match.start()]+section+tin[match.end():]
else:
    tin=tin.replace('</article>','<section class="blog-post-list blog-archive-grid" aria-labelledby="blog-posts-title"><h2 id="blog-posts-title">Bài viết mới</h2>'+card+'</section></article>',1)
tin=tin.replace('content="2026-08-25"','content="'+TODAY+'"')
tin=tin.replace('"dateModified":"2026-08-25"','"dateModified":"'+TODAY+'"')
tin=tin.replace('ngày 25 tháng 8 năm 2026',DISPLAY_DATE)
tin_path.write_text(tin,encoding='utf-8')
tin_route=ROOT/'tin-tuc';tin_route.mkdir(exist_ok=True)
base_script='''<script>if(location.protocol===\"file:\"){document.write('<base href=\"../\">')}else{document.write('<base href=\"/\">')}</script>'''
tin_route_html=tin.replace('<head>','<head>'+base_script,1)
(tin_route/'index.html').write_text(tin_route_html,encoding='utf-8')

css=ASSETS/'site.css'
css_text=css.read_text()
if '.blog-post-card{' not in css_text:
    css_text+='''
.blog-post-list{margin-top:36px;padding-top:28px;border-top:1px solid var(--line)}.blog-post-card{display:grid;grid-template-columns:minmax(180px,30%) minmax(0,1fr);gap:24px;align-items:center;margin:18px 0 0;padding:18px;border:1px solid var(--line);border-radius:16px;background:#fff;box-shadow:0 10px 24px rgba(71,31,96,.06)}.blog-post-image{display:block}.blog-post-image img{display:block;width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;border-radius:12px}.blog-post-card h3{margin:8px 0;font-size:clamp(19px,2.4vw,25px)}.blog-post-card h3 a,.blog-read-more{color:var(--purple-dark);text-decoration:none}.blog-post-card h3 a:hover,.blog-read-more:hover{color:#c02f84}.blog-post-card p{margin:8px 0}.blog-read-more{font-weight:800}@media(max-width:640px){.blog-post-card{grid-template-columns:1fr;gap:14px;padding:14px}}
'''
    css.write_text(css_text)

# Add a homepage carousel from the four most recently updated article pages.
posts=[
    {'title':h1,'url':'/cach-nhan-code-tan-thu','date':'25 tháng 11, 2026','excerpt':description,'image':imgs[0][0],'alt':imgs[0][1],'imgtitle':imgs[0][2],'subject':imgs[0][3]},
    {'title':'Miễn Trừ Trách Nhiệm KWIN: Phạm Vi Áp Dụng Và Lưu Ý Khi Truy Cập','url':'/mien-tru-trach-nhiem','date':'17 tháng 11, 2026','excerpt':'Tìm hiểu phạm vi nội dung, liên kết ngoài và những giới hạn trách nhiệm được nêu trên website KWIN.','image':'mien-tru-trach-nhiem-kwin-pham-vi.webp','alt':'Phạm vi miễn trừ trách nhiệm trên website KWIN','imgtitle':'Tìm hiểu phạm vi miễn trừ trách nhiệm KWIN','subject':'Thông tin phạm vi miễn trừ trách nhiệm KWIN'},
    {'title':'Chính Sách Bảo Mật KWIN – Cách Chúng Tôi Bảo Vệ Dữ Liệu Của Bạn','url':'/chinh-sach-bao-mat','date':'19 tháng 10, 2026','excerpt':'Tìm hiểu loại dữ liệu được tiếp nhận, mục đích sử dụng và các lưu ý về quyền riêng tư khi truy cập KWIN.','image':'chinh-sach-bao-mat-kwin-du-lieu-muc-dich.webp','alt':'Dữ liệu và mục đích xử lý trong chính sách bảo mật KWIN','imgtitle':'Chính sách bảo mật KWIN và mục đích xử lý dữ liệu','subject':'Thông tin dữ liệu trong chính sách bảo mật KWIN'},
    {'title':'Điều Khoản Điều Kiện Sử Dụng Website Chính Thức Của KWIN Việt Nam','url':'/dieu-khoan-dieu-kien','date':'1 tháng 10, 2026','excerpt':'Xem các điều khoản truy cập website, trách nhiệm người dùng và những quy định cần đọc trước khi sử dụng.','image':'dieu-khoan-dieu-kien-kwin-tong-quan.webp','alt':'Tổng quan điều khoản và điều kiện sử dụng website KWIN','imgtitle':'Điều khoản điều kiện sử dụng website KWIN','subject':'Thông tin điều khoản và điều kiện sử dụng KWIN'},
]
for post in posts:
    if not (ASSETS/post['image']).is_file(): raise FileNotFoundError(ASSETS/post['image'])
slides=''.join(
    f'<div class="blog-carousel-slide" role="group" aria-roledescription="slide" aria-label="Bài {i} trên 4"><a class="blog-carousel-image" href="{post["url"]}"><img src="assets/{post["image"]}" alt="{escape(post["alt"],quote=True)}" title="{escape(post["imgtitle"],quote=True)}" data-subject="{escape(post["subject"],quote=True)}" loading="lazy"></a><div class="blog-carousel-copy"><p class="blog-carousel-date">Cập nhật {post["date"]}</p><h3><a href="{post["url"]}">{escape(post["title"])}</a></h3><p>{escape(post["excerpt"])}</p><a class="blog-carousel-more" href="{post["url"]}">Đọc bài viết <span aria-hidden="true">→</span></a></div></div>'
    for i,post in enumerate(posts,1)
)
carousel=f'<section class="blog-carousel" id="latest-blog-posts" aria-roledescription="carousel" aria-label="Bốn bài viết mới nhất"><div class="blog-carousel-header"><div><p class="eyebrow">CẬP NHẬT MỚI</p><h2>Bài Viết Mới Nhất</h2></div></div><div class="blog-carousel-track" role="list">'+slides+'</div><div class="blog-carousel-controls"><button type="button" class="blog-carousel-prev" aria-label="Bài viết trước">‹</button><button type="button" class="blog-carousel-pause" aria-label="Tạm dừng tự động phát" aria-pressed="false">Ⅱ</button><button type="button" class="blog-carousel-next" aria-label="Bài viết tiếp theo">›</button></div></section>'
home=ROOT/'index.html';home_html=home.read_text()
home_html=re.sub(r'<section class="blog-carousel" id="latest-blog-posts".*?</section>','',home_html,count=1)
home_html=home_html.replace('</article>','</article>'+carousel,1)
home.write_text(home_html,encoding='utf-8')

css_text=css.read_text()
if '.blog-carousel{' not in css_text:
    css_text+='''
.blog-carousel{margin-top:46px;padding-top:32px;border-top:1px solid var(--line)}.blog-carousel-header{display:flex;align-items:end;justify-content:space-between;gap:20px;margin-bottom:20px}.blog-carousel-header .eyebrow{margin-bottom:4px}.blog-carousel-header h2{margin:0}.blog-carousel-controls{display:flex;gap:10px}.blog-carousel-controls button{width:42px;height:42px;border:1px solid var(--line);border-radius:50%;background:#fff;color:var(--purple);font-size:28px;line-height:1;cursor:pointer;transition:background .2s,color .2s,transform .2s}.blog-carousel-controls button:hover{background:var(--purple);color:#fff;transform:translateY(-2px)}.blog-carousel-track{position:relative;display:flex;gap:18px;overflow-x:auto;overscroll-behavior-inline:contain;scroll-snap-type:x mandatory;scrollbar-width:none;padding:2px 2px 16px}.blog-carousel-track::-webkit-scrollbar{display:none}.blog-carousel-slide{flex:0 0 calc((100% - 36px)/3);min-width:0;overflow:hidden;border:1px solid var(--line);border-radius:16px;background:#fff;box-shadow:0 10px 24px rgba(71,31,96,.06);scroll-snap-align:start}.blog-carousel-image,.blog-carousel-image img{display:block;width:100%}.blog-carousel-image img{height:auto;aspect-ratio:16/10;object-fit:cover}.blog-carousel-copy{padding:18px}.blog-carousel-date{margin:0 0 6px!important;color:var(--muted)!important;font-size:13px}.blog-carousel-copy h3{margin:0 0 9px;font-size:20px;line-height:1.4}.blog-carousel-copy h3 a,.blog-carousel-more{color:var(--purple-dark);text-decoration:none}.blog-carousel-copy h3 a:hover,.blog-carousel-more:hover{color:#c02f84}.blog-carousel-copy>p:not(.blog-carousel-date){margin:0 0 12px;color:#504858}.blog-carousel-more{font-weight:800}.blog-carousel-slide:focus-within{outline:3px solid #ed4d9180;outline-offset:2px}@media(max-width:850px){.blog-carousel-slide{flex-basis:calc((100% - 18px)/2)}}@media(max-width:560px){.blog-carousel{margin-top:34px;padding-top:24px}.blog-carousel-header{align-items:center}.blog-carousel-slide{flex-basis:88%}.blog-carousel-copy{padding:15px}.blog-carousel-copy h3{font-size:18px}}@media(prefers-reduced-motion:reduce){.blog-carousel-controls button{transition:none}}
'''
    css.write_text(css_text)
css_text=css.read_text()
if '.article-toc{' not in css_text:
    css_text+='''
.article-toc{margin:24px 0 30px;border:1px solid var(--line);border-radius:14px;background:#fbf7fd;overflow:hidden}.article-toc summary{position:relative;padding:13px 48px 13px 18px;color:var(--purple-dark);font-weight:800;cursor:pointer;list-style:none}.article-toc summary::-webkit-details-marker{display:none}.article-toc summary:after{content:"+";position:absolute;right:18px;top:50%;transform:translateY(-50%);font-size:23px;color:var(--pink);font-weight:500}.article-toc[open] summary{border-bottom:1px solid var(--line)}.article-toc[open] summary:after{content:"−"}.article-toc nav{padding:10px 18px 14px}.article-toc ol{margin:0;padding:0;list-style:none}.article-toc li{margin:5px 0}.article-toc li.toc-level-3{padding-left:20px;font-size:.94em}.article-toc a{color:var(--purple-dark);text-decoration:none}.article-toc a:hover{color:#c02f84;text-decoration:underline}
'''
    css.write_text(css_text)
css_text=css.read_text()
if '.blog-carousel-pause{' not in css_text:
    css_text+='''
.blog-carousel-slide{display:flex;flex-direction:column}.blog-carousel-image img{aspect-ratio:16/8;max-height:168px}.blog-carousel-copy{display:flex;flex:1;flex-direction:column;padding:14px}.blog-carousel-copy h3{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden}.blog-carousel-copy>p:not(.blog-carousel-date){display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3;overflow:hidden}.blog-carousel-more{margin-top:auto;padding-top:8px}.blog-carousel-controls{justify-content:center;gap:14px;margin-top:12px}.blog-carousel-controls button{width:46px;height:46px;display:grid;place-items:center;font-size:27px}.blog-carousel-pause{font-size:19px!important;border-radius:14px!important}@media(max-width:560px){.blog-carousel-image img{max-height:148px}.blog-carousel-copy{padding:13px}.blog-carousel-controls button{width:44px;height:44px}}
'''
    css.write_text(css_text)
js=ASSETS/'site.js';js_text=js.read_text()
if 'blog-carousel-clone' not in js_text:
    js_text+='''
document.addEventListener('DOMContentLoaded',function(){var carousel=document.querySelector('.blog-carousel');if(!carousel)return;var track=carousel.querySelector('.blog-carousel-track');var original=Array.prototype.slice.call(track.querySelectorAll('.blog-carousel-slide'));var count=original.length;if(!count)return;var pause=carousel.querySelector('.blog-carousel-pause');var reduceMotion=window.matchMedia('(prefers-reduced-motion: reduce)');var paused=false;var position=0;var settleTimer;var timer;original.slice(0,3).forEach(function(card){var clone=card.cloneNode(true);clone.classList.add('blog-carousel-clone');clone.setAttribute('aria-hidden','true');clone.querySelectorAll('a,button').forEach(function(el){el.setAttribute('tabindex','-1');});track.appendChild(clone);});function stepSize(){return original[0].getBoundingClientRect().width+(parseFloat(getComputedStyle(track).columnGap)||18);}function setPosition(next,behavior){position=next;track.scrollTo({left:Math.max(0,position*stepSize()),behavior:behavior||'smooth'});}function settle(){var index=Math.round(track.scrollLeft/stepSize());if(index>=count){track.scrollLeft=(index-count)*stepSize();index-=count;}position=Math.max(0,index);}track.addEventListener('scroll',function(){window.clearTimeout(settleTimer);settleTimer=window.setTimeout(settle,180);},{passive:true});function move(direction){if(direction>0){if(position>=count)position=0;setPosition(position+1,reduceMotion.matches?'auto':'smooth');}else if(position<=0){position=count;track.scrollLeft=count*stepSize();window.requestAnimationFrame(function(){setPosition(count-1,reduceMotion.matches?'auto':'smooth');});}else setPosition(position-1,reduceMotion.matches?'auto':'smooth');}function updatePause(){if(!pause)return;pause.textContent=paused?'▶':'Ⅱ';pause.setAttribute('aria-label',paused?'Tiếp tục tự động phát':'Tạm dừng tự động phát');pause.setAttribute('aria-pressed',String(paused));}function start(){if(!timer)timer=window.setInterval(function(){if(!paused&&!document.hidden)move(1);},4500);}if(pause)pause.addEventListener('click',function(){paused=!paused;updatePause();});var prev=carousel.querySelector('.blog-carousel-prev');var next=carousel.querySelector('.blog-carousel-next');if(prev)prev.addEventListener('click',function(){move(-1);});if(next)next.addEventListener('click',function(){move(1);});start();updatePause();});
'''
    js.write_text(js_text)
# Update sitemap and static clean-URL rewrites.
sitemap=ROOT/'sitemap.xml';sm=sitemap.read_text()
sm=re.sub(r'(<loc>https://kwingame\.co\.com/tin-tuc</loc><lastmod>)[^<]+',r'\g<1>'+TODAY,sm)
entry=f'  <url><loc>{canonical}</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>'
if canonical not in sm: sm=sm.replace('</urlset>',entry+'\n</urlset>')
sitemap.write_text(sm)
redir=ROOT/'_redirects';rules=redir.read_text().splitlines()
rules=[x for x in rules if not x.startswith('/cach-nhan-code-tan-thu')]
insert=next((i for i,x in enumerate(rules) if x.startswith('/* ')),len(rules))
rules[insert:insert]=['/cach-nhan-code-tan-thu/ /cach-nhan-code-tan-thu/index.html 200','/cach-nhan-code-tan-thu /cach-nhan-code-tan-thu/index.html 200']
redir.write_text('\n'.join(rules)+'\n')
print('Generated child article from unchanged DOCX and updated Tin Tức, sitemap, clean routes.')

# Keep shared latest-post modules in sync with the currently published blog set.
import runpy
runpy.run_path(str(ROOT / 'tools' / 'sync_blog_archive.py'))
runpy.run_path(str(ROOT / 'tools' / 'update_page_dates.py'))
runpy.run_path(str(ROOT / 'tools' / 'sync_blog_sidebar.py'))
runpy.run_path(str(ROOT / 'tools' / 'sync_blog_carousel.py'))
