# -*- coding: utf-8 -*-
from pathlib import Path
import html
import json
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from urllib.parse import urlparse, urlunparse
from url_clean import clean_url

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)

pages = [
 ('index.html','KWIN','KWIN – Cổng Game Giải Trí Trực Tuyến Hàng Đầu Việt Nam','Khám phá KWIN với game bài, bắn cá, nổ hũ, xổ số và đá gà. Trải nghiệm giải trí trực tuyến đa dạng, giao diện thân thiện và thông tin minh bạch.','home',''),
 ('game-bai.html','Game Bài','Game Bài KWIN – Trải Nghiệm Giải Trí Bài Đỉnh Cao','Khám phá game bài KWIN với nhiều lựa chọn giải trí quen thuộc, giao diện dễ dùng, hướng dẫn rõ ràng và trải nghiệm phù hợp trên điện thoại lẫn máy tính.','cards','game-bai'),
 ('no-hu.html','Nổ Hũ','Nổ Hũ KWIN – Khám Phá Thế Giới Slot Trực Tuyến','Tìm hiểu các trò chơi nổ hũ tại KWIN, cách lựa chọn chủ đề, đọc quy tắc và trải nghiệm giải trí có trách nhiệm trên mọi thiết bị.','slots','no-hu'),
 ('ban-ca.html','Bắn Cá','Bắn Cá KWIN – Đại Dương Trò Chơi Đầy Màu Sắc','Khám phá bắn cá KWIN với chủ đề đại dương sinh động, hướng dẫn cơ bản và lưu ý chơi giải trí an toàn. Xem trải nghiệm dành cho mobile và desktop.','fish','ban-ca'),
 ('xo-so.html','Xổ Số','Xổ Số KWIN – Thông Tin Trò Chơi Và Hướng Dẫn','Tìm hiểu danh mục xổ số KWIN, cách đọc thông tin trò chơi, quy tắc tham gia và nguyên tắc giải trí có trách nhiệm.','lottery','xo-so'),
 ('da-ga.html','ĐÁ GÀ','Đá Gà KWIN – Thông Tin Và Trải Nghiệm Trực Tuyến','Tìm hiểu chuyên mục đá gà KWIN, giao diện theo dõi, thông tin trận đấu và các lưu ý quan trọng để giải trí có trách nhiệm.','arena','da-ga'),
 ('khuyen-mai-kwin.html','Khuyến Mãi','Khuyến Mãi KWIN – Cập Nhật Ưu Đãi Và Điều Kiện','Xem thông tin khuyến mãi KWIN, cách kiểm tra điều kiện áp dụng, thời hạn và hướng dẫn sử dụng ưu đãi một cách minh bạch.','bonus','khuyen-mai-kwin'),
 ('tin-tuc.html','Tin Tức','Tin Tức KWIN – Cập Nhật Hướng Dẫn Và Thông Tin','Theo dõi tin tức KWIN, hướng dẫn trò chơi, cập nhật nền tảng và các mẹo bảo vệ tài khoản khi giải trí trực tuyến.','news','tin-tuc'),
 ('gioi-thieu.html','Giới Thiệu','Giới Thiệu KWIN – Nền Tảng Giải Trí Trực Tuyến','Tìm hiểu về KWIN, định hướng trải nghiệm, các danh mục trò chơi và cam kết cung cấp thông tin rõ ràng cho người dùng.','about','gioi-thieu'),
 ('dieu-khoan-dieu-kien.html','Điều Kiện Điều Khoản','Điều Kiện Điều Khoản KWIN – Quy Định Sử Dụng','Đọc điều kiện và điều khoản sử dụng KWIN, quy tắc tài khoản, quyền và trách nhiệm của người dùng trước khi trải nghiệm dịch vụ.','terms','dieu-khoan-dieu-kien'),
 ('chinh-sach-bao-mat.html','Chính Sách Bảo Mật','Chính Sách Bảo Mật KWIN – Quyền Riêng Tư Người Dùng','Tìm hiểu cách KWIN tiếp nhận, sử dụng và bảo vệ thông tin cá nhân, quyền riêng tư và các lựa chọn của người dùng.','privacy','chinh-sach-bao-mat'),
 ('mien-tru-trach-nhiem.html','Miễn Trừ Trách Nhiệm','Miễn Trừ Trách Nhiệm KWIN – Thông Tin Quan Trọng','Thông tin miễn trừ trách nhiệm KWIN về nội dung, khả năng truy cập, liên kết ngoài và nguyên tắc tự chịu trách nhiệm khi sử dụng website.','disclaimer','mien-tru-trach-nhiem'),
]

# Check every source before writing any generated pages.
required_sources = [ROOT / 'articles' / ('kwin.docx' if filename == 'index.html' else Path(filename).stem + '.docx')
                    for filename, *_ in pages]
missing_sources = [path.name for path in required_sources if not path.is_file()]
if missing_sources:
    raise SystemExit('Missing original DOCX files in articles/: ' + ', '.join(missing_sources)
                     + '. Existing HTML files were left untouched. See articles/README.md.')

WNS = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

PAGE_UPDATED = {
    'index.html': '2026-04-24', 'game-bai.html': '2026-05-08',
    'no-hu.html': '2026-06-23', 'ban-ca.html': '2026-07-01',
    'xo-so.html': '2026-07-22', 'da-ga.html': '2026-08-17',
    'khuyen-mai-kwin.html': '2026-09-24', 'tin-tuc.html': '2026-12-17',
    'gioi-thieu.html': '2026-10-30', 'dieu-khoan-dieu-kien.html': '2026-11-09',
    'chinh-sach-bao-mat.html': '2026-11-17', 'mien-tru-trach-nhiem.html': '2026-11-26',
}

def read_article_docx(path):
    """Read source DOCX without changing it; return metadata and ordered body blocks."""
    with ZipFile(path) as z:
        doc = ET.fromstring(z.read('word/document.xml'))
        relroot=ET.fromstring(z.read('word/_rels/document.xml.rels'))
    relmap={x.attrib.get('Id'):x.attrib.get('Target') for x in relroot}
    body = doc.find('w:body', WNS)
    def ptext(p):
        return ''.join(t.text or '' for t in p.findall('.//w:t', WNS)).strip()
    def run_html(run):
        value=html.escape(''.join(t.text or '' for t in run.findall('.//w:t',WNS)))
        if not value:return ''
        props=run.find('w:rPr',WNS)
        if props is not None:
            if props.find('w:b',WNS) is not None:value=f'<strong>{value}</strong>'
            if props.find('w:i',WNS) is not None:value=f'<em>{value}</em>'
        return value
    def phtml(paragraph):
        out=[]
        for child in paragraph:
            if child.tag.endswith('}r'):
                out.append(run_html(child))
            elif child.tag.endswith('}hyperlink'):
                relid=child.attrib.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
                anchor=child.attrib.get('{'+WNS['w']+'}anchor')
                href=clean_url(relmap.get(relid,'') if relid else (f'#{anchor}' if anchor else ''))
                label=''.join(run_html(run) for run in child.findall('w:r',WNS))
                if href:
                    parsed=urlparse(href)
                    host=parsed.netloc.lower()
                    external=host and host not in ('kwingame.co.com','www.kwingame.co.com')
                    rel=' rel="nofollow noopener noreferrer"' if external else ''
                    if host in ('kwingame.co.com','www.kwingame.co.com'):
                        clean_path=parsed.path.rstrip('/')
                        if clean_path.endswith('.html'):
                            clean_path=clean_path[:-5]
                        if not clean_path: clean_path='/'
                        href=urlunparse(('', '', clean_path, '', parsed.query, parsed.fragment))
                    out.append(f'<a href="{html.escape(href,quote=True)}"{rel}>{label}</a>')
                else:out.append(label)
        return ''.join(out)
    blocks=[]
    in_article=False
    for child in body:
        if child.tag.endswith('}p'):
            value=ptext(child)
            if not in_article and '正文' in value and '---' in value:
                in_article=True
                continue
            if not in_article or not value:
                continue
            style=child.find('w:pPr/w:pStyle',WNS)
            level=(style.attrib.get('{'+WNS['w']+'}val','') if style is not None else '')
            props=child.find('w:pPr',WNS)
            is_list=props is not None and props.find('w:numPr',WNS) is not None
            ind=props.find('w:ind',WNS) if props is not None else None
            left=int(ind.attrib.get('{'+WNS['w']+'}left','0')) if ind is not None else 0
            right=int(ind.attrib.get('{'+WNS['w']+'}right','0')) if ind is not None else 0
            quote_style='quote' in level.lower() or (props is not None and props.find('w:pBdr',WNS) is not None) or (left>=400 and right>=400)
            quote_hint=value.lstrip().lower().startswith(('lưu ý:','lưu ý an toàn:','mẹo nhỏ:','lời nhắn nhỏ:','nhắc nhẹ:','ví dụ:'))
            blocks.append(('p',level,{'text':value,'html':phtml(child),'is_list':is_list,'is_quote':quote_style or quote_hint}))
        elif child.tag.endswith('}tbl') and in_article:
            rows=[]
            for row in child.findall('w:tr',WNS):
                cells=[]
                for cell in row.findall('w:tc',WNS):
                    cells.append(' '.join(phtml(p) for p in cell.findall('w:p',WNS)).strip())
                if any(cells): rows.append(cells)
            if rows: blocks.append(('table','',rows))
    texts=[ptext(p) for p in doc.findall('.//w:p',WNS)]
    title=description=''
    for i,value in enumerate(texts):
        low=value.lower().strip()
        if __import__('re').match(r'^3[、.]\s*title',low) and i+1<len(texts): title=texts[i+1]
        if __import__('re').match(r'^4[、.]\s*description',low) and i+1<len(texts): description=texts[i+1]
    groups=[]
    for i,line in enumerate(texts):
        if __import__('re').match(r'(?:图|图片)\s*\d+[：:]',line.strip()):
            start=i
            end=next((j for j in range(i+1,len(texts)) if __import__('re').match(r'(?:图|图片)\s*\d+[：:]',texts[j].strip()) or ('正文' in texts[j] and '---' in texts[j])),len(texts))
            chunk=texts[start:end]
            record={'alt':'','title':'','subject':'','position':'','filename':''}
            for ci,item in enumerate(chunk):
                for key,aliases in [('alt',('ALT',)),('title',('TITLE','图片 Title','Title')),('subject',('主题',)),('filename',('文件名',))]:
                    clean=item.strip().rstrip('：:')
                    if any(clean.startswith(a) for a in aliases):
                        value=item.split('：',1)[1].strip() if '：' in item else (item.split(':',1)[1].strip() if ':' in item else '')
                        if not value and ci+1<len(chunk): value=chunk[ci+1]
                        if value and not value.isdigit(): record[key]=value
                if item.startswith('建议位置'):
                    record['position']=item.split('：',1)[-1].split(':',1)[-1].strip()
            for key in ('alt', 'title', 'subject'):
                record[key] = __import__('re').sub(r'\s*[（(]\s*\d+\s*字符\s*[）)]', '', record[key]).strip()
            groups.append(record)
    return {'title':title,'description':description,'blocks':blocks,'all_text':texts,'images':groups}

def render_doc_blocks(blocks, image_specs):
    out=[]; h1=''; list_open=False; faq_active=False; faq_open=False
    used=set()
    def close_list():
        nonlocal list_open
        if list_open:out.append('</ul>');list_open=False
    def close_faq_item():
        nonlocal faq_open
        close_list()
        if faq_open:out.append('</div></details>');faq_open=False
    def figure(i):
        spec=image_specs[i]
        return f'<figure class="article-figure"><img src="{html.escape(spec["src"])}" alt="{html.escape(spec["alt"])}" title="{html.escape(spec["title"])}" data-subject="{html.escape(spec["subject"])}" loading="lazy"><figcaption>{html.escape(spec["subject"])}</figcaption></figure>'
    # Place the first image directly under the article heading when specified there.
    for i,spec in enumerate(image_specs):
        if 'h1' in spec['position'].lower() or '引言段落下' in spec['position']:
            out.append(figure(i));used.add(i)
            break
    for kind,style,value in blocks:
        if kind=='table':
            close_list()
            rows=[]
            for r,row in enumerate(value):
                tag='th' if r==0 else 'td'
                rows.append('<tr>'+''.join(f'<{tag}>{cell}</{tag}>' for cell in row)+'</tr>')
            out.append('<div class="table-scroll"><table class="article-table">'+''.join(rows)+'</table></div>')
            continue
        text=value['text'];content=value['html']
        if style.lower().startswith('heading1'):
            close_faq_item();close_list();h1=h1 or text
            continue
        elif style.lower().startswith('heading2'):
            close_faq_item();faq_active='câu hỏi thường gặp' in text.lower()
            close_list();out.append(f'<h2>{content}</h2>')
        elif style.lower().startswith(('heading3','heading4')) and faq_active:
            close_faq_item()
            out.append(f'<details class="faq-item"><summary>{content}</summary><div class="faq-answer">')
            faq_open=True
        elif style.lower().startswith(('heading3','heading4')):
            close_faq_item();close_list();out.append(f'<h3>{content}</h3>')
        elif value['is_list']:
            if not list_open:out.append('<ul class="doc-list">');list_open=True
            out.append(f'<li>{content}</li>')
        elif value['is_quote']:
            close_list();out.append(f'<blockquote>{content}</blockquote>')
        elif style.lower().startswith('list'):
            close_list();out.append(f'<ul class="doc-list"><li>{content}</li></ul>')
        else:
            close_list();out.append(f'<p>{content}</p>')
        if kind=='p':
            for i,spec in enumerate(image_specs):
                pos=spec['position']
                if i not in used and ('引言段落下' in pos):
                    close_list();out.append(figure(i));used.add(i);break
        if kind=='p' and style.lower().startswith(('heading2','heading3')):
            for i,spec in enumerate(image_specs):
                pos=spec['position']
                target=pos.split('【',1)[-1].split('】',1)[0]
                if i not in used and target and (target.casefold() in text.casefold() or text.casefold() in target.casefold()):
                    close_list()
                    out.append(figure(i));used.add(i)
    close_faq_item();close_list()
    for i in range(len(image_specs)):
        if i not in used: out.append(figure(i))
    return h1,''.join(out)

def extract_faq(blocks):
    active=False;question=None;answer=[];items=[]
    def commit():
        nonlocal question,answer
        if question and ''.join(answer).strip():
            items.append({'@type':'Question','name':question,'acceptedAnswer':{'@type':'Answer','text':' '.join(answer).strip()}})
        question=None;answer=[]
    for kind,style,value in blocks:
        if kind!='p':continue
        text=value['text']
        if style.lower().startswith('heading2') and 'câu hỏi thường gặp' in text.lower():
            active=True;continue
        if not active:continue
        if style.lower().startswith('heading2'):
            commit();break
        if style.lower().startswith(('heading3','heading4')):
            commit();question=text
        elif question:
            answer.append(text)
    commit()
    if not items:return None
    return {'@context':'https://schema.org','@type':'FAQPage','mainEntity':items}

nav=[('KWIN','/'),('Game Bài','/game-bai'),('Bắn Cá','/ban-ca'),('Nổ Hũ','/no-hu'),('Xổ Số','/xo-so'),('ĐÁ GÀ','/da-ga'),('Khuyến Mãi','/khuyen-mai-kwin'),('Tin Tức','/tin-tuc')]
foot=[('Giới Thiệu','/gioi-thieu'),('Điều Kiện Điều Khoản','/dieu-khoan-dieu-kien'),('Chính Sách Bảo Mật','/chinh-sach-bao-mat'),('Miễn Trừ Trách Nhiệm','/mien-tru-trach-nhiem')]
header='''<header class="site-header"><div class="header-inner"><div class="header-top"><a class="brand" href="/" aria-label="KWIN Trang chủ"><img class="brand-logo" src="assets/kwin-logo.webp" alt="KWIN" title="KWIN" data-subject="Logo KWIN"></a><div class="header-actions"><a class="header-cta header-cta-register" href="https://vn123.blog/setup_pkgs/h5-download/lp.html" rel="nofollow noopener noreferrer">ĐĂNG KÝ + 89K</a><a class="header-cta header-cta-login" href="https://vn123.blog/setup_pkgs/h5-download/lp.html" rel="nofollow noopener noreferrer">ĐĂNG NHẬP</a></div><button class="menu-toggle" aria-label="Mở menu" aria-expanded="false"><i></i><i></i><i></i></button></div><nav class="main-nav" aria-label="Điều hướng chính">'''+''.join(f'<a href="{u}">{html.escape(n)}</a>' for n,u in nav)+'''</nav></div></header>'''
quick_links=[('Giới Thiệu','/gioi-thieu'),('Điều Kiện Điều Khoản','/dieu-khoan-dieu-kien'),('Chính Sách Bảo Mật','/chinh-sach-bao-mat'),('Miễn Trừ Trách Nhiệm','/mien-tru-trach-nhiem')]
footer='''<footer class="site-footer"><div class="footer-grid"><section class="footer-intro"><h2>GIỚI THIỆU</h2><img class="footer-logo" src="assets/kwin-logo.webp" alt="KWIN" title="KWIN" data-subject="Logo KWIN ở footer"><p><a href="https://kwingame.co.com/"><strong>KWIN</strong></a> là thương hiệu giải trí trực tuyến với đa dạng danh mục trò chơi như Game Bài, Bắn Cá cùng nhiều nội dung giải trí khác. Website chính thức KWIN cung cấp thông tin thương hiệu, giới thiệu sản phẩm, cập nhật tin tức, chương trình khuyến mãi và các chính sách liên quan.</p></section><section><h2>THAO TÁC NHANH</h2><ul>'''+''.join(f'<li><a href="{u}">{html.escape(n)}</a></li>' for n,u in quick_links)+'''</ul><a class="footer-download-link" href="https://vn123.blog/setup_pkgs/h5-download/lp.html" rel="nofollow noopener noreferrer"><img src="assets/kwin-download.png" alt="Tải ứng dụng KWIN" title="Tải ứng dụng KWIN" data-subject="Hình ảnh liên kết tải ứng dụng KWIN"></a></section><section><h2>TRÒ CHƠI</h2><img class="footer-games" src="assets/ft-game.webp" alt="Các trò chơi KWIN" title="Danh mục trò chơi KWIN" data-subject="Logo các danh mục trò chơi KWIN"></section><section><h2>LIÊN HỆ 24/7</h2><p class="contact-intro">Đội ngũ chăm sóc khách hàng luôn sẵn sàng hỗ trợ.</p><ul class="contact"><li>Địa chỉ: 28 Nguyễn Huệ, Quận 1, TP. Hồ Chí Minh</li><li>Instagram: <a href="https://www.instagram.com/kwingame/" rel="nofollow noopener noreferrer" target="_blank">https://www.instagram.com/kwingame/</a></li><li>TikTok: <a href="https://www.tiktok.com/@kwingame" rel="nofollow noopener noreferrer" target="_blank">https://www.tiktok.com/@kwingame</a></li><li>X: <a href="https://x.com/kwingameco" rel="nofollow noopener noreferrer" target="_blank">https://x.com/kwingameco</a></li><li>YouTube: <a href="https://www.youtube.com/@gamekwin-co" rel="nofollow noopener noreferrer" target="_blank">@gamekwin-co</a></li></ul></section></div><div class="copyright">© 2026 KWIN. Giải trí có trách nhiệm · Chỉ dành cho người từ 18 tuổi.</div></footer>'''
telegram_widget='''<a class="telegram-float" href="https://t.me/vn123apps" target="_blank" rel="nofollow noopener noreferrer" aria-label="Liên hệ KWIN qua Telegram" title="Liên hệ KWIN qua Telegram"><img src="assets/telegream.png" alt="Telegram KWIN" title="Liên hệ KWIN qua Telegram" data-subject="Biểu tượng Telegram hỗ trợ KWIN"></a>'''
(ROOT/'templates').mkdir(exist_ok=True)
(ROOT/'templates/header.html').write_text(header,encoding='utf-8')
(ROOT/'templates/footer.html').write_text(footer,encoding='utf-8')

home_sections=[
('Khám phá KWIN – không gian giải trí trực tuyến đa dạng','KWIN được xây dựng như một điểm đến tổng hợp dành cho người yêu thích các hình thức giải trí trực tuyến phổ biến tại Việt Nam. Từ game bài có tính chiến thuật, bắn cá giàu màu sắc, nổ hũ mang phong cách máy trò chơi, đến xổ số và nội dung thể thao, mỗi danh mục đều hướng tới cách trình bày dễ hiểu. Người mới có thể bắt đầu bằng việc tìm hiểu luật, đọc thông tin từng trò chơi và lựa chọn nội dung phù hợp với sở thích. Hãy xem giải trí là một hoạt động thư giãn, đặt giới hạn thời gian và ngân sách trước khi tham gia.'),
('Giao diện thân thiện trên điện thoại và máy tính','Thiết kế KWIN ưu tiên khả năng sử dụng trên nhiều kích thước màn hình. Trên điện thoại, bố cục được thu gọn để các liên kết quan trọng dễ chạm, chữ có độ tương phản rõ và nội dung không tràn ngang. Trên máy tính, các danh mục được sắp xếp thành những khối nội dung thoáng, giúp việc khám phá thuận tiện hơn. Hình ảnh minh họa được tối ưu dưới dạng vector nhẹ, hiển thị sắc nét trên màn hình độ phân giải cao mà không phụ thuộc dịch vụ ảnh bên ngoài. Tốc độ tải, cấu trúc điều hướng và nội dung rõ ràng là những yếu tố giúp trải nghiệm liền mạch.'),
('Các danh mục trò chơi nổi bật','Game bài tập hợp nhiều trò chơi quen thuộc, nơi người dùng có thể tìm hiểu cách chơi, thuật ngữ và quy tắc trước khi giải trí. Bắn cá đưa người dùng tới chủ đề đại dương với sinh vật và hiệu ứng sinh động. Nổ hũ giới thiệu những trò chơi dạng slot với nhiều chủ đề hình ảnh. Khu vực xổ số giúp người đọc tiếp cận thông tin trò chơi theo cách có tổ chức. Chuyên mục đá gà và tin tức mở rộng nội dung tham khảo. Mỗi danh mục có trang riêng với hướng dẫn và nội dung cập nhật để người dùng dễ dàng tìm đúng thông tin.'),
('Khuyến mãi và thông tin minh bạch','Trang khuyến mãi KWIN là nơi tổng hợp thông tin về các chương trình đang được giới thiệu. Trước khi sử dụng ưu đãi, hãy đọc kỹ điều kiện, thời hạn, tiêu chí áp dụng và mọi giới hạn liên quan. Nội dung quảng bá không thay thế các quy định chính thức của chương trình. Nếu có điểm chưa rõ, người dùng nên liên hệ bộ phận hỗ trợ qua kênh liên hệ được công bố để được giải đáp. Việc trình bày điều kiện dễ tìm và dễ hiểu giúp mỗi người đưa ra lựa chọn phù hợp với nhu cầu của mình.'),
('Bảo vệ tài khoản và quyền riêng tư','Hãy sử dụng mật khẩu riêng, không chia sẻ mã xác thực và đăng xuất khi dùng thiết bị chung. Cẩn trọng với các liên kết lạ hoặc lời mời cung cấp thông tin nhạy cảm. KWIN cung cấp các trang chính sách riêng để người dùng xem cách dữ liệu được xử lý, điều kiện sử dụng và các giới hạn trách nhiệm. Nên đọc các tài liệu này trước khi tạo tài khoản hoặc sử dụng dịch vụ. Khi phát hiện hoạt động bất thường, hãy đổi thông tin đăng nhập và liên hệ kênh hỗ trợ chính thức.'),
('Chơi có trách nhiệm là ưu tiên','Các trò chơi trực tuyến chỉ nên được xem là hình thức giải trí. Người dùng cần đủ tuổi theo quy định pháp luật tại nơi cư trú, chủ động quản lý thời gian và không sử dụng tiền dành cho các nhu cầu thiết yếu. Đừng cố gỡ lại khoản đã mất hoặc để trò chơi ảnh hưởng đến công việc, học tập và các mối quan hệ. Nếu cảm thấy khó kiểm soát hành vi chơi, hãy tạm dừng và tìm sự hỗ trợ từ người thân hoặc dịch vụ tư vấn phù hợp. Tính năng và quyền truy cập có thể khác nhau tùy khu vực.'),
('Bắt đầu hành trình khám phá KWIN','Bạn có thể chọn một danh mục từ thanh điều hướng, đọc hướng dẫn cơ bản và tìm hiểu kỹ quy tắc trước khi trải nghiệm. Trang tin tức cung cấp các bài viết tham khảo, trong khi trang giới thiệu giải thích định hướng của nền tảng. Những nội dung quan trọng như điều khoản, chính sách bảo mật và miễn trừ trách nhiệm luôn được liên kết ở phần chân trang. KWIN hướng tới trải nghiệm dễ tiếp cận, có cấu trúc và minh bạch. Hãy khám phá từ từ, lựa chọn nội dung phù hợp và luôn giữ việc giải trí trong giới hạn an toàn.')]
generic={
'cards':['Tổng quan game bài','Bắt đầu từ luật chơi','Mẹo trải nghiệm an toàn'], 'slots':['Khám phá chủ đề nổ hũ','Đọc quy tắc trước khi chơi','Giữ nhịp giải trí hợp lý'], 'fish':['Khám phá đại dương','Cách làm quen trò chơi','Trải nghiệm có trách nhiệm'], 'lottery':['Tìm hiểu danh mục xổ số','Đọc thông tin chính xác','Nguyên tắc giải trí'], 'arena':['Tìm hiểu chuyên mục','Theo dõi thông tin rõ ràng','Lưu ý khi trải nghiệm'], 'bonus':['Tìm hiểu chương trình','Kiểm tra điều kiện ưu đãi','Liên hệ hỗ trợ'], 'news':['Tin tức và hướng dẫn','Cập nhật nền tảng','Bảo vệ trải nghiệm'], 'about':['Định hướng KWIN','Nội dung đa dạng','Trải nghiệm an toàn'], 'terms':['Phạm vi áp dụng','Tài khoản và trách nhiệm','Sử dụng hợp lý'], 'privacy':['Thông tin được tiếp nhận','Sử dụng và bảo vệ dữ liệu','Quyền của người dùng'], 'disclaimer':['Thông tin trên website','Tính sẵn sàng của dịch vụ','Trách nhiệm người dùng']}

def paragraphs(kind, label):
    return {
    'cards': [f'{label} tại KWIN tập hợp những trò chơi bài quen thuộc trong một giao diện dễ khám phá. Người dùng có thể xem hướng dẫn, tìm hiểu luật cơ bản và chọn nội dung phù hợp với sở thích. Các trò chơi có thể khác nhau về cách tính lượt, mục tiêu và quy tắc; vì vậy việc đọc hướng dẫn trước khi bắt đầu sẽ giúp bạn hiểu rõ trải nghiệm.', 'Nếu mới làm quen, hãy dành thời gian tìm hiểu thuật ngữ, thao tác và quy định của từng trò. Đừng vội tham gia khi chưa hiểu luật. Trải nghiệm trên điện thoại được tối ưu cho thao tác chạm, còn màn hình lớn giúp quan sát bố cục thuận tiện. Hãy bảo vệ thông tin đăng nhập và chỉ truy cập các kênh chính thức.', 'Game bài chỉ nên phục vụ mục đích giải trí. Thiết lập giới hạn thời gian và ngân sách, nghỉ giải lao thường xuyên và dừng lại khi không còn cảm thấy thoải mái. Người dùng cần đáp ứng yêu cầu độ tuổi theo quy định địa phương. Tham khảo Điều Khoản và Miễn Trừ Trách Nhiệm để biết thêm thông tin.'],
    'slots':[f'Chuyên mục {label} giới thiệu các trò chơi dạng slot với chủ đề hình ảnh phong phú. Mỗi trò có thể có biểu tượng, vòng chơi và quy tắc riêng. Hãy xem phần mô tả, hướng dẫn và thông tin hiển thị trong trò chơi để hiểu cách vận hành trước khi trải nghiệm.', 'Giao diện được sắp xếp để bạn có thể khám phá trên máy tính hoặc điện thoại. Chọn trò chơi dựa trên sở thích hình ảnh và chủ đề, không dựa vào lời hứa về kết quả. Các kết quả trò chơi mang tính ngẫu nhiên theo thiết kế và không có cách nào đảm bảo chiến thắng. Đọc kỹ điều kiện trước khi sử dụng bất kỳ tính năng nào.', 'Hãy xem nổ hũ như một hình thức giải trí có giới hạn. Đặt trước ngân sách có thể chấp nhận, không vay mượn để chơi và không cố gắng gỡ lại thua lỗ. Nếu trò chơi ảnh hưởng đến cuộc sống thường ngày, hãy dừng lại và tìm kiếm sự hỗ trợ.'],
    'fish':[f'Bắn cá KWIN đưa người dùng đến chủ đề đại dương với hình ảnh sinh vật biển và hiệu ứng chuyển động bắt mắt. Trang này giới thiệu tổng quan chuyên mục {label}, giúp người mới nhận biết giao diện, các nút điều khiển và cách đọc thông tin trong trò chơi.', 'Trước khi bắt đầu, hãy đọc hướng dẫn cụ thể của từng trò vì mục tiêu, vật phẩm và cách tính điểm có thể khác nhau. Dùng kết nối ổn định, giữ thiết bị ở mức âm lượng phù hợp và nghỉ mắt sau thời gian dài. Trải nghiệm được thiết kế linh hoạt cho cả điện thoại và màn hình máy tính.', 'Không có chiến thuật nào bảo đảm kết quả. Hãy tham gia trong giới hạn thời gian và chi phí dành riêng cho giải trí. Không chia sẻ tài khoản, mã xác thực hoặc dữ liệu thanh toán. Khi cảm thấy mất kiểm soát, hãy tạm dừng và tìm sự giúp đỡ từ người tin cậy.'],
    'lottery':[f'Khu vực {label} giúp người đọc tiếp cận thông tin trò chơi được trình bày có cấu trúc. Hãy xem kỹ tên trò chơi, thời điểm áp dụng, cách tham gia và mọi thông tin đi kèm. Mỗi sản phẩm có quy tắc riêng, vì vậy chỉ dựa vào nội dung được công bố chính thức và luôn kiểm tra bản cập nhật mới nhất.', 'KWIN khuyến khích người dùng tìm hiểu nội dung trước khi đưa ra lựa chọn. Không xem kết quả cũ là bảo đảm cho kết quả tương lai và cảnh giác với những tuyên bố chắc thắng. Nếu thông tin chưa đầy đủ, hãy liên hệ hỗ trợ để xác nhận thay vì dựa vào nguồn không rõ ràng.', 'Xổ số và các trò chơi liên quan có rủi ro tài chính. Chỉ tham gia nếu đáp ứng quy định độ tuổi tại nơi cư trú, đặt giới hạn nhỏ và không sử dụng khoản tiền cần cho sinh hoạt. Hãy dừng lại nếu việc chơi gây căng thẳng hoặc ảnh hưởng đến cuộc sống.'],
    'arena':[f'Chuyên mục {label} cung cấp thông tin giới thiệu và cách theo dõi nội dung được trình bày trên KWIN. Người dùng nên xem kỹ lịch, quy tắc và thông tin liên quan được hiển thị trước khi sử dụng. Giao diện được thiết kế để nội dung dễ đọc trên điện thoại và máy tính.', 'Hãy ưu tiên các thông tin rõ nguồn, tránh tin đồn hoặc lời mời từ tài khoản giả mạo. Không cung cấp thông tin đăng nhập cho bên thứ ba. Nếu cần trợ giúp, sử dụng các kênh liên hệ công bố trên website và kiểm tra địa chỉ trang trước khi gửi thông tin.', 'Nội dung trò chơi có thể chịu giới hạn theo khu vực và quy định hiện hành. Chỉ người đủ tuổi theo pháp luật địa phương mới nên truy cập. Hãy giải trí điều độ, đặt giới hạn và tạm dừng nếu cảm thấy không thoải mái.'],
    'bonus':[f'Trang {label} tổng hợp các thông tin ưu đãi được giới thiệu tại KWIN. Mỗi chương trình có thể có thời hạn, điều kiện và phạm vi áp dụng khác nhau. Hãy mở thông tin chi tiết để xác định đối tượng, cách nhận, yêu cầu hoàn thành và các giới hạn trước khi quyết định sử dụng.', 'Không phải mọi ưu đãi đều phù hợp với tất cả người dùng. Các điều kiện chính thức của chương trình là căn cứ áp dụng; nội dung tóm tắt trên trang chỉ nhằm hỗ trợ việc tìm hiểu. Nếu còn câu hỏi, hãy liên hệ đội ngũ hỗ trợ qua kênh công khai. Không gửi mật khẩu hoặc mã xác thực khi trao đổi.', 'Ưu đãi không nên là lý do để chi tiêu ngoài kế hoạch. Hãy cân nhắc điều kiện một cách bình tĩnh, chỉ sử dụng nguồn lực dành riêng cho giải trí và tuân thủ giới hạn cá nhân. KWIN khuyến khích người dùng ưu tiên trải nghiệm an toàn và có trách nhiệm.'],
    'news':[f'Tin tức KWIN là nơi chia sẻ hướng dẫn, thông tin trò chơi và nội dung hữu ích cho người dùng. Các bài viết được tổ chức theo chủ đề để bạn tìm nhanh điều mình cần. Hãy kiểm tra ngày đăng và nội dung cập nhật khi tham khảo hướng dẫn, bởi giao diện hoặc điều kiện dịch vụ có thể thay đổi.', 'Bên cạnh tin tức, người dùng có thể xem các trang giới thiệu danh mục và chính sách. Khi gặp nội dung đáng ngờ trên mạng xã hội, hãy xác minh qua kênh chính thức. KWIN không yêu cầu người dùng chia sẻ mật khẩu hay mã bảo mật qua bài đăng công khai.', 'Sử dụng thông tin trực tuyến một cách thận trọng và bảo vệ quyền riêng tư của bạn. Nếu có nội dung cần làm rõ, hãy liên hệ hỗ trợ. Chọn thời gian đọc và trải nghiệm phù hợp, đồng thời tuân thủ yêu cầu độ tuổi và quy định tại nơi cư trú.'],
    'about':[f'KWIN hướng tới việc xây dựng một điểm đến giải trí trực tuyến với nội dung được phân loại rõ ràng. Trang {label} giới thiệu các giá trị về khả năng tiếp cận, điều hướng dễ hiểu và thông tin người dùng có thể tham khảo trước khi sử dụng dịch vụ.', 'Các chuyên mục gồm game bài, bắn cá, nổ hũ, xổ số, đá gà, khuyến mãi và tin tức. Mỗi trang tập trung vào một chủ đề, đi kèm đường dẫn tới điều khoản, chính sách bảo mật và miễn trừ trách nhiệm. Website được thiết kế responsive để hỗ trợ nhiều kích thước màn hình.', 'Chúng tôi khuyến khích người dùng tự tìm hiểu quy tắc, bảo vệ dữ liệu cá nhân và đặt giới hạn cho hoạt động giải trí. Mọi dịch vụ cần tuân thủ luật pháp tại nơi bạn sinh sống; chỉ người đủ tuổi mới nên truy cập.'],
    'terms':[f'Điều kiện và điều khoản mô tả nguyên tắc sử dụng website KWIN. Khi truy cập, người dùng có trách nhiệm tìm hiểu các quy định áp dụng, cung cấp thông tin chính xác khi cần thiết và tuân thủ pháp luật tại nơi cư trú. Nội dung này là bản giới thiệu mẫu và cần được rà soát, hoàn thiện trước khi đưa vào vận hành chính thức.', 'Người dùng cần bảo vệ thông tin đăng nhập, không sử dụng tài khoản của người khác và thông báo kịp thời khi phát hiện truy cập bất thường. KWIN có thể cập nhật giao diện, nội dung hoặc tính năng để cải thiện dịch vụ. Các chương trình riêng có thể áp dụng điều kiện bổ sung được công bố cùng chương trình.', 'Không sử dụng website cho mục đích trái pháp luật hoặc gây ảnh hưởng đến quyền của người khác. Nếu không đồng ý với điều khoản, hãy ngừng truy cập. Với câu hỏi về quy định, liên hệ bộ phận hỗ trợ qua thông tin công bố trên trang.'],
    'privacy':[f'KWIN tôn trọng quyền riêng tư và hướng tới việc giải thích rõ cách thông tin được xử lý. Khi sử dụng website, một số dữ liệu kỹ thuật như loại trình duyệt, thiết bị và nhật ký truy cập có thể được tạo ra để duy trì hoạt động, bảo mật và cải thiện trải nghiệm. Phạm vi thực tế cần được xác nhận theo các công nghệ đang triển khai.', 'Thông tin cá nhân, nếu được người dùng chủ động cung cấp qua kênh liên hệ, chỉ nên được sử dụng cho mục đích phản hồi hoặc hỗ trợ phù hợp. Không gửi dữ liệu nhạy cảm nếu không cần thiết. Website cần áp dụng biện pháp bảo vệ hợp lý và giới hạn quyền truy cập nội bộ vào dữ liệu.', 'Người dùng có thể liên hệ để hỏi về dữ liệu liên quan đến mình hoặc yêu cầu hỗ trợ theo quy định áp dụng. Chính sách có thể được cập nhật khi dịch vụ thay đổi. Đây là nội dung demo, cần được đội ngũ vận hành và tư vấn pháp lý rà soát để phản ánh chính xác thực tiễn trước khi phát hành.'],
    'disclaimer':[f'Nội dung trên KWIN được cung cấp nhằm mục đích thông tin và giới thiệu các danh mục giải trí. Website nỗ lực trình bày thông tin rõ ràng nhưng không bảo đảm mọi nội dung luôn đầy đủ, không có sai sót hoặc luôn sẵn sàng tại mọi thời điểm. Tính năng có thể thay đổi theo thiết bị, khu vực và tình trạng hệ thống.', 'Các liên kết tới nền tảng khác, nếu có, được cung cấp để tham khảo. KWIN không kiểm soát nội dung hoặc chính sách của website bên ngoài. Người dùng cần tự đánh giá độ tin cậy, đọc điều khoản liên quan và bảo vệ thông tin khi rời khỏi website.', 'Người dùng tự chịu trách nhiệm về quyết định truy cập và sử dụng dịch vụ, đồng thời phải tuân thủ pháp luật tại nơi cư trú. Trò chơi có thể tiềm ẩn rủi ro; không có kết quả nào được bảo đảm. Nội dung mẫu này cần được rà soát pháp lý và điều chỉnh theo dịch vụ thực tế trước khi công bố.']
    }.get(kind,[])

for idx,(filename,label,title,desc,kind,slug) in enumerate(pages):
    source_stem='kwin' if filename=='index.html' else Path(filename).stem
    doc_data=read_article_docx(ROOT/'articles'/f'{source_stem}.docx')
    title=doc_data['title'] or title
    desc=doc_data['description'] or desc
    image_specs=[]
    for n,record in enumerate(doc_data['images']):
        record=doc_data['images'][n]
        named_asset=ASSETS/record.get('filename','') if record.get('filename') else None
        if named_asset and named_asset.is_file():
            src='assets/'+named_asset.name
        else:
            existing_asset=ASSETS/f'{source_stem}-article-{n+1}.png'
            src=f'assets/{existing_asset.name}' if existing_asset.is_file() else f'assets/illustration-{idx+1}.svg'
        fallback=f'{label} – {generic.get(kind,[])[min(n,2)] if kind != "home" else home_sections[min(n,2)][0]}'
        position=record['position']
        if source_stem=='no-hu' and n==1:
            position='【Cách Tìm Thông Tin Và Quy Tắc Của Từng Trò Chơi】这个h2标题下'
        image_specs.append({'src':src,'alt':record['alt'] or fallback,'title':record['title'] or fallback,'subject':record['subject'] or fallback,'position':position})
    canonical=f'https://kwingame.co.com/{slug}' if slug else 'https://kwingame.co.com/'
    crumb='' if kind=='home' else f'<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">KWIN</a><span aria-hidden="true">›</span><span>{html.escape(label)}</span></nav>'
    article_h1,body=render_doc_blocks(doc_data['blocks'],image_specs)
    faq_data=extract_faq(doc_data['blocks'])
    faq_script=f'<script type="application/ld+json">{json.dumps(faq_data,ensure_ascii=False)}</script>' if faq_data else ''
    banner='<picture class="hero-banner-picture"><source type="image/jpeg" srcset="assets/banner-kwin-640.jpg 640w, assets/banner-kwin-960.jpg 960w, assets/banner-kwin-1904.jpg 1904w" sizes="100vw"><img class="hero-banner" src="assets/banner-kwin.png" width="1904" height="544" alt="KWIN – Sân chơi giải trí trực tuyến nhiều danh mục" title="KWIN – Game và giải trí" data-subject="KWIN game và giải trí trực tuyến"></picture>' if kind=='home' else ''
    if kind=='home':
        featured_src='assets/banner-kwin-1904.jpg';featured_alt='KWIN – Sân chơi giải trí trực tuyến nhiều danh mục'
    elif image_specs:
        featured_src=image_specs[0]['src'];featured_alt=image_specs[0]['alt']
    else:
        featured_src='assets/kwin-logo.webp';featured_alt='Logo KWIN'
    featured_url='https://kwingame.co.com/'+featured_src
    featured_type={'.webp':'image/webp','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.svg':'image/svg+xml'}.get(Path(featured_src).suffix.lower(),'image/png')
    preload='<link rel="preload" as="image" href="assets/banner-kwin-1904.jpg" imagesrcset="assets/banner-kwin-640.jpg 640w, assets/banner-kwin-960.jpg 960w, assets/banner-kwin-1904.jpg 1904w" imagesizes="100vw" type="image/jpeg" fetchpriority="high">' if kind=='home' else ''
    social=f'''<meta property="og:locale" content="vi_VN"><meta property="og:type" content="website"><meta property="og:title" content="{html.escape(title,quote=True)}"><meta property="og:description" content="{html.escape(desc,quote=True)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="KWIN"><meta property="og:image" content="{featured_url}"><meta property="og:image:secure_url" content="{featured_url}"><meta property="og:image:alt" content="{html.escape(featured_alt,quote=True)}"><meta property="og:image:type" content="{featured_type}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{html.escape(title,quote=True)}"><meta name="twitter:description" content="{html.escape(desc,quote=True)}"><meta name="twitter:image" content="{featured_url}"><meta name="twitter:image:alt" content="{html.escape(featured_alt,quote=True)}">'''
    robots='follow, index, max-snippet:-1, max-video-preview:-1, max-image-preview:large'
    updated_iso=PAGE_UPDATED[filename]
    updated_year,updated_month,updated_day=map(int,updated_iso.split('-'))
    updated_display=f'ngày {updated_day} tháng {updated_month} năm {updated_year}'
    updated_meta=f'<meta property="article:modified_time" content="{updated_iso}">'
    updated_schema=f'<script type="application/ld+json">{{\"@context\":\"https://schema.org\",\"@type\":\"WebPage\",\"dateModified\":\"{updated_iso}\"}}</script>'
    if kind=='home':banner=banner.replace('data-subject="KWIN game và giải trí trực tuyến"','data-subject="KWIN game và giải trí trực tuyến" loading="eager" fetchpriority="high"')
    page=f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc,quote=True)}"><meta name="robots" content="{robots}">{updated_meta}<link rel="canonical" href="{canonical}"><meta name="theme-color" content="#8c2bbf"><link rel="icon" href="assets/favicon-48x48.webp" type="image/webp">{preload}{social}<link rel="stylesheet" href="assets/site.min.css?v=20261217-article-tables"><script defer src="assets/site.js?v=20261217-carousel-accessibility"></script>{faq_script}{updated_schema}</head><body>{header}{banner}<main class="content-wrap">{crumb}<article><header class="article-heading"><h1>{html.escape(article_h1 or title)}</h1><p class="page-updated">Cập nhật lần cuối: <time datetime="{updated_iso}">{updated_display}</time></p></header>{body}</article></main>{footer}{telegram_widget}</body></html>'''
    (ROOT/filename).write_text(page,encoding='utf-8')
    if slug:
        route_dir=ROOT/slug
        route_dir.mkdir(exist_ok=True)
        route_base='''<script>if(location.protocol==="file:"){document.write('<base href="../">')}else{document.write('<base href="/">')}</script>'''
        route_page=page.replace('<head>','<head>'+route_base,1)
        (route_dir/'index.html').write_text(route_page,encoding='utf-8')

redirect_rules=[]
for filename, label, title, desc, kind, slug in pages:
    if not slug:
        redirect_rules.append('/index.html / 301')
        continue
    redirect_rules.extend([
        f'/{slug}/ /{slug}/index.html 200',
        f'/{slug} /{slug}/index.html 200',
    ])
redirect_rules.append('/* /404.html 404')
(ROOT/'_redirects').write_text('\n'.join(redirect_rules)+'\n',encoding='utf-8')

not_found=f'''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><script>if(location.protocol!=="file:"){{document.write('<base href="/">')}}</script><title>404 – Không tìm thấy trang | KWIN</title><meta name="description" content="Trang bạn tìm kiếm không tồn tại hoặc đã được chuyển. Về trang chủ hoặc tải ứng dụng KWIN để tiếp tục."><meta name="robots" content="noindex,follow"><meta name="theme-color" content="#8c2bbf"><link rel="icon" href="assets/favicon-48x48.webp" type="image/webp"><link rel="stylesheet" href="assets/site.min.css?v=20261217-article-tables"><script defer src="assets/site.js?v=20261217-carousel-accessibility"></script></head><body>{header}<main class="not-found-wrap"><section class="not-found-card"><p class="not-found-code">404</p><div class="not-found-content"><h1>Ối! Không thể tìm thấy trang đó.</h1><p>Có vẻ như trang đã được di chuyển hoặc không tồn tại. Bạn có thể quay về trang chủ hoặc tải ứng dụng KWIN.</p><div class="not-found-actions"><a class="not-found-home" href="/">Trang chủ</a><a class="not-found-download" href="https://vn123.blog/setup_pkgs/h5-download/lp.html" rel="nofollow noopener noreferrer">Tải app KWIN</a></div></div></section></main>{footer}{telegram_widget}</body></html>'''
(ROOT/'404.html').write_text(not_found,encoding='utf-8')
print(f'Generated {len(pages)} pages and 404 page using existing assets in {ROOT}')

import runpy
runpy.run_path(str(ROOT / 'tools' / 'minify_css.py'))
