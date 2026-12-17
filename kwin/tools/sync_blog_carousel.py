from pathlib import Path
import re
from html import escape
from html import unescape

ROOT = Path(__file__).resolve().parent.parent
def plain_text(fragment):
    return unescape(re.sub(r'<[^>]+>', '', fragment)).strip()


def published_date(value):
    match = re.search(r'(\d{1,2}) tháng (\d{1,2}) năm (\d{4})', value)
    if not match:
        return (0, 0, 0)
    day, month, year = map(int, match.groups())
    return year, month, day


# Read real posts from the Tin Tức archive. New archive cards automatically
# enter this carousel, up to the six most recently updated articles.
archive = (ROOT / 'tin-tuc.html').read_text(encoding='utf-8')
archive_match = re.search(r'<section class="blog-post-list\b.*?</section>', archive, re.S)
archive_html = archive_match.group(0) if archive_match else ''
card_html = re.findall(r'<div class="blog-post-card"[^>]*>.*?</div></div>', archive_html, re.S)
POSTS = []
for card in card_html:
    image_link = re.search(r'<a class="blog-post-image" href="([^"]+)">\s*<img\s+([^>]+)>', card)
    date_match = re.search(r'<p class="page-updated">(.*?)</p>', card, re.S)
    title_match = re.search(r'<h3><a[^>]*>(.*?)</a></h3>', card, re.S)
    excerpt_match = re.search(r'</h3>\s*<p>(.*?)</p>', card, re.S)
    if not all((image_link, date_match, title_match, excerpt_match)):
        continue
    attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', image_link.group(2)))
    date_text = plain_text(date_match.group(1))
    POSTS.append({
        'url': image_link.group(1),
        'date': date_text.replace('Cập nhật: ', '').replace(' năm ', ', '),
        'sort_date': published_date(date_text),
        'title': plain_text(title_match.group(1)),
        'excerpt': plain_text(excerpt_match.group(1)),
        'image': Path(attrs.get('src', '')).name,
        'alt': attrs.get('alt', ''),
    })
POSTS.sort(key=lambda post: post['sort_date'], reverse=True)
POSTS = POSTS[:6]

cards = []
for i, post in enumerate(POSTS, 1):
    cards.append(
        f'<div class="blog-carousel-slide" role="group" aria-roledescription="slide" aria-label="Bài {i} trên {len(POSTS)}">'
        f'<a class="blog-carousel-image" href="{post["url"]}"><img src="assets/{post["image"]}" alt="{escape(post["alt"], quote=True)}" title="{escape(post["alt"], quote=True)}" data-subject="{escape(post["alt"], quote=True)}" loading="lazy"></a>'
        f'<div class="blog-carousel-copy"><p class="blog-carousel-date">Cập nhật {post["date"]}</p>'
        f'<h3><a href="{post["url"]}">{escape(post["title"])}</a></h3>'
        f'<p>{escape(post["excerpt"])}</p><a class="blog-carousel-more" href="{post["url"]}">Đọc bài viết <span aria-hidden="true">→</span></a></div></div>'
    )

carousel = (
    '<section class="blog-carousel" id="latest-blog-posts" aria-roledescription="carousel" aria-label="Bài viết blog mới nhất">'
    '<div class="blog-carousel-header"><div><p class="eyebrow">CẬP NHẬT MỚI</p><h2>Bài Viết Mới Nhất</h2></div></div>'
    f'<div class="blog-carousel-viewport"><div class="blog-carousel-track" role="list" data-count="{len(POSTS)}">{"".join(cards)}</div></div>'
    '<div class="blog-carousel-controls"><button type="button" class="blog-carousel-prev" aria-label="Bài viết trước">‹</button>'
    '<button type="button" class="blog-carousel-pause" aria-label="Tạm dừng tự động phát" aria-pressed="false">Ⅱ</button>'
    '<button type="button" class="blog-carousel-next" aria-label="Bài viết tiếp theo">›</button></div></section>'
)

BLOG_POSTS = {post['url'].strip('/').split('/')[-1] for post in POSTS}
updated = []

def sync_page(page):
    html = page.read_text(encoding='utf-8')
    html, count = re.subn(
        r'<section class="blog-carousel" id="latest-blog-posts".*?</section>',
        lambda _: carousel,
        html,
        count=1,
        flags=re.S,
    )
    if count == 0:
        if '</article>' not in html or '</main>' not in html:
            return
        html = html.replace('</article>', '</article>' + carousel, 1)
    page.write_text(html, encoding='utf-8')
    updated.append(page.relative_to(ROOT).as_posix())

# Home page and regular article pages show the newest blog posts. News listing,
# individual blog entries, and 404 stay outside this carousel.
for page in sorted(ROOT.glob('*.html')):
    if page.name in {'tin-tuc.html', '404.html'} or page.stem in BLOG_POSTS:
        continue
    sync_page(page)

for route in sorted(ROOT.iterdir()):
    route_index = route / 'index.html'
    if not route.is_dir() or route.name == 'tin-tuc' or route.name in BLOG_POSTS or not route_index.is_file():
        continue
    sync_page(route_index)

print('Synchronized latest blog carousel on', len(updated), 'pages.')

import runpy
runpy.run_path(str(ROOT / 'tools' / 'minify_css.py'))
