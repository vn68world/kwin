"""Write the compact deployable stylesheet from assets/site.css."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'assets/site.css'
OUTPUT = ROOT / 'assets/site.min.css'
CSS = SOURCE.read_text(encoding='utf-8')


def matching_brace(text, opening):
    depth = 0
    quote = None
    escaped = False
    comment = False
    i = opening
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ''
        if comment:
            if ch == '*' and nxt == '/':
                comment = False
                i += 2
                continue
        elif quote:
            if escaped:
                escaped = False
            elif ch == '\\':
                escaped = True
            elif ch == quote:
                quote = None
        elif ch == '/' and nxt == '*':
            comment = True
            i += 2
            continue
        elif ch in ('"', "'"):
            quote = ch
        elif ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError('Unclosed CSS block')


def split_declarations(text):
    declarations = []
    start = 0
    parens = 0
    quote = None
    escaped = False
    comment = False
    i = 0
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ''
        if comment:
            if ch == '*' and nxt == '/':
                comment = False
                i += 2
                continue
        elif quote:
            if escaped:
                escaped = False
            elif ch == '\\':
                escaped = True
            elif ch == quote:
                quote = None
        elif ch == '/' and nxt == '*':
            comment = True
            i += 2
            continue
        elif ch in ('"', "'"):
            quote = ch
        elif ch == '(':
            parens += 1
        elif ch == ')':
            parens = max(0, parens - 1)
        elif ch == ';' and parens == 0:
            value = text[start:i].strip()
            if value:
                declarations.append(value)
            start = i + 1
        i += 1
    value = text[start:].strip()
    if value:
        declarations.append(value)
    return declarations


def parse_rules(text):
    rules = []
    i = 0
    while i < len(text):
        while i < len(text) and text[i].isspace():
            i += 1
        if i >= len(text):
            break
        if text.startswith('/*', i):
            end = text.find('*/', i + 2)
            if end < 0:
                raise ValueError('Unclosed CSS comment')
            i = end + 2
            continue
        start = i
        quote = None
        escaped = False
        parens = brackets = 0
        comment = False
        opening = semicolon = None
        while i < len(text):
            ch = text[i]
            nxt = text[i + 1] if i + 1 < len(text) else ''
            if comment:
                if ch == '*' and nxt == '/':
                    comment = False
                    i += 2
                    continue
            elif quote:
                if escaped:
                    escaped = False
                elif ch == '\\':
                    escaped = True
                elif ch == quote:
                    quote = None
            elif ch == '/' and nxt == '*':
                comment = True
                i += 2
                continue
            elif ch in ('"', "'"):
                quote = ch
            elif ch == '(':
                parens += 1
            elif ch == ')':
                parens = max(0, parens - 1)
            elif ch == '[':
                brackets += 1
            elif ch == ']':
                brackets = max(0, brackets - 1)
            elif parens == 0 and brackets == 0 and ch == '{':
                opening = i
                break
            elif parens == 0 and brackets == 0 and ch == ';':
                semicolon = i
                break
            i += 1
        if semicolon is not None:
            statement = re.sub(r'/\*.*?\*/', '', text[start:semicolon], flags=re.S).strip()
            if statement:
                rules.append(statement + ';')
            i = semicolon + 1
            continue
        if opening is None:
            trailing = text[start:].strip()
            if trailing:
                raise ValueError('Unparsed CSS at end: ' + trailing[:100])
            break
        header = re.sub(r'/\*.*?\*/', '', text[start:opening], flags=re.S).strip()
        closing = matching_brace(text, opening)
        body = text[opening + 1:closing]
        if header.startswith('@') and re.match(r'@(?:media|supports|container|layer|keyframes|-\w+-keyframes|scope)\b', header):
            rules.append(header + '{' + parse_rules(body) + '}')
        else:
            declarations = split_declarations(body)
            rules.append(header + '{' + ';'.join(declarations) + '}')
        i = closing + 1
    return ''.join(rules)


compact = parse_rules(CSS)
# Basic structural check before writing the deployable file.
if compact.count('{') != compact.count('}'):
    raise ValueError('CSS block count does not balance')
OUTPUT.write_text(compact + '\n', encoding='utf-8')
print(f'Wrote {OUTPUT.relative_to(ROOT)} ({len(compact)} bytes) from {len(CSS)} byte source.')
