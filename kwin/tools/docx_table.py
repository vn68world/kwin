"""Render a body table from a DOCX without changing the source document."""


def render_docx_table(table, namespaces, render_paragraph):
    rows = []
    for row in table.findall('w:tr', namespaces):
        cells = []
        for cell in row.findall('w:tc', namespaces):
            paragraphs = cell.findall('w:p', namespaces)
            cells.append('<br>'.join(render_paragraph(p) for p in paragraphs))
        if cells:
            rows.append(cells)
    if not rows:
        return ''
    header = '<tr>' + ''.join(f'<th scope="col">{cell}</th>' for cell in rows[0]) + '</tr>'
    body = ''.join('<tr>' + ''.join(f'<td>{cell}</td>' for cell in row) + '</tr>' for row in rows[1:])
    return ('<p class="table-scroll-hint">Vuốt ngang để xem đầy đủ bảng.</p>'
            '<div class="table-scroll" role="region" aria-label="Bảng so sánh trong bài viết" tabindex="0">'
            '<table class="article-table"><thead>' + header + '</thead><tbody>' + body + '</tbody></table></div>')
