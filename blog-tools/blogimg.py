"""새로운뷰티 블로그 이미지 생성기 (1080x1080, 브랜드 색)"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys, os

BG = (250, 250, 247); INK = (36, 36, 36); GRAY = (232, 232, 229); YEL = (242, 203, 69)
_HERE = os.path.dirname(os.path.abspath(__file__))
# 2026-12-19 은지 님 요청: 제목 글씨를 ChatGPT 썸네일 기준으로 (두껍고 넓적한 둥근 고딕, 좁은 자간·행간)
TITLE_FONT = os.path.join(_HERE, 'fonts', 'Pretendard-Black.otf')
BLACK = TITLE_FONT if os.path.exists(TITLE_FONT) else '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BOLD = BLACK
T_STRETCH = 1.22   # 제목 가로 늘림(지피티 썸네일처럼 넓적하게)
T_TRACK = -0.01    # 자간(글자 크기 대비) — 좁게
T_LEAD = 1.12      # 행간(글자 크기 대비) — 좁게
T_MAXW = 980       # 제목 최대 폭(좌우 50px 여백)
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
LEAD = 1.06
STROKE = 7     # 제목 글자 흰 테두리(그림과 겹쳐도 잘 보이게)    # 행간(글자 크기 대비) — 좁게


def font(p, size):
    return ImageFont.truetype(p, size, index=1 if p.endswith('.ttc') else 0)


def title_mask(t, size):
    """제목 한 줄을 넓적하게 늘리고 자간을 좁힌 글자 모양(L 마스크)으로"""
    f = font(BLACK, size)
    tmp = ImageDraw.Draw(Image.new('L', (8, 8)))
    tr = T_TRACK * size
    W = int(sum(tmp.textlength(c, font=f) for c in t) + tr * max(len(t) - 1, 0) + size)
    m = Image.new('L', (W, int(size * 1.6)), 0); dm = ImageDraw.Draw(m)
    x = size / 2
    for c in t:
        dm.text((x, size * 0.2), c, font=f, fill=255)
        x += dm.textlength(c, font=f) + tr
    asc = font(BLACK, size).getbbox('가')  # 글자 높이 기준(줄마다 위치가 흔들리지 않게)
    top = int(size * 0.2 + asc[1]); bot = int(size * 0.2 + asc[3])
    bb = m.getbbox() or (0, 0, 1, 1)
    m = m.crop((bb[0], min(top, bb[1]), bb[2], max(bot, bb[3])))  # 쉼표·물음표 꼬리 안 잘리게
    return m.resize((max(1, int(m.width * T_STRETCH)), m.height), Image.LANCZOS)


def fit_title(lines, size, maxw=T_MAXW):
    while size > 40:
        if max(title_mask(t, size).width for t in lines) <= maxw:
            return size
        size -= 4
    return size


def draw_title(img, cx, y, t, size, ink=INK, stroke=True):
    """제목 줄을 img 위 (cx 가운데, y 위쪽)에 그림. stroke=True면 흰 테두리"""
    m = title_mask(t, size)
    x = int(cx - m.width / 2)
    if stroke:
        pad = STROKE
        big = Image.new('L', (m.width + pad * 2, m.height + pad * 2), 0); big.paste(m, (pad, pad))
        big = big.filter(ImageFilter.MaxFilter(pad * 2 + 1))
        img.paste(BG, (x - pad, int(y) - pad), big)
    img.paste(ink, (x, int(y)), m)
    return m.width, m.height


def fit_font(d, lines, path, start, maxw):
    """가장 긴 줄이 maxw 안에 들어오도록 글자 크기 자동 조절"""
    size = start
    while size > 40:
        f = font(path, size)
        if max(text_w(d, t, f)[0] for t in lines) <= maxw:
            return f, size
        size -= 4
    return font(path, size), size


def load_trim(name):
    """투명 PNG를 불러와 거의 투명한 가장자리까지 잘라냄"""
    c = Image.open(CHAR + name).convert('RGBA')
    bb = c.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    return c.crop(bb) if bb else c


def paste_top(img, name, top_y, cx, max_w=None):
    """캐릭터 머리를 top_y에 맞추고 바닥까지 채움. 전신 포즈는 위쪽 78%만 보이게(무릎 아래는 화면 밖)"""
    c = load_trim(name)
    avail = S - top_y
    show = 0.78 if c.height / c.width > 1.15 else 1.0
    h = int(avail / show)
    w = int(c.width * h / c.height)
    if max_w and w > max_w:
        w = max_w; h = int(c.height * w / c.width)
    c = c.resize((w, h), Image.LANCZOS)
    img.paste(c, (int(cx - w / 2), top_y), c)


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
    c = load_trim(name)
    if c.height / c.width > 1.15:  # 전신 포즈면 크게 키우고 무릎 아래는 화면 밖으로
        box_h = int(box_h * 1.35); bottom = bottom + int(box_h * 0.22)
    r = box_h / c.height; c = c.resize((int(c.width * r), box_h), Image.LANCZOS)
    img.paste(c, (int(cx - c.width / 2), bottom - box_h), c)


def thumb(out, title_lines, banner, char, char_h=None, prop=None, side=None):
    """썸네일: 캐릭터를 크게 깔고 제목을 위에 겹쳐 올림(제목은 흰 테두리)"""
    img = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(img)
    tmp = ImageDraw.Draw(Image.new('RGB', (S, S), BG))
    y_end = title_block(tmp, 40, title_lines, banner, size=166)
    top = y_end - 25                             # 배너 아래 여백과 살짝 겹치게(얼굴은 가리지 않음)
    if not prop:
        cx = S / 2 if not side else (S * 0.36 if side == 'left' else S * 0.64)
        paste_top(img, char, top, cx, max_w=S - 60)
    else:
        sd = auto_side(char, side, 'left')
        paste_top(img, char, top, S * 0.32 if sd == 'left' else S * 0.68, max_w=int(S * 0.56))
        px = (int(S * 0.56), S - 30) if sd == 'left' else (30, int(S * 0.44))
        paste_fit(img, prop, (px[0], y_end + 20, px[1], S - 20), align='bottom')
    title_block(d, 40, title_lines, banner, size=166)
    img.save(out, quality=92)


def checklist(out, title_hi, title_rest, items, char, char_h=None, side=None):
    """자가진단 카드: 제목·카드를 크게 채우고 캐릭터는 카드 가장자리와 살짝 겹치게"""
    side = auto_side(char, side, 'left')
    img = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(img)
    tsz = 124
    while True:  # 제목이 화면 밖으로 나가지 않게
        fT = font(BLACK, tsz)
        w1, h1, o1 = text_w(d, title_hi, fT); w2, _, _ = text_w(d, ' ' + title_rest, fT)
        if w1 + 56 + w2 <= S - 80 or tsz <= 70: break
        tsz -= 4
    x = S / 2 - (w1 + 56 + w2) / 2; y = 60
    d.rounded_rectangle((x, y, x + w1 + 56, y + h1 + 30), radius=22, fill=YEL)
    d.text((x + 28, y + 15 - o1), title_hi, font=fT, fill=INK)
    d.text((x + w1 + 56, y + 15 - o1), ' ' + title_rest, font=fT, fill=INK)
    top = y + h1 + 60
    n = len(items); gap = 22; rh = int((S - 40 - top - gap * (n - 1)) / n)
    cw = 720
    cx0 = S - 30 - cw if side == 'left' else 30
    fI, _ = fit_font(d, items, BLACK, 74, cw - 185)
    fN = font(BLACK, 58)
    # 캐릭터 먼저(카드 가장자리 뒤로 살짝 들어가게)
    c = load_trim(char)
    colw = (cx0 + 70) if side == 'left' else (S - (cx0 + cw) + 70)
    r = min((char_h or 760) / c.height, colw / c.width)
    c = c.resize((int(c.width * r), int(c.height * r)), Image.LANCZOS)
    ccx = colw / 2 if side == 'left' else S - colw / 2
    img.paste(c, (int(ccx - c.width / 2), S - c.height), c)
    y = top
    for i, t in enumerate(items, 1):
        d.rounded_rectangle((cx0, y, cx0 + cw, y + rh), radius=34, fill=GRAY)
        cy = y + rh / 2
        d.ellipse((cx0 + 40, cy - 45, cx0 + 130, cy + 45), fill=INK)
        nw, nh, no = text_w(d, str(i), fN)
        d.text((cx0 + 85 - nw / 2, cy - nh / 2 - no), str(i), font=fN, fill=YEL)
        tw, th, to = text_w(d, t, fI)
        d.text((cx0 + 160, cy - th / 2 - to), t, font=fI, fill=INK)
        y += rh + gap
    img.save(out, quality=92)

def paste_fit(img, name, box, align='center'):
    """box=(x0,y0,x1,y1) 안에 비율 유지해서 넣기"""
    c = load_trim(name)
    bw, bh = box[2] - box[0], box[3] - box[1]
    r = min(bw / c.width, bh / c.height); c = c.resize((int(c.width * r), int(c.height * r)), Image.LANCZOS)
    x = box[0] + (bw - c.width) // 2; y = box[3] - c.height if align == 'bottom' else box[1] + (bh - c.height) // 2
    img.paste(c, (x, y), c)


def title_block(d, y, title_lines, banner=None, size=118):
    """지피티 썸네일 기준 제목: 넓적하고 두꺼운 글씨, 좁은 자간·행간, 배너도 제목과 같은 크기"""
    img = d._image
    allw = list(title_lines) + ([banner] if banner else [])
    sz = fit_title(title_lines, size)
    bsz = min(sz, fit_title([banner], size, T_MAXW - 60)) if banner else sz  # 배너 글이 길면 배너만 살짝 작게
    for t in title_lines:
        _, h = draw_title(img, S / 2, y, t, sz)
        y += int(sz * T_LEAD)
    if banner:
        m = title_mask(banner, bsz)
        padx, pady = int(bsz * 0.26), int(bsz * 0.20)
        y0 = y + int(sz * 0.04)
        x0 = S / 2 - m.width / 2 - padx; x1 = S / 2 + m.width / 2 + padx
        y1 = y0 + m.height + pady * 2
        ImageDraw.Draw(img).rounded_rectangle((x0, y0, x1, y1), radius=int((y1 - y0) * 0.32), fill=YEL)
        draw_title(img, S / 2, y0 + pady, banner, bsz, stroke=False)
        y = y1
    return y


def compare(out, title_lines, left, right, good='left'):
    """좌우 비교: left/right = {"char":파일,"label":"글자"} — good 쪽에 O, 반대쪽에 X"""
    img = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(img)
    y = title_block(d, 60, title_lines, size=120) + 20
    fL = font(BLACK, 70); fB = font(BLACK, 74)
    for i, side in enumerate([left, right]):
        x0 = 24 + i * 528; x1 = x0 + 504
        d.rounded_rectangle((x0, y, x1, S - 24), radius=36, fill=GRAY)
        paste_fit(img, side['char'], (x0 + 10, y + 20, x1 - 10, S - 110), align='bottom')
        ok = (good == 'left') == (i == 0)
        cx = (x0 + x1) / 2
        mx, my = x0 + 66, y + 66
        d.ellipse((mx - 48, my - 48, mx + 48, my + 48), fill=YEL if ok else INK)
        mark = 'O' if ok else 'X'
        w, h, o = text_w(d, mark, fB); d.text((mx - w / 2, my - h / 2 - o), mark, font=fB, fill=INK if ok else BG)
        banner_line(d, cx, S - 118, side['label'], fL, fill=YEL if ok else BG)
    img.save(out, quality=92)


def icons3(out, title_lines, items, banner=None, char=None):
    """아이콘 3개 + 짧은 설명: items=[{"icon":"소품/파일.png","cap":"글자"},...]"""
    img = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(img)
    y = title_block(d, 60, title_lines, banner, size=124) + 30
    fC, _ = fit_font(d, [it['cap'] for it in items[:3]], BLACK, 66, 300)
    bottom = S - (300 if char else 24)
    for i, it in enumerate(items[:3]):
        x0 = 24 + i * 352; x1 = x0 + 328
        d.rounded_rectangle((x0, y, x1, bottom), radius=32, fill=GRAY)
        paste_fit(img, it['icon'], (x0 + 14, y + 14, x1 - 14, bottom - 100))
        plain_line(d, (x0 + x1) / 2, bottom - 88, it['cap'], fC)
    if char:
        paste_char(img, char, 300, S / 2, S)
    img.save(out, quality=92)


def scene(out, bg, title_lines, banner, char, char_h=None, side=None, box_alpha=95):
    """배경 있는 그림(측정실 등)을 화면 가득 깔고, 캐릭터를 합성한 뒤 제목을 맨 위에 올림"""
    img = Image.new('RGB', (S, S), BG)
    b = Image.open(CHAR + bg).convert('RGB')
    r = max(S / b.width, S / b.height); b = b.resize((int(b.width * r), int(b.height * r)), Image.LANCZOS)
    b = b.crop(((b.width - S) // 2, (b.height - S) // 2, (b.width - S) // 2 + S, (b.height - S) // 2 + S))
    img.paste(b, (0, 0))
    tmp = ImageDraw.Draw(Image.new('RGB', (S, S), BG))
    y_end = title_block(tmp, SAFE_TOP - 30, title_lines, banner, size=124)
    side = auto_side(char, side, 'right')
    cx = S * 0.72 if side == 'right' else S * 0.28
    paste_top(img, char, y_end - 10, cx, max_w=int(S * 0.6))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle((SAFE_X - 60, SAFE_TOP - 70, S - SAFE_X + 60, y_end + 24), radius=36, fill=(250, 250, 247, box_alpha))  # 반투명 흰 상자: 배경이 비쳐 보이게 (글자는 흰 테두리로 가독성 유지)
    title_block(d, SAFE_TOP - 30, title_lines, banner, size=124)
    img.save(out, quality=92)

if __name__ == '__main__':
    # 사용법: python3 blogimg.py spec.json
    # spec = [{"type":"thumb","out":"a.jpg","title":["줄1","줄2"],"banner":"키워드","char":"파일.png"},
    #         {"type":"checklist","out":"b.jpg","hi":"1분","rest":"자가진단","items":["..","..",".."],"char":"파일.png"}]
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    for s in spec:
        if s['type'] == 'thumb':
            thumb(s['out'], s['title'], s['banner'], s['char'], s.get('char_h'), s.get('prop'), s.get('side'))
        elif s['type'] == 'checklist':
            checklist(s['out'], s['hi'], s['rest'], s['items'], s['char'], s.get('char_h'), s.get('side'))
        elif s['type'] == 'compare':
            compare(s['out'], s['title'], s['left'], s['right'], s.get('good', 'left'))
        elif s['type'] == 'icons3':
            icons3(s['out'], s['title'], s['items'], s.get('banner'), s.get('char'))
        elif s['type'] == 'scene':
            scene(s['out'], s['bg'], s['title'], s.get('banner'), s['char'], s.get('char_h'), s.get('side'), s.get('box_alpha', 95))
        print('made', s['out'])
