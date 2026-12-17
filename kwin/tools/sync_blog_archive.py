from pathlib import Path
from datetime import date
import re

ROOT = Path(__file__).resolve().parent.parent
CARD_RE = re.compile(r'<div class="blog-post-card\b.*?</div></div>', re.S)
DATE_RE = re.compile(r'Cập nhật:\s*(\d{1,2}) tháng (\d{1,2}) năm (\d{4})')
SECTION_RE = re.compile(r'<section class="blog-post-list[^>]*>.*?</section>', re.S)
HEADING_RE = re.compile(r'<h2\b[^>]*>.*?</h2>', re.S)

for path in (ROOT / 'tin-tuc.html', ROOT / 'tin-tuc/index.html'):
    html = path.read_text(encoding='utf-8')
    section_match = SECTION_RE.search(html)
    if not section_match:
        continue
    section = section_match.group(0)
    cards = CARD_RE.findall(section)
    if not cards:
        continue

    def published(card):
        match = DATE_RE.search(card)
        if not match:
            return date.min
        day, month, year = map(int, match.groups())
        return date(year, month, day)

    cards.sort(key=published, reverse=True)
    without_cards = CARD_RE.sub('', section)
    heading = HEADING_RE.search(without_cards)
    if not heading:
        continue
    section = without_cards[:heading.end()] + ''.join(cards) + without_cards[heading.end():]
    html = html[:section_match.start()] + section + html[section_match.end():]
    path.write_text(html, encoding='utf-8')

print('Sorted Tin Tức blog cards by their displayed update dates.')
