from pathlib import Path
from html import escape, unescape
import re

ROOT = Path(__file__).resolve().parent.parent

def plain_text(fragment):
    return unescape(re.sub(r'<[^>]+>', '', fragment)).strip()

def published_date(value):
    match = re.search(r'(\d{1,2}) tháng (\d{1,2}) năm (\d{4})', value)
    if not match:
        return (0, 0, 0)
    day, month, year = map(int, match.groups())
    return year, month, day

archive = (ROOT / 'tin-tuc.html').read_text(encoding='utf-8')
section_match = re.search(r'<section class="blog-post-list\b.*?</section>', archive, re.S)
section = section_match.group(0) if section_match else ''
posts = []
for card in re.findall(r'<div class="blog-post-card"[^>]*>.*?</div></div>', section, re.S):
    image_link = re.search(r'<a class="blog-post-image" href="([^"]+)">\s*<img\s+([^>]+)>', card)
    date_match = re.search(r'<p class="page-updated">(.*?)</p>', card, re.S)
    title_match = re.search(r'<h3><a[^>]*>(.*?)</a></h3>', card, re.S)
    if not all((image_link, date_match, title_match)):
        continue
    attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', image_link.group(2)))
    posts.append({
        'url': image_link.group(1),
        'date_text': plain_text(date_match.group(1)).replace('Cập nhật: ', '').replace(' năm ', ', '),
        'sort_date': published_date(plain_text(date_match.group(1))),
        'title': plain_text(title_match.group(1)),
        'image': Path(attrs.get('src', '')).name,
        'alt': attrs.get('alt', ''),
    })
posts.sort(key=lambda post: post['sort_date'], reverse=True)
posts = posts[:15]

sidebar = '<aside class="blog-sidebar" aria-labelledby="latest-blog-title"><h2 id="latest-blog-title">Bài viết mới nhất</h2><ol>'
sidebar += ''.join(
    f'<li><a href="{post["url"]}"><img class="blog-sidebar-image" src="assets/{post["image"]}" alt="{escape(post["alt"], quote=True)}" title="{escape(post["alt"], quote=True)}" data-subject="{escape(post["alt"], quote=True)}" loading="lazy"><span class="blog-sidebar-copy"><span class="blog-sidebar-date">{escape(post["date_text"])}</span><span class="blog-sidebar-title">{escape(post["title"])}</span></span></a></li>'
    for post in posts
)
sidebar += '</ol></aside>'

slugs = {post['url'].strip('/').split('/')[-1] for post in posts}
for slug in slugs:
    for path in (ROOT / f'{slug}.html', ROOT / slug / 'index.html'):
        if not path.is_file():
            continue
        html = path.read_text(encoding='utf-8')
        start = html.find('<aside class="blog-sidebar"')
        if start >= 0:
            end = html.find('</aside>', start) + len('</aside>')
            html = html[:start] + sidebar + html[end:]
        elif '</article></div></main>' in html:
            html = html.replace('</article></div></main>', '</article>' + sidebar + '</div></main>', 1)
        elif '</article></main>' in html:
            html = html.replace('</article></main>', '</article>' + sidebar + '</main>', 1)
        path.write_text(html, encoding='utf-8')

# Keep Tin Tức social preview aligned with its newest article card.
if posts:
    feature_url = f'https://kwingame.co.com/assets/{posts[0]["image"]}'
    feature_alt = posts[0]['alt']
    for path in (ROOT / 'tin-tuc.html', ROOT / 'tin-tuc/index.html'):
        html = path.read_text(encoding='utf-8')
        html = re.sub(r'property="og:image" content="[^"]+"', f'property="og:image" content="{feature_url}"', html, count=1)
        html = re.sub(r'property="og:image:secure_url" content="[^"]+"', f'property="og:image:secure_url" content="{feature_url}"', html, count=1)
        html = re.sub(r'property="og:image:alt" content="[^"]*"', f'property="og:image:alt" content="{escape(feature_alt, quote=True)}"', html, count=1)
        html = re.sub(r'name="twitter:image" content="[^"]+"', f'name="twitter:image" content="{feature_url}"', html, count=1)
        html = re.sub(r'name="twitter:image:alt" content="[^"]*"', f'name="twitter:image:alt" content="{escape(feature_alt, quote=True)}"', html, count=1)
        path.write_text(html, encoding='utf-8')

print(f'Synchronized latest-post sidebar and Tin Tức social image from {len(posts)} real blog articles.')
