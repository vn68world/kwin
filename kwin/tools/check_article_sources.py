"""List source availability without modifying DOCX files or generated pages."""
from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parent.parent
NAMES = (
    'kwin', 'game-bai', 'no-hu', 'ban-ca', 'xo-so', 'da-ga', 'khuyen-mai-kwin',
    'tin-tuc', 'gioi-thieu', 'dieu-khoan-dieu-kien', 'chinh-sach-bao-mat',
    'mien-tru-trach-nhiem', 'cach-nhan-code-tan-thu', 'top-game-bai-doi-thuong',
    'meo-ban-ca', 'khung-gio-vang-san-hu',
)

for name in NAMES:
    source = ROOT / 'articles' / f'{name}.docx'
    page = ROOT / ('index.html' if name == 'kwin' else f'{name}.html')
    if source.is_file():
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        print(f'FOUND   {source.name}  sha256={digest}')
    else:
        print(f'MISSING {source.name}  HTML={"available" if page.is_file() else "missing"}')
