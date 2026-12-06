"""새로운뷰티 블로그 이미지 생성기 (1080x1080, 브랜드 색)"""
from PIL import Image, ImageDraw, ImageFont
import sys, os

BG = (250, 250, 247); INK = (36, 36, 36); GRAY = (232, 232, 229); YEL = (242, 203, 69)
BLACK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
import json
CHAR = os.environ.get('CHAR_DIR', '/mnt/user-data/uploads/비포에프터/치비캐릭터/')
try:
    FACING = json.load(open(os.path.join(os.path.dirname(__file__), 'assets.json'), encoding='utf-8')).get('facing', {})
except Exception:
    FACING = {}


def auto_side(char, given=None, default='left'):
    """캐릭터가 내용 쪽을 바라보도록 놓일 자리(left/right) 결정"""
    if given:
        return given
    f = FACING.get(char, 'front')
    return 'left' if f == 'right' else 'right' if f == 'left' else default
S = 1080
SAFE_X = 100   # 좌우 여백(썸네일 잘림 방지)
SAFE_TOP = 110  # 위 여백
LEAD = 1.06    # 행간(글자 크기 대비) — 좁게


def font(p, size):
    return ImageFont.truetype(p, size, index=1)


def fit_font(d, lines, path, start, maxw):
    """가장 긴 줄이 maxw 안에 들어오도록 글자 크기 자동 조절"""
    size = start
    while size > 40:
        f = font(path, size)
        if max(text_w(d, t, f)[0] for t in lines) <= maxw:
            return f, size
        size -= 4
    return font(path, size), size


def text_w(d, t, f):
    b = d.textbbox((0, 0), t, font=f)
    return b[2] - b[0], b[3] - b[1], b[1]


def banner_line(d, cx, y, t, f, pad=(28, 14), fill=YEL, ink=INK):
    """노란 배너 위 글자 (글자 정가운데)"""
    w, h, off = text_w(d, t, f)
    x0 = cx - w / 2 - pad[0]; x1 = cx + w / 2 + pad[0]
    y0 = y; y1 = y + h + pad[1] * 2
    d.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=fill)
    d.text((cx - w / 2, y0 + pad[1] - off), t, font=f, fill=ink)
    return y1


def plain_line(d, cx, y, t, f, ink=INK):
    w, h, off = text_w(d, t, f)
    d.text((cx - w / 2, y - off), t, font=f, fill=ink)
    return y + h


def paste_char(img, name, box_h, cx, bottom):
    c = Image.open(CHAR + name).convert('RGBA')
    bb = c.getbbox(); c = c.crop(bb)
    if c.height / c.width > 1.15:  # 전신 포즈면 크게 키우고 무릎 아래는 화면 밖으로
        box_h = int(box_h * 1.5); bottom = bottom + int(box_h * 0.28)
    r = box_h / c.height; c = c.resize((int(c.width * r), box_h), Image.LANCZOS)
    img.paste(c, (int(cx - c.width / 2), bottom - box_h), c)


def thumb(out, title_lines, banner, char, char_h=520, prop=None, side=None):
    img = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(img)
    y = title_block(d, SAFE_TOP, title_lines, banner, size=128)
    room = S - y - 30
    if not prop:
        cx = S / 2 if not side else (S * 0.36 if side == 'left' else S * 0.64)
        paste_char(img, char, min(char_h, room), cx, S)
    else:
        sd = auto_side(char, side, 'left')
        paste_char(img, char, min(char_h, room), S * 0.36 if sd == 'left' else S * 0.64, S)
        px = (int(S * 0.6), S - SAFE_X) if sd == 'left' else (SAFE_X, int(S * 0.4))
        paste_fit(img, prop, (px[0], S - min(380, room), px[1], S - 50))
    img.save(out, quality=92)


def checklist(out, title_hi, title_rest, items, char, char_h=500, side=None):
    """자가진단 카드. 캐릭터가 카드 쪽을 보게 자동 배치"""
    side = auto_side(char, side, 'left')
    img = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(img)
    fT = font(BLACK, 112)
    w1, h1, o1 = text_w(d, title_hi, fT); w2, _, _ = text_w(d, ' ' + title_rest, fT)
    x = S / 2 - (w1 + 56 + w2) / 2; y = SAFE_TOP - 10
    d.rounded_rectangle((x, y, x + w1 + 56, y + h1 + 28), radius=20, fill=YEL)
    d.text((x + 28, y + 14 - o1), title_hi, font=fT, fill=INK)
    d.text((x + w1 + 56, y + 14 - o1), ' ' + title_rest, font=fT, fill=INK)
    y = y + h1 + 70
    cw = 600
    cx0 = S - SAFE_X + 50 - cw if side == 'left' else SAFE_X - 40
    fI, _ = fit_font(d, items, BLACK, 64, cw - 150)
    fN = font(BLACK, 52)
    for i, t in enumerate(items, 1):
        d.rounded_rectangle((cx0, y, cx0 + cw, y + 180), radius=30, fill=GRAY)
        d.ellipse((cx0 + 26, y + 50, cx0 + 106, y + 130), fill=INK)
        nw, nh, no = text_w(d, str(i), fN)
        d.text((cx0 + 66 - nw / 2, y + 90 - nh / 2 - no), str(i), font=fN, fill=YEL)
        tw, th, to = text_w(d, t, fI)
        d.text((cx0 + 130, y + 90 - th / 2 - to), t, font=fI, fill=INK)
        y += 205
    # 캐릭터: 카드 옆 빈 칸 가운데
    free = (10, cx0 + 30) if side == 'left' else (cx0 + cw - 30, S - 10)
    c = Image.open(CHAR + char).convert('RGBA'); c = c.crop(c.getbbox())
    r = min(char_h / c.height, (free[1] - free[0]) / c.width)
    c = c.resize((int(c.width * r), int(c.height * r)), Image.LANCZOS)
    img.paste(c, (int((free[0] + free[1]) / 2 - c.width / 2), S - c.height - 20), c)
    img.save(out, quality=92)

def paste_fit(img, name, box, align='center'):
    """box=(x0,y0,x1,y1) 안에 비율 유지해서 넣기"""
    c = Image.open(CHAR + name).convert('RGBA'); c = c.crop(c.getbbox())
    bw, bh = box[2] - box[0], box[3] - box[1]
    r = min(bw / c.width, bh / c.height); c = c.resize((int(c.width * r), int(c.height * r)), Image.LANCZOS)
    x = box[0] + (bw - c.width) // 2; y = box[3] - c.height if align == 'bottom' else box[1] + (bh - c.height) // 2
    img.paste(c, (x, y), c)


def title_block(d, y, title_lines, banner=None, size=118):
    """굵은 제목(행간 좁게) + 노란 배너. 화면 안전구역 안에서 자동 크기 조절"""
    maxw = S - SAFE_X * 2
    f1, sz = fit_font(d, title_lines, BLACK, size, maxw)
    for t in title_lines:
        w, h, off = text_w(d, t, f1)
        d.text((S / 2 - w / 2, y - off), t, font=f1, fill=INK)
        y += int(sz * LEAD)
    if banner:
        fb, bsz = fit_font(d, [banner], BLACK, sz, maxw - 60)
        y = banner_line(d, S / 2, y + 14, banner, fb, pad=(30, 12))
    return y


def compare(out, title_lines, left, right, good='left'):
    """좌우 비교: left/right = {"char":파일,"label":"글자"} — good 쪽에 O, 반대쪽에 X"""
    img = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(img)
    y = title_block(d, SAFE_TOP - 20, title_lines, size=104) + 30
    fL = font(BLACK, 62); fB = font(BLACK, 70)
    for i, side in enumerate([left, right]):
        x0 = 40 + i * 520; x1 = x0 + 480
        d.rounded_rectangle((x0, y, x1, S - 70), radius=36, fill=GRAY)
        paste_fit(img, side['char'], (x0 + 30, y + 110, x1 - 30, S - 180), align='bottom')
        ok = (good == 'left') == (i == 0)
        cx = (x0 + x1) / 2
        d.ellipse((cx - 44, y + 24, cx + 44, y + 112), fill=YEL if ok else INK)
        mark = 'O' if ok else 'X'
        w, h, o = text_w(d, mark, fB); d.text((cx - w / 2, y + 68 - h / 2 - o), mark, font=fB, fill=INK if ok else BG)
        banner_line(d, cx, S - 165, side['label'], fL, fill=YEL if ok else BG)
    img.save(out, quality=92)


def icons3(out, title_lines, items, banner=None, char=None):
    """아이콘 3개 + 짧은 설명: items=[{"icon":"소품/파일.png","cap":"글자"},...]"""
    img = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(img)
    y = title_block(d, SAFE_TOP - 20, title_lines, banner, size=104) + 40
    fC, _ = fit_font(d, [it['cap'] for it in items[:3]], BLACK, 58, 290)
    bottom = S - (330 if char else 90)
    for i, it in enumerate(items[:3]):
        x0 = 40 + i * 340; x1 = x0 + 320
        d.rounded_rectangle((x0, y, x1, bottom), radius=32, fill=GRAY)
        paste_fit(img, it['icon'], (x0 + 40, y + 30, x1 - 40, bottom - 110))
        plain_line(d, (x0 + x1) / 2, bottom - 85, it['cap'], fC)
    if char:
        paste_char(img, char, 300, S / 2, S)
    img.save(out, quality=92)


def scene(out, bg, title_lines, banner, char, char_h=560, side=None):
    """배경 있는 그림(측정실 등)을 화면 가득 깔고, 위에 제목·캐릭터를 합성"""
    img = Image.new('RGB', (S, S), BG)
    b = Image.open(CHAR + bg).convert('RGB')
    r = max(S / b.width, S / b.height); b = b.resize((int(b.width * r), int(b.height * r)), Image.LANCZOS)
    b = b.crop(((b.width - S) // 2, (b.height - S) // 2, (b.width - S) // 2 + S, (b.height - S) // 2 + S))
    img.paste(b, (0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    # 제목 뒤 반투명 흰 상자(배경 위에서도 글씨가 잘 보이게)
    tmp = Image.new('RGB', (S, S)); td = ImageDraw.Draw(tmp)
    y_end = title_block(td, SAFE_TOP, title_lines, banner, size=112)
    d.rounded_rectangle((SAFE_X - 40, SAFE_TOP - 40, S - SAFE_X + 40, y_end + 30), radius=36, fill=(250, 250, 247, 225))
    title_block(d, SAFE_TOP, title_lines, banner, size=112)
    side = auto_side(char, side, 'right')
    cx = S * 0.72 if side == 'right' else S * 0.28
    paste_char(img, char, min(char_h, S - y_end - 40), cx, S)
    img.save(out, quality=92)


if __name__ == '__main__':
    # 사용법: python3 blogimg.py spec.json
    # spec = [{"type":"thumb","out":"a.jpg","title":["줄1","줄2"],"banner":"키워드","char":"파일.png"},
    #         {"type":"checklist","out":"b.jpg","hi":"1분","rest":"자가진단","items":["..","..",".."],"char":"파일.png"}]
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    for s in spec:
        if s['type'] == 'thumb':
            thumb(s['out'], s['title'], s['banner'], s['char'], s.get('char_h', 520), s.get('prop'), s.get('side'))
        elif s['type'] == 'checklist':
            checklist(s['out'], s['hi'], s['rest'], s['items'], s['char'], s.get('char_h', 500), s.get('side'))
        elif s['type'] == 'compare':
            compare(s['out'], s['title'], s['left'], s['right'], s.get('good', 'left'))
        elif s['type'] == 'icons3':
            icons3(s['out'], s['title'], s['items'], s.get('banner'), s.get('char'))
        elif s['type'] == 'scene':
            scene(s['out'], s['bg'], s['title'], s.get('banner'), s['char'], s.get('char_h', 560), s.get('side'))
        print('made', s['out'])
