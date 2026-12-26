# 찌야 정보 카드 — 실사 배경 + 그라데이션 + 큰 제목 + 찌야 (2026-12-27 은지 님 결정)
# 사용: python3 card_photo.py spec.json   (spec에 "cards": [ {...}, {...} ] 여러 장 가능)
# 카드 하나 예:
# {"photo": "photo.jpg", "out": "c01.jpg",
#  "badge": "하루 차이",                 # 왼쪽 위 빨간 막대 + 노란 작은 글씨
#  "title": ["3/15 출발이면", "6.5만 원 아껴요"],   # 큰 제목(1~3줄)
#  "body": ["3/16 출발은 32.3만 원이라", "하루만 당겨도 이만큼 달라요."],  # 아래 설명(1~4줄)
#  "rows": [["라피트 α", "약 35분"], ["공항급행", "약 43분"]],   # (선택) 표 같은 줄
#  "cta": "저장해 두고 여행 친구에게 공유해요",   # (선택) 빨간 버튼 띠
#  "pose": "c12", "note": "12/27 조회 · Trip.com"}
import json, sys, os
import brand as BR
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

W, H = 1080, 1350
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.join(HERE, 'GmarketSansMedium.ttf')
PR = os.path.join(HERE, 'Pretendard-Bold.ttf')
# 색감은 썸네일(thumb_c.py)과 같게 — 은지 님 2026-12-27 "카드색감은 썸네일과 맞춰줘"
WHITE = (255, 255, 255); NAVY_T = (12, 34, 70); YEL = (255, 222, 40); DARK = (25, 22, 20)
NOTE = (190, 200, 215); NAVY_DEEP = (6, 18, 40)
CREAM = WHITE; RED = YEL; GRAYS = NAVY_DEEP

def f(path, size): return ImageFont.truetype(path, size)

def words_width(d, t, font, size):
    sp = size * 0.28; ws = t.split(' ')
    return sum(d.textlength(w, font=font) for w in ws) + sp * (len(ws) - 1)

def draw_words(d, xy, t, font, size, fill, stroke=0, sfill=None, bold=0):
    sp = size * 0.28; x, y = xy
    for layer in (0, 1):
        cx = x
        for w in t.split(' '):
            if layer == 0 and stroke:
                d.text((cx, y), w, font=font, fill=sfill, stroke_width=stroke + bold, stroke_fill=sfill)
            if layer == 1:
                d.text((cx, y), w, font=font, fill=fill, stroke_width=bold, stroke_fill=fill)
            cx += d.textlength(w, font=font) + sp

def apply_brand(c):
    global NAVY_T, NAVY_DEEP, YEL, DARK, WHITE, NOTE, CREAM, GRAYS, RED, BRAND_TEXT, NOTE_L, PANEL_DEF, ALPHA_MIN, PCOL, PCON, CHARS
    b = BR.load(c)
    NAVY_T = b['main']; NAVY_DEEP = b['main_deep']; YEL = b['accent']; DARK = b['on_accent']
    WHITE = b['light']; NOTE = b['note_on_dark']; NOTE_L = b['note_on_light']
    CREAM = WHITE; GRAYS = NAVY_DEEP; RED = YEL
    BRAND_TEXT = b['brand_text']; PANEL_DEF = b.get('panel', 'auto'); ALPHA_MIN = b.get('panel_alpha_min', 150)
    PCOL = b.get('photo_color', 1.0); PCON = b.get('photo_contrast', 1.0); CHARS = b.get('chars_dir')

def cover(path):
    im = Image.open(path).convert('RGB')
    r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
    x = (im.width - W) // 2; y = (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    im = ImageEnhance.Brightness(im).enhance(0.92)
    im = ImageEnhance.Color(im).enhance(PCOL); im = ImageEnhance.Contrast(im).enhance(PCON)
    return im.convert('RGBA')

def grad(im, top, bot, a0, a1):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(top, bot):
        a = int(a0 + (a1 - a0) * (y - top) / max(1, bot - top))
        d.line((0, y, W, y), fill=NAVY_DEEP + (a,))
    return Image.alpha_composite(im, ov)

def content_top(c):
    by = H - 90
    if c.get('cta'): by -= 126
    by -= len(c.get('body', [])) * 72
    if c.get('rows'): by -= 24 + len(c['rows']) * 96
    return by

from PIL import ImageStat
NAVY = (28, 34, 52)

def pick_panel(photo, box, mode='auto'):
    g = photo.convert('L').crop(box); st = ImageStat.Stat(g)
    mean, sd = st.mean[0], st.stddev[0]
    if mode == 'auto': mode = 'white' if mean >= 128 else 'black'
    # 사진이 복잡(sd 큼)할수록, 패널과 사진 밝기가 반대일수록 더 불투명하게
    busy = min(1.0, sd / 70)
    if mode == 'white':
        a = 165 + int(60 * busy) + (25 if mean < 128 else 0)
    else:
        a = 150 + int(60 * busy) + (25 if mean >= 128 else 0)
    return mode, max(ALPHA_MIN, min(a, 235)), round(mean), round(sd)

def make(c):
    # 정보 카드: 위 제목은 남색 그라데이션, 아래 내용은 사진 밝기에 맞춘 반투명 패널
    # (은지 님 2026-12-27 "체크리스트 뿐만 아니라 정보카드도 다 지금같은 규칙으로")
    base = cover(c['photo'])
    im = grad(base, 0, 640, 185, 0)
    top = content_top(c)
    pt = top - 50; box = (50, pt, W - 50, H - 30)
    mode, a, mean, sd = pick_panel(base, box, c.get('panel', PANEL_DEF))
    blur = im.crop(box).filter(ImageFilter.GaussianBlur(6)); im.paste(blur, box[:2])
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle(box, 34, fill=WHITE + (a,) if mode == 'white' else NAVY_T + (a,))
    im = Image.alpha_composite(im, ov)
    ImageDraw.Draw(im).rounded_rectangle((box[0] + 34, pt - 4, box[2] - 34, pt + 4), 4, fill=YEL)
    txt = NAVY_T if mode == 'white' else WHITE
    key = NAVY_T if mode == 'white' else YEL
    sub = NOTE_L if mode == 'white' else NOTE
    # 찌야: 패널 오른쪽 위에 걸치게
    pose = c.get('pose', 'c13')
    cp = pose if os.path.isfile(pose) else os.path.join(c.get('chars_dir') or CHARS or os.path.join(HERE, 'chars'), pose + '.png')
    if os.path.isfile(cp):
        ch = Image.open(cp).convert('RGBA'); ch = ch.crop(ch.getbbox())
        hh = c.get('char_h', 320); ch = ch.resize((int(ch.width * hh / ch.height), hh), Image.LANCZOS)
        cx, cy = W - ch.width - 50, min(c.get('char_y', 10000), pt - hh + 70)
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        blk = Image.new('RGBA', ch.size, (0, 0, 0, 255)); blk.putalpha(ch.split()[3].point(lambda v: int(v * 0.45)))
        sh.paste(blk, (cx + 8, cy + 12), blk)
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
        im.paste(ch, (cx, cy), ch)
    d = ImageDraw.Draw(im)
    y = 70
    if c.get('badge'):
        bf = f(GM, 44); bw = words_width(d, c['badge'], bf, 44)
        d.rounded_rectangle((64, y, 64 + bw + 40, y + 66), 14, fill=YEL)
        draw_words(d, (84, y + 12), c['badge'], bf, 44, DARK, bold=1)
        y += 110
    tmax = W - 128 if not c.get('title_narrow') else 700
    for line in c['title']:
        s = 150; tf = f(GM, s)
        while words_width(d, line, tf, s) > tmax and s > 60: s -= 4; tf = f(GM, s)
        s = min(s, c.get('title_size', 132)); tf = f(GM, s)
        draw_words(d, (64, y), line, tf, s, CREAM, stroke=6, sfill=GRAYS, bold=2)
        y += int(s * 1.18)
    by = H - 90
    if c.get('cta'):
        cf = f(GM, 46); cw = words_width(d, '→ ' + c['cta'], cf, 46)
        by -= 96
        d.rounded_rectangle((90, by, 90 + cw + 56, by + 84), 16, fill=YEL)
        draw_words(d, (118, by + 16), '→ ' + c['cta'], cf, 46, DARK, bold=1)
        by -= 30
    body = c.get('body', []); bf = f(PR, 50)
    by -= len(body) * 72
    for i, line in enumerate(body):
        d.text((100, by + i * 72), line, font=bf, fill=txt)
    rows = c.get('rows', [])
    if rows:
        by -= 24 + len(rows) * 96
        rf = f(GM, 46); vf = f(PR, 46)
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        rfill = NAVY_T + (22,) if mode == 'white' else WHITE + (40,)
        for i in range(len(rows)):
            yy = by + i * 96
            od.rounded_rectangle((90, yy, W - 90, yy + 80), 18, fill=rfill)
        im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
        for i, (k, v) in enumerate(rows):
            yy = by + i * 96
            draw_words(d, (118, yy + 16), k, rf, 46, key, bold=1)
            vw = d.textlength(v, font=vf)
            d.text((W - 118 - vw, yy + 14), v, font=vf, fill=txt)
    if c.get('note'):
        d.text((100, H - 78), c['note'], font=f(PR, 24), fill=sub)
    w = d.textlength(BRAND_TEXT, font=f(PR, 26))
    d.text((W - 100 - w, H - 80), BRAND_TEXT, font=f(PR, 26), fill=NAVY_T if mode == 'white' else YEL)
    im.convert('RGB').save(c.get('out', 'card.jpg'), quality=90)
    print(f"  panel={mode} alpha={a} (photo mean {mean}, sd {sd})")
    return c.get('out')

# ── 체크리스트 카드 (2026-12-27 은지 님: "체크리스트도 실사이미지에 따라 텍스트 배경 불투명한 흰색이나 블랙 불투명 조절해서 가독성 높여줘")
# spec: {"photo","out","badge","title":[...],"checks":["항공권 날짜·가격 다시 확인", ...],
#        "panel":"auto"|"white"|"black" (기본 auto: 사진 밝기로 고름), "pose","note"}
def make_checks(c):
    base = cover(c['photo'])
    im = grad(base, 0, 640, 185, 0)
    d = ImageDraw.Draw(im)
    y = 70
    if c.get('badge'):
        bf = f(GM, 44); bw = words_width(d, c['badge'], bf, 44)
        d.rounded_rectangle((64, y, 64 + bw + 40, y + 66), 14, fill=YEL)
        draw_words(d, (84, y + 12), c['badge'], bf, 44, DARK, bold=1); y += 110
    tmax = 700
    for line in c['title']:
        s = 150; tf = f(GM, s)
        while words_width(d, line, tf, s) > tmax and s > 60: s -= 4; tf = f(GM, s)
        s = min(s, c.get('title_size', 116)); tf = f(GM, s)
        draw_words(d, (64, y), line, tf, s, CREAM, stroke=6, sfill=GRAYS, bold=2)
        y += int(s * 1.18)
    items = c['checks']; rh = 104 if len(items) <= 6 else 92
    pb = H - 60; pt = pb - (len(items) * rh + 120)
    pt = max(pt, y + 30)
    box = (50, pt, W - 50, pb)
    mode, a, mean, sd = pick_panel(base, box, c.get('panel', PANEL_DEF))
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    fill = (255, 255, 255, a) if mode == 'white' else NAVY_T + (a,)
    od.rounded_rectangle(box, 34, fill=fill)
    # 패널 뒤 사진을 살짝 흐리게(가독성)
    blur = im.crop(box).filter(ImageFilter.GaussianBlur(6))
    im.paste(blur, box[:2])
    im = Image.alpha_composite(im, ov)
    ImageDraw.Draw(im).rounded_rectangle((box[0] + 34, box[1] - 4, box[2] - 34, box[1] + 4), 4, fill=YEL)
    # 찌야: 패널 오른쪽 위 모서리에 걸치게
    pose = c.get('pose', 'c11')
    cp = pose if os.path.isfile(pose) else os.path.join(c.get('chars_dir') or CHARS or os.path.join(HERE, 'chars'), pose + '.png')
    if os.path.isfile(cp):
        ch = Image.open(cp).convert('RGBA'); ch = ch.crop(ch.getbbox())
        hh = c.get('char_h', 300); ch = ch.resize((int(ch.width * hh / ch.height), hh), Image.LANCZOS)
        cx, cy = W - ch.width - 50, pt - hh + 70
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        blk = Image.new('RGBA', ch.size, (0, 0, 0, 255)); blk.putalpha(ch.split()[3].point(lambda v: int(v * 0.45)))
        sh.paste(blk, (cx + 8, cy + 12), blk)
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
        im.paste(ch, (cx, cy), ch)
    d = ImageDraw.Draw(im)
    txt = NAVY_T if mode == 'white' else WHITE
    boxc = NAVY_T if mode == 'white' else YEL
    sub = NOTE_L if mode == 'white' else NOTE
    tf = f(PR, 46); nf = f(GM, 44)
    yy = pt + 56
    for i, t in enumerate(items):
        d.rounded_rectangle((100, yy + 4, 148, yy + 52), 10, outline=boxc, width=5)
        num = f'{i+1}.'
        d.text((176, yy + 2), num, font=tf, fill=boxc)
        d.text((176 + d.textlength(num, font=tf) + 14, yy + 2), t, font=tf, fill=txt)
        if i < len(items) - 1:
            d.line((176, yy + rh - 18, W - 110, yy + rh - 18), fill=sub + ((60,) if False else ()), width=1)
        yy += rh
    if c.get('note'):
        d.text((100, pb - 52), c['note'], font=f(PR, 26), fill=sub)
    w = d.textlength(BRAND_TEXT, font=f(PR, 28))
    d.text((W - 100 - w, pb - 54), BRAND_TEXT, font=f(PR, 28), fill=NAVY_T if mode == 'white' else YEL)
    im.convert('RGB').save(c.get('out', 'card.jpg'), quality=90)
    print(f"  panel={mode} alpha={a} (photo mean {mean}, sd {sd})")
    return c.get('out')

# ── 날짜별 요금 그래프 카드 (은지 님 2026-12-27: "막대차트말고 그래프형식으로 … 나라별 건기 우기도 표시하거나 여행하기 좋은 시기도 그래프에 표기")
# spec: {"photo","out","badge","title":[..],"fares":[["2027-03-01",274200], ...] (날짜순),
#        "unit":"만 원", "seasons":[{"from":"2027-03-20","to":"2027-03-31","label":"벚꽃 시즌","kind":"good"|"rain"|"dry"|"peak"}],
#        "avg": 290000 (선택, 평균선), "mark":"low" (가장 싼 날 표시, 기본) 또는 날짜, "pose","note"}
import datetime as _dt
def _d(v): return _dt.date.fromisoformat(v)
SEASON_COL = {'good': None, 'dry': (255, 196, 120), 'rain': (110, 150, 200), 'peak': (230, 110, 110)}

def make_chart(c):
    base = cover(c['photo'])
    im = grad(base, 0, 640, 185, 0)
    d = ImageDraw.Draw(im)
    y = 70
    if c.get('badge'):
        bf = f(GM, 44); bw = words_width(d, c['badge'], bf, 44)
        d.rounded_rectangle((64, y, 64 + bw + 40, y + 66), 14, fill=YEL)
        draw_words(d, (84, y + 12), c['badge'], bf, 44, DARK, bold=1); y += 110
    for line in c['title']:
        s = 150; tf = f(GM, s)
        while words_width(d, line, tf, s) > 700 and s > 60: s -= 4; tf = f(GM, s)
        s = min(s, c.get('title_size', 104)); tf = f(GM, s)
        draw_words(d, (64, y), line, tf, s, CREAM, stroke=6, sfill=GRAYS, bold=2)
        y += int(s * 1.18)
    pt = max(y + 40, 470); box = (40, pt, W - 40, H - 30)
    # 그래프는 늘 밝은 패널 위(선·영역이 잘 보이게)
    blur = im.crop(box).filter(ImageFilter.GaussianBlur(8)); im.paste(blur, box[:2])
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle(box, 34, fill=WHITE + (238,))
    im = Image.alpha_composite(im, ov)
    ImageDraw.Draw(im).rounded_rectangle((box[0] + 34, pt - 4, box[2] - 34, pt + 4), 4, fill=YEL)
    fares = [(_d(a), v) for a, v in c['fares']]
    d0, d1 = fares[0][0], fares[-1][0]; span = max(1, (d1 - d0).days)
    vals = [v for _, v in fares]; lo, hi = min(vals), max(vals)
    rng = (hi - lo) or hi * 0.1; vmin, vmax = lo - rng * 0.5, hi + rng * 0.15
    seasons = c.get('seasons', [])
    L, R = box[0] + 170, box[2] - 50
    T = pt + (150 if seasons else 90); B = box[3] - 150
    X = lambda dt: L + (R - L) * (dt - d0).days / span
    Y = lambda v: B - (B - T) * (v - vmin) / (vmax - vmin)
    unit = c.get('unit', '만 원'); div = 10000 if unit == '만 원' else 1
    fmt = lambda v: (f"{v/div:.1f}".rstrip('0').rstrip('.') + unit) if div != 1 else f"{v:,}{unit}"
    # 시즌 띠
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    lab = []
    for sz in seasons:
        a, b = max(_d(sz['from']), d0), min(_d(sz['to']), d1)
        if a > b: continue
        x0, x1 = X(a), X(b) if b != d1 else R
        col = SEASON_COL.get(sz.get('kind', 'good')) or YEL
        od.rectangle((x0, T - 10, x1, B), fill=col + (70,))
        od.rectangle((x0, T - 10, x1, T - 2), fill=col + (230,))
        lab.append((x0, x1, sz['label'], col))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    lf = f(PR, 30)
    for x0, x1, t, col in lab:
        tw = d.textlength(t, font=lf); cx = max(L, min((x0 + x1) / 2 - tw / 2, R - tw))
        d.rounded_rectangle((cx - 14, T - 70, cx + tw + 14, T - 22), 12, fill=col if col != YEL else YEL)
        d.text((cx, T - 66), t, font=lf, fill=DARK if col in (YEL, SEASON_COL['dry']) else WHITE)
    # 눈금
    af = f(PR, 28); txt = NAVY_T; sub = NOTE_L
    for i in range(4):
        v = vmin + (vmax - vmin) * (i + 0.5) / 4; yy = Y(v)
        d.line((L, yy, R, yy), fill=sub + (90,) if len(sub) == 3 else sub, width=1)
        t = fmt(round(v, -3)); d.text((L - 14 - d.textlength(t, font=af), yy - 16), t, font=af, fill=sub)
    if c.get('avg'):
        ya = Y(c['avg']); xx = L
        while xx < R: d.line((xx, ya, min(xx + 18, R), ya), fill=sub, width=3); xx += 32
        t = '평균 ' + fmt(c['avg']); d.text((R - d.textlength(t, font=af), ya - 38), t, font=af, fill=sub)
    # x 라벨: 시작·끝·주 단위
    step = max(1, len(fares) // 5); lastx = -999
    for i, (dt, v) in enumerate(fares):
        if i % step == 0 or i == len(fares) - 1:
            t = f"{dt.month}/{dt.day}"; xx = X(dt)
            if xx - lastx < 110: continue
            d.text((xx - d.textlength(t, font=af) / 2, B + 16), t, font=af, fill=sub); lastx = xx
    # 선 + 아래 영역
    pts = [(X(dt), Y(v)) for dt, v in fares]
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.polygon(pts + [(pts[-1][0], B), (pts[0][0], B)], fill=NAVY_T + (34,))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    d.line(pts, fill=NAVY_T, width=7, joint='curve')
    for p in pts: d.ellipse((p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5), fill=NAVY_T)
    # 표시할 날
    mark = c.get('mark', 'low')
    mi = vals.index(lo) if mark == 'low' else [a for a, _ in c['fares']].index(mark)
    mx, my = pts[mi]
    d.ellipse((mx - 18, my - 18, mx + 18, my + 18), fill=YEL, outline=NAVY_T, width=5)
    t1 = f"{fares[mi][0].month}/{fares[mi][0].day} 출발"; t2 = fmt(fares[mi][1])
    f1, f2 = f(PR, 32), f(GM, 50)
    bw = max(d.textlength(t1, font=f1), words_width(d, t2, f2, 50)) + 40
    bx = min(max(mx - bw / 2, L), R - bw); by = my + 34
    if by + 112 > B - 4: by = my - 150
    d.rounded_rectangle((bx, by, bx + bw, by + 112), 18, fill=NAVY_T)
    d.text((bx + 20, by + 10), t1, font=f1, fill=WHITE)
    draw_words(d, (bx + 20, by + 50), t2, f2, 50, YEL, bold=1)
    # 찌야
    pose = c.get('pose', 'c12')
    cp = pose if os.path.isfile(pose) else os.path.join(c.get('chars_dir') or CHARS or os.path.join(HERE, 'chars'), pose + '.png')
    if os.path.isfile(cp):
        ch = Image.open(cp).convert('RGBA'); ch = ch.crop(ch.getbbox())
        hh = c.get('char_h', 300); ch = ch.resize((int(ch.width * hh / ch.height), hh), Image.LANCZOS)
        im.paste(ch, (W - ch.width - 50, pt - hh + 60), ch); d = ImageDraw.Draw(im)
    if c.get('note'):
        d.text((box[0] + 50, box[3] - 62), c['note'], font=f(PR, 26), fill=sub)
    w = d.textlength(BRAND_TEXT, font=f(PR, 28))
    d.text((box[2] - 50 - w, box[3] - 64), BRAND_TEXT, font=f(PR, 28), fill=NAVY_T)
    im.convert('RGB').save(c.get('out', 'chart.jpg'), quality=90)
    return c.get('out')

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    for c in spec.get('cards', [spec]):
        c.setdefault('brand', spec.get('brand')) if spec.get('brand') else None
        apply_brand(c)
        print(make_chart(c) if c.get('fares') else make_checks(c) if c.get('checks') else make(c))
