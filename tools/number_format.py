"""숫자 포맷팅 유틸리티."""


def parse_dsd_value(val_str):
    """DSD 숫자 문자열을 정수로 변환."""
    val_str = val_str.strip().replace(',', '').replace(' ', '')
    if not val_str or val_str in ('-', '－', '—', '–', ''):
        return 0
    negative = val_str.startswith('(') and val_str.endswith(')')
    if negative:
        val_str = val_str[1:-1]
    try:
        result = int(val_str)
        return -result if negative else result
    except ValueError:
        return None


def format_won(value, unit='won'):
    """원 단위 숫자를 DOCX 포맷으로 변환."""
    if value is None:
        return ''
    if unit == 'thousands':
        value = value // 1000
    elif unit == 'millions':
        value = value // 1000000
    if value == 0:
        return '-'
    if value < 0:
        return '({:,})'.format(abs(value))
    return '{:,}'.format(value)


def format_passthrough(val_str):
    """DSD 값을 단위 변환 없이 DOCX 포맷으로."""
    raw = val_str.replace(',', '').strip()
    if not raw or raw in ('-', '－', '—'):
        return '-'
    try:
        num = int(raw)
    except ValueError:
        return val_str
    if num == 0:
        return '-'
    if num < 0:
        return '({:,})'.format(abs(num))
    return '{:,}'.format(num)
