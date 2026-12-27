# 정보 카드 B 스타일 — 실사 사진 꽉 채움 + 위 흰 큰 제목(그림자) + 아래 검은 그라데이션 위 설명·표·체크·노란 알약 버튼
# (은지 님 2026-12-27 결정: 새로운뷰티 본문 정보 카드는 이 스타일, 썸네일은 thumb_c.py C 디자인)
# 사용: python3 card_overlay.py spec.json   spec = {"brand":"brand_newbeauty.json","cards":[{...},{...}]}
# 카드 하나: {"photo":..,"out":..,"badge":"작은 머리말","title":["1~3줄"],"rows":[["왼쪽","오른쪽"],..],
#            "checks":["체크 1",..(3~6개)],"body":["설명 1~3줄"],"cta":"버튼 문구(→ 자동)","note":"맨 아래 작은 글씨",
#            "w":1080,"h":1350, "focus":0.5 (사진 세로 자르기 위치 0=위 1=아래), "top_dark":0.38 (제목 뒤 어둡게, 밝은 사진이면 0.5~0.6)}
import json, sys, os
import brand as BR
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.join(HERE, 'GmarketSansMedium.ttf')
PR = os.path.join(HERE, 'Pretendard-Bold.ttf')


def cover(p, w, h, focus=0.5, col=1.0, con=1.0):
    im = Image.open(p).convert('RGB')
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - w) // 2
    y = int((im.height - h) * focus)
    im = im.crop((x, y, x + w, y + h))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(col)).enhance(con)
    return im.convert('RGBA')


def words(d, xy, t, f, size, fill, stroke=0, sfill=None):
    """G마켓 산스는 공백 글리프가 없어서 단어 단위로 그려요."""
    x, y = xy
    for w in t.split(' '):
        d.text((x, y), w, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill or fill)
        x += d.textlength(w, font=f) + size * 0.28


def words_w(d, t, f, size):
    ws = t.split(' ')
    return sum(d.textlength(w, font=f) for w in ws) + size * 0.28 * (len(ws) - 1)


def make(c, b):
    w, h = c.get('w', 1080), c.get('h', 1350)
    LIGHT = b['light']; ACC = b['accent']; ON = b['on_accent']; NOTE = b.get('note_on_dark', (200, 200, 196))
    im = cover(c['photo'], w, h, c.get('focus', 0.5), b.get('photo_color', 1.0), b.get('photo_contrast', 1.0))
    d0 = ImageDraw.Draw(im)
    x = 70
    maxw = w - 2 * x
    # 아래 덩어리 높이 계산
    fr = ImageFont.truetype(PR, 40); fb = ImageFont.truetype(PR, 44); fc = ImageFont.truetype(PR, 42)
    blk = 0
    blk += len(c.get('rows', [])) * 62 + (10 if c.get('rows') else 0)
    blk += len(c.get('checks', [])) * 74 + (10 if c.get('checks') else 0)
    blk += len(c.get('body', [])) * 70
    if c.get('cta'): blk += 14 + 92
    blk += 80  # note 자리
    by0 = h - 30 - blk
    # 그라데이션: 덩어리 위 260px부터 진해짐 + 위쪽 살짝 어둡게(제목 읽힘)
    g0 = max(int(h * 0.30), by0 - 220)
    mask = Image.new('L', (1, h))
    for y in range(h):
        bot = 0 if y < g0 else min(1, (y - g0) / max(1, (by0 - 20 - g0))) ** 0.9 * 0.88
        top = max(0, 1 - y / (h * 0.42)) * c.get('top_dark', 0.38)
        mask.putpixel((0, y), int(255 * max(bot, top)))
    dark = Image.new('RGBA', (w, h), (15, 15, 15, 255)); dark.putalpha(mask.resize((w, h)))
    im = Image.alpha_composite(im, dark)
    d = ImageDraw.Draw(im)
    # 머리말
    if c.get('badge'):
        f = ImageFont.truetype(PR, 34)
        d.rectangle((x, 58, x + 9, 98), fill=ACC)
        d.text((x + 26, 57), c['badge'], font=f, fill=LIGHT)
    # 제목 (가장 긴 줄이 폭에 맞게)
    ts = c.get('tsize', 118)
    while ts > 60 and max(words_w(d, ln, ImageFont.truetype(GM, ts), ts) for ln in c['title']) > maxw:
        ts -= 4
    f = ImageFont.truetype(GM, ts)
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    y = 150
    for ln in c['title']:
        words(sd, (x, y), ln, f, ts, (0, 0, 0, 170), 10, (0, 0, 0, 170)); y += int(ts * 1.18)
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(im)
    y = 150
    for ln in c['title']:
        words(d, (x, y), ln, f, ts, LIGHT, 2); y += int(ts * 1.18)
    # 아래 덩어리
    by = by0
    for a, bb in c.get('rows', []):
        d.text((x, by), a, font=fr, fill=LIGHT)
        tw = d.textlength(bb, font=fr); d.text((w - x - tw, by), bb, font=fr, fill=ACC); by += 62
    if c.get('rows'): by += 10
    for t in c.get('checks', []):
        d.rounded_rectangle((x, by + 4, x + 44, by + 48), 8, outline=ACC, width=4)
        d.text((x + 66, by), t, font=fb, fill=LIGHT); by += 74
    if c.get('checks'): by += 10
    for t in c.get('body', []):
        d.text((x + 6, by), t, font=fb, fill=LIGHT); by += 70
    if c.get('cta'):
        t = '→ ' + c['cta']; bb = d.textbbox((0, 0), t, font=fc); tw = bb[2] - bb[0]; th = bb[3] - bb[1]
        by += 14
        d.rounded_rectangle((x, by, x + tw + 48, by + th + 40), 16, fill=ACC)
        d.text((x + 24, by + 20 - bb[1]), t, font=fc, fill=ON)
    fn = ImageFont.truetype(PR, 24)
    if c.get('note'): d.text((x, h - 56), c['note'], font=fn, fill=NOTE)
    bt = b.get('brand_text')
    if bt:
        tw = d.textlength(bt, font=fn); d.text((w - x - tw, h - 56), bt, font=fn, fill=NOTE)
    im.convert('RGB').save(c['out'], quality=92)
    return c['out']


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    b = BR.load(spec)
    for c in spec.get('cards', [spec]):
        print(make(c, b))
