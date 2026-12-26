# 브랜드 설정 불러오기 — thumb_c.py·card_photo.py 공통
# spec에 "brand": "brand_newbeauty.json" 처럼 넣으면 그 브랜드 색·이름·캐릭터로 바뀌어요. 없으면 찌야 기본값.
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))

def hexrgb(v):
    if isinstance(v, (list, tuple)): return tuple(v)
    v = v.lstrip('#'); return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))

def load(spec):
    b = spec.get('brand') or os.path.join(HERE, 'brand_jjiya.json')
    if isinstance(b, str):
        p = b if os.path.isabs(b) or os.path.isfile(b) else os.path.join(HERE, b)
        b = json.load(open(p, encoding='utf-8'))
    out = {}
    for k, v in b.items():
        out[k] = hexrgb(v) if isinstance(v, str) and v.startswith('#') else v
    if out.get('chars_dir') and not os.path.isabs(out['chars_dir']):
        out['chars_dir'] = os.path.join(HERE, out['chars_dir'])
    return out
