"""DSD 파서: 범용. 어떤 한국 기업의 DSD 파일이든 처리 가능."""

import json
import os
import re
import zipfile


def unpack_dsd(dsd_path, output_dir):
    """DSD(ZIP)를 해제하고 contents.xml 경로를 반환."""
    os.makedirs(output_dir, exist_ok=True)
    with zipfile.ZipFile(dsd_path, 'r') as z:
        z.extractall(output_dir)
    return os.path.join(output_dir, 'contents.xml')


def extract_text(xml_fragment):
    """XML 태그 제거 후 텍스트만 추출."""
    text = re.sub(r'<[^>]+>', '', xml_fragment)
    text = text.replace('&amp;cr;', '\n').replace('&amp;nbsp;', ' ')
    text = text.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    text = text.replace('&quot;', '"').replace('&apos;', "'")
    return text.strip()


def find_all_notes(content):
    """ID 속성으로 모든 주석을 찾는다 (가장 정확한 방법)."""
    id_pattern = re.compile(r'ID="(\d+)\.\s+([^"]+)"')
    notes = []
    seen = set()

    for m in id_pattern.finditer(content):
        num = m.group(1)
        if num not in seen and int(num) <= 99:
            seen.add(num)
            tag_start = content.rfind('<', 0, m.start())
            notes.append({
                'note_number': num,
                'title_ko': m.group(2).strip(),
                'start': tag_start if tag_start >= 0 else m.start(),
            })

    notes.sort(key=lambda x: x['start'])

    # end 설정
    for i in range(len(notes) - 1):
        notes[i]['end'] = notes[i + 1]['start']
    if notes:
        notes[-1]['end'] = len(content)

    # 각 주석에서 테이블/텍스트 추출
    for note in notes:
        section = content[note['start']:note['end']]

        # 테이블
        note['tables'] = []
        for tm in re.finditer(r'<TABLE[^>]*>(.*?)</TABLE>', section, re.DOTALL):
            rows = []
            for tr in re.finditer(r'<TR[^>]*>(.*?)</TR>', tm.group(0), re.DOTALL):
                cells = []
                for td in re.finditer(r'<T[DHU][^>]*>(.*?)</T[DHU]>', tr.group(1), re.DOTALL):
                    cells.append(extract_text(td.group(1)))
                if cells:
                    rows.append(cells)
            if rows:
                note['tables'].append({
                    'rows': rows,
                    'col_count': max(len(r) for r in rows),
                    'row_count': len(rows),
                    'unit': detect_unit(section[:tm.start()]),
                })
        note['table_count'] = len(note['tables'])

        # 텍스트
        text_only = re.sub(r'<TABLE[^>]*>.*?</TABLE>', '', section, flags=re.DOTALL)
        note['paragraphs'] = []
        for pm in re.finditer(r'<P[^>]*>(.*?)</P>', text_only, re.DOTALL):
            text = extract_text(pm.group(1))
            if text and text != '\n' and len(text) > 1:
                note['paragraphs'].append(text)

        # 정리
        del note['start']
        del note['end']

    return notes


def detect_unit(text):
    """텍스트에서 단위를 감지."""
    if '단위: 백만원' in text or '단위:백만원' in text:
        return 'millions'
    elif '단위: 천원' in text or '단위:천원' in text:
        return 'thousands'
    elif '단위: 원' in text or '단위:원' in text:
        return 'won'
    return 'won'


def parse_dsd(dsd_path, label='dsd'):
    """DSD 파일 전체 파싱."""
    work_dir = os.path.join(os.environ.get('TEMP', '/tmp'), f'dsd_{label}')
    xml_path = unpack_dsd(dsd_path, work_dir)

    with open(xml_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 회사명
    company = ''
    cm = re.search(r'<COMPANY-NAME[^>]*>([^<]+)</COMPANY-NAME>', content)
    if cm:
        company = cm.group(1)

    # 주석
    notes = find_all_notes(content)

    return {
        'label': label,
        'company': company,
        'notes': notes,
        'note_count': len(notes),
        'xml_path': xml_path,
    }
