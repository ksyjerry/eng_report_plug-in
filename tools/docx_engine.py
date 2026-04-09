"""DOCX 편집 엔진: 범용 프리미티브 함수 모음.

모든 주석 편집 코드에서 공통으로 사용하는 저수준 XML 편집 함수.
"""

import os
import random
import re
import shutil
import zipfile
from copy import deepcopy
from lxml import etree

NSW = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NSX = 'http://www.w3.org/XML/1998/namespace'
NS14 = 'http://schemas.microsoft.com/office/word/2010/wordml'


# ── 셀 읽기/쓰기 ──

def get_cell_text(row_elem, cell_idx):
    """행의 N번째 셀 텍스트를 반환."""
    cells = row_elem.findall('{%s}tc' % NSW)
    if cell_idx >= len(cells):
        return ''
    return ''.join(t.text or '' for t in cells[cell_idx].iter('{%s}t' % NSW)).strip()


def set_cell_text(row_elem, cell_idx, new_text):
    """행의 N번째 셀 텍스트를 교체. 서식(폰트, 정렬 등) 100% 보존."""
    cells = row_elem.findall('{%s}tc' % NSW)
    if cell_idx >= len(cells):
        return
    cell = cells[cell_idx]
    t_elements = list(cell.iter('{%s}t' % NSW))
    if t_elements:
        t_elements[0].text = new_text
        t_elements[0].set('{%s}space' % NSX, 'preserve')
        for t in t_elements[1:]:
            t.text = ''
    else:
        # 빈 셀: <w:r><w:t> 생성
        p = cell.find('{%s}p' % NSW)
        if p is None:
            p = etree.SubElement(cell, '{%s}p' % NSW)
        r = etree.SubElement(p, '{%s}r' % NSW)
        t = etree.SubElement(r, '{%s}t' % NSW)
        t.text = new_text
        t.set('{%s}space' % NSX, 'preserve')


def get_cell_gridspan(cell_elem):
    """셀의 gridSpan 값을 반환."""
    tcPr = cell_elem.find('{%s}tcPr' % NSW)
    if tcPr is not None:
        gs = tcPr.find('{%s}gridSpan' % NSW)
        if gs is not None:
            return int(gs.get('{%s}val' % NSW))
    return 1


# ── 행 조작 ──

def clone_row(row_elem):
    """행을 깊은 복사하고 paraId/textId를 재생성."""
    new_row = deepcopy(row_elem)
    for p in new_row.iter():
        for attr in ['paraId', 'textId']:
            full = '{%s}%s' % (NS14, attr)
            if full in p.attrib:
                p.attrib[full] = ''.join(random.choices('0123456789ABCDEF', k=8))
    return new_row


def insert_row_after(table_elem, ref_row_idx, new_row_elem):
    """ref_row_idx 행 뒤에 새 행을 삽입."""
    rows = table_elem.findall('{%s}tr' % NSW)
    if ref_row_idx < len(rows):
        rows[ref_row_idx].addnext(new_row_elem)


def delete_row(table_elem, row_idx):
    """row_idx 행을 삭제."""
    rows = table_elem.findall('{%s}tr' % NSW)
    if row_idx < len(rows):
        rows[row_idx].getparent().remove(rows[row_idx])


# ── 테이블 탐색 ──

def find_note_tables(tree, note_number, heading_style):
    """주석 번호로 해당 주석 영역 내의 모든 테이블을 반환.

    동적 탐색: 하드코딩 인덱스가 아닌, 주석 제목으로 영역을 찾는다.
    """
    body = tree.getroot().find('{%s}body' % NSW)
    all_elements = list(body)

    # 주석 제목 찾기
    note_start = None
    note_end = len(all_elements)

    for idx, elem in enumerate(all_elements):
        if elem.tag != '{%s}p' % NSW:
            continue
        pPr = elem.find('{%s}pPr' % NSW)
        if pPr is None:
            continue
        pStyle = pPr.find('{%s}pStyle' % NSW)
        if pStyle is None or pStyle.get('{%s}val' % NSW) != heading_style:
            continue

        texts = [t.text or '' for t in elem.iter('{%s}t' % NSW)]
        title = ''.join(texts).strip()

        m = re.match(r'^(\d+)\.', title)
        if not m or re.match(r'^\d+\.\d+', title):
            continue

        found_num = int(m.group(1))

        if found_num == int(note_number):
            note_start = idx
        elif note_start is not None and found_num > int(note_number):
            note_end = idx
            break

    if note_start is None:
        return []

    # 영역 내 테이블 수집
    tables = []
    for idx in range(note_start, note_end):
        elem = all_elements[idx]
        if elem.tag == '{%s}tbl' % NSW:
            tables.append(elem)

    return tables


def get_table_index(tree, table_elem):
    """테이블 element의 전체 인덱스를 반환."""
    all_tables = tree.findall('.//{%s}tbl' % NSW)
    for i, t in enumerate(all_tables):
        if t is table_elem:
            return i
    return -1


# ── 테이블 분석 ──

def analyze_table(table_elem):
    """테이블의 gridCol, 행 데이터, 열 역할을 분석."""
    grid = table_elem.find('.//{%s}tblGrid' % NSW)
    grid_cols = []
    if grid is not None:
        grid_cols = [int(c.get('{%s}w' % NSW)) for c in grid.findall('{%s}gridCol' % NSW)]

    rows = table_elem.findall('{%s}tr' % NSW)
    num_cols = len(grid_cols)

    # 유형 판별
    if num_cols == 8:
        ttype = 'A'
    elif num_cols == 7:
        ttype = 'B'
    elif num_cols == 13:
        ttype = 'C'
    elif num_cols == 15:
        ttype = 'D'
    elif num_cols >= 16:
        ttype = 'E'
    else:
        ttype = 'F'

    # 단위 감지
    unit = 'unknown'
    if rows:
        header = ''
        for cell in rows[0].findall('{%s}tc' % NSW):
            header += ''.join(t.text or '' for t in cell.iter('{%s}t' % NSW))
        if 'thousands' in header.lower():
            unit = 'thousands'
        elif 'millions' in header.lower():
            unit = 'millions'
        elif 'In Korean won' in header:
            unit = 'won'

    # 데이터 열
    data_cols = [i for i, w in enumerate(grid_cols) if w >= 800 and i > 0]

    return {
        'type': ttype,
        'grid_cols': grid_cols,
        'num_cols': num_cols,
        'data_cols': data_cols,
        'unit': unit,
        'row_count': len(rows),
    }


# ── 숫자 포맷팅 ──

def format_number(value, unit='thousands'):
    """숫자를 DOCX 포맷으로 변환."""
    if isinstance(value, str):
        raw = value.replace(',', '').strip()
        if not raw or raw in ('-', '－', '—', '–'):
            return '-'
        try:
            value = int(raw)
        except ValueError:
            return value  # 텍스트는 pass-through

    if unit == 'thousands':
        value = value // 1000
    elif unit == 'millions':
        value = value // 1000000

    if value == 0:
        return '-'
    elif value < 0:
        return '({:,})'.format(abs(value))
    return '{:,}'.format(value)


def format_number_passthrough(value_str):
    """DSD 값 문자열을 DOCX 포맷으로 변환 (단위 변환 없이)."""
    raw = value_str.replace(',', '').strip()
    if not raw or raw in ('-', '－', '—', '–', ''):
        return '-'
    try:
        num = int(raw)
    except ValueError:
        return value_str
    if num == 0:
        return '-'
    elif num < 0:
        return '({:,})'.format(abs(num))
    return '{:,}'.format(num)


# ── DOCX 패킹/언패킹 ──

def unpack_docx(docx_path, work_dir):
    """DOCX를 해제."""
    if os.path.exists(work_dir):
        shutil.rmtree(work_dir)
    os.makedirs(work_dir)
    with zipfile.ZipFile(docx_path, 'r') as z:
        z.extractall(work_dir)
    return os.path.join(work_dir, 'word', 'document.xml')


def repack_docx(work_dir, output_path):
    """작업 디렉토리를 DOCX로 재패킹."""
    if os.path.exists(output_path):
        os.remove(output_path)
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as z:
        ct = os.path.join(work_dir, '[Content_Types].xml')
        if os.path.exists(ct):
            z.write(ct, '[Content_Types].xml')
        for root_dir, dirs, files in os.walk(work_dir):
            for f in files:
                fp = os.path.join(root_dir, f)
                arc = os.path.relpath(fp, work_dir).replace(os.sep, '/')
                if arc == '[Content_Types].xml':
                    continue
                z.write(fp, arc)


# ── paraId 중복 제거 ──

def dedup_para_ids(content):
    """document.xml 내 paraId/textId 중복을 제거."""
    seen = set()

    def dedup(match):
        attr = match.group(1)
        old_id = match.group(2)
        key = (attr, old_id)
        if key in seen:
            new_id = ''.join(random.choices('0123456789ABCDEF', k=8))
            while (attr, new_id) in seen:
                new_id = ''.join(random.choices('0123456789ABCDEF', k=8))
            seen.add((attr, new_id))
            return 'w14:%s="%s"' % (attr, new_id)
        seen.add(key)
        return match.group(0)

    return re.sub(r'w14:(paraId|textId)="([0-9A-Fa-f]{8})"', dedup, content)
