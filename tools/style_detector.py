"""스타일 자동 감지: DOCX의 스타일, 테이블 구조를 자동으로 파악."""

import re
from lxml import etree

NSW = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'


def detect_note_heading_style(tree):
    """주석 제목에 사용되는 pStyle 값을 자동 감지."""
    body = tree.getroot().find('{%s}body' % NSW)

    style_counts = {}
    for p in body.findall('{%s}p' % NSW):
        pPr = p.find('{%s}pPr' % NSW)
        if pPr is None:
            continue
        pStyle = pPr.find('{%s}pStyle' % NSW)
        if pStyle is None:
            continue
        style_val = pStyle.get('{%s}val' % NSW)

        texts = [t.text or '' for t in p.iter('{%s}t' % NSW)]
        title = ''.join(texts).strip()

        if re.match(r'^\d{1,2}\.\s', title) and not re.match(r'^\d+\.\d+', title):
            style_counts[style_val] = style_counts.get(style_val, 0) + 1

    if style_counts:
        return max(style_counts, key=style_counts.get)
    return None


def detect_all(tree):
    """DOCX 프로파일 전체를 감지."""
    heading_style = detect_note_heading_style(tree)

    # 주석 수 세기
    body = tree.getroot().find('{%s}body' % NSW)
    note_count = 0
    note_numbers = []
    for p in body.findall('{%s}p' % NSW):
        pPr = p.find('{%s}pPr' % NSW)
        if pPr is None:
            continue
        pStyle = pPr.find('{%s}pStyle' % NSW)
        if pStyle is None or pStyle.get('{%s}val' % NSW) != heading_style:
            continue
        texts = [t.text or '' for t in p.iter('{%s}t' % NSW)]
        title = ''.join(texts).strip()
        m = re.match(r'^(\d+)\.', title)
        if m and not re.match(r'^\d+\.\d+', title):
            note_count += 1
            note_numbers.append(int(m.group(1)))

    # 테이블 수
    tables = tree.findall('.//{%s}tbl' % NSW)

    return {
        'note_heading_style': heading_style,
        'note_count': note_count,
        'note_numbers': sorted(note_numbers),
        'table_count': len(tables),
    }
