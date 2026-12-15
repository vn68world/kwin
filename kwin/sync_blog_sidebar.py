from pathlib import Path
from html import escape

ROOT = Path(__file__).parent
POSTS = [
    {
        'url': '/meo-ban-ca',
        'date': '11 tháng 12, 2026',
        'title': 'Mẹo Bắn Cá: Cách Quan Sát Mục Tiêu Và Kiểm Soát Nhịp Chơi',
        'image': 'meo-ban-ca-quan-sat-ca.webp',
        'alt': 'Quan sát hướng di chuyển của cá trong game Bắn Cá KWIN',
    },
    {
        'url': '/top-game-bai-doi-thuong',
        'date': '2 tháng 12, 2026',
        'title': 'Top Game Bài Đổi Thưởng: Cách Nhận Biết Danh Sách Đáng Tin',
        'image': 'top-game-bai-doi-thuong-tieu-chi-danh-gia.webp',
        'alt': 'Top Game Bài Đổi Thưởng và tiêu chí đánh giá khách quan',
    },
    {
        'url': '/cach-nhan-code-tan-thu',
        'date': '25 tháng 11, 2026',
        'title': 'Cách Nhận Code Tân Thủ KWIN – Điều Kiện, Các Bước Và Cách Kiểm Tra',
        'image': 'cach-nhan-code-tan-thu-kwin-trang-uu-dai.webp',
        'alt': 'Cách Nhận Code Tân Thủ KWIN trên trang chương trình ưu đãi',
    },
][:15]

sidebar = '<aside class="blog-sidebar" aria-labelledby="latest-blog-title"><h2 id="latest-blog-title">Bài viết mới nhất</h2><ol>'
sidebar += ''.join(
    f'<li><a href="{post["url"]}"><img class="blog-sidebar-image" src="assets/{post["image"]}" alt="{escape(post["alt"], quote=True)}" title="{escape(post["alt"], quote=True)}" data-subject="{escape(post["alt"], quote=True)}" loading="lazy"><span class="blog-sidebar-copy"><span class="blog-sidebar-date">{escape(post["date"])}</span><span class="blog-sidebar-title">{escape(post["title"])}</span></span></a></li>'
    for post in POSTS
)
sidebar += '</ol></aside>'

targets = [
    ROOT / 'meo-ban-ca.html', ROOT / 'meo-ban-ca/index.html',
    ROOT / 'cach-nhan-code-tan-thu.html', ROOT / 'cach-nhan-code-tan-thu/index.html',
    ROOT / 'top-game-bai-doi-thuong.html', ROOT / 'top-game-bai-doi-thuong/index.html',
]
for path in targets:
    html = path.read_text(encoding='utf-8')
    if 'class="blog-layout"' not in html:
        html = html.replace('</nav><article>', '</nav><div class="blog-layout"><article>', 1)
        html = html.replace('</article></main>', '</article>' + sidebar + '</div></main>', 1)
    elif '<aside class="blog-sidebar"' not in html:
        html = html.replace('</article></div></main>', '</article>' + sidebar + '</div></main>', 1)
    else:
        before = html.split('<aside class="blog-sidebar"', 1)[0]
        after = html.split('</aside>', 1)[1]
        # Refresh the latest-post list when another blog is added later.
        start = html.index('<aside class="blog-sidebar"')
        end = html.index('</aside>', start) + len('</aside>')
        html = html[:start] + sidebar + html[end:]
    path.write_text(html, encoding='utf-8')

# Tin Tức uses the newest post's hero as its social sharing feature image.
feature_url = 'https://kwingame.co.com/assets/top-game-bai-doi-thuong-tieu-chi-danh-gia.webp'
feature_alt = 'Top Game Bài Đổi Thưởng và tiêu chí đánh giá khách quan'
for path in (ROOT / 'tin-tuc.html', ROOT / 'tin-tuc/index.html'):
    html = path.read_text(encoding='utf-8')
    html = html.replace('property="og:image" content="https://kwingame.co.com/assets/kwin-logo.webp"', f'property="og:image" content="{feature_url}"')
    html = html.replace('property="og:image:secure_url" content="https://kwingame.co.com/assets/kwin-logo.webp"', f'property="og:image:secure_url" content="{feature_url}"')
    html = html.replace('property="og:image:alt" content="Logo KWIN"', f'property="og:image:alt" content="{feature_alt}"')
    html = html.replace('name="twitter:image" content="https://kwingame.co.com/assets/kwin-logo.webp"', f'name="twitter:image" content="{feature_url}"')
    html = html.replace('name="twitter:image:alt" content="Logo KWIN"', f'name="twitter:image:alt" content="{feature_alt}"')
    path.write_text(html, encoding='utf-8')

css_path = ROOT / 'assets/site.css'
css = css_path.read_text(encoding='utf-8')
if '.blog-layout{' not in css:
    css += '''
.blog-layout{display:grid;grid-template-columns:minmax(0,1fr) 270px;gap:32px;align-items:start}.blog-layout article{min-width:0}.blog-sidebar{align-self:stretch;border-left:1px solid var(--line);padding:12px 0 12px 24px}.blog-sidebar h2{font-size:20px;line-height:1.35;margin:0 0 18px}.blog-sidebar ol{list-style:none;margin:0;padding:0}.blog-sidebar li{border-top:1px solid var(--line);padding:14px 0}.blog-sidebar li:first-child{border-top:0;padding-top:0}.blog-sidebar a{display:grid;grid-template-columns:76px minmax(0,1fr);gap:11px;align-items:center;text-decoration:none}.blog-sidebar-image{display:block;width:76px;height:68px;object-fit:cover;border-radius:8px}.blog-sidebar-copy{display:block;min-width:0}.blog-sidebar-date{display:block;color:var(--muted);font-size:11px;line-height:1.4;margin-bottom:5px}.blog-sidebar-title{display:block;color:var(--purple-dark);font-size:14px;line-height:1.4;font-weight:750}.blog-sidebar a:hover .blog-sidebar-title{color:#c02f84}@media(max-width:850px){.blog-layout{grid-template-columns:1fr;gap:26px}.blog-sidebar{border-left:0;border-top:1px solid var(--line);padding:22px 0 0}.blog-sidebar h2{margin-bottom:12px}}
'''
    css_path.write_text(css, encoding='utf-8')
elif '.blog-sidebar-image{' not in css:
    css = css.replace(
        '.blog-sidebar a{display:block;text-decoration:none}.blog-sidebar-date{display:block;color:var(--muted);font-size:12px;line-height:1.4;margin-bottom:5px}.blog-sidebar-title{display:block;color:var(--purple-dark);font-size:15px;line-height:1.5;font-weight:750}',
        '.blog-sidebar a{display:grid;grid-template-columns:76px minmax(0,1fr);gap:11px;align-items:center;text-decoration:none}.blog-sidebar-image{display:block;width:76px;height:68px;object-fit:cover;border-radius:8px}.blog-sidebar-copy{display:block;min-width:0}.blog-sidebar-date{display:block;color:var(--muted);font-size:11px;line-height:1.4;margin-bottom:5px}.blog-sidebar-title{display:block;color:var(--purple-dark);font-size:14px;line-height:1.4;font-weight:750}'
    )
    css_path.write_text(css, encoding='utf-8')

print('Added latest blog sidebar to', len(targets), 'blog article pages.')

import runpy
runpy.run_path(str(ROOT / 'minify_css.py'))
