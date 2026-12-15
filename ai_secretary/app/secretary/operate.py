"""第3回：予定の変更案。モデルは案を返すだけで、保存はしない。

保存するのは秘書アプリで、主催者が画面で確定したときだけ（store.py の approve）。
"""
import json
import re

TIME = re.compile(r'^([01]?\d|2[0-3]):([0-5]\d)$')


def build_proposal_prompt(instructions, request, state_line):
    """変更案を頼む文章。確定に使う合言葉（token）は入れない（モデルは確定の操作ができない）"""
    return '\n'.join([instructions, '', state_line, '', '【主催者の頼み】', request])


def parse_proposal(output):
    """モデルの出力から、変更後の集合時刻（HH:MM）を取り出す。読めなければ None"""
    match = re.search(r'\{.*?\}', output, re.S)
    if not match:
        return None
    try:
        value = json.loads(match.group(0)).get('meet_time')
    except (json.JSONDecodeError, AttributeError):
        return None
    m = TIME.match(str(value).strip()) if value is not None else None
    return f'{int(m.group(1)):02d}:{m.group(2)}' if m else None
