# 찌야 썸네일 C 템플릿 (실사 사진 + 아래 남색 띠 + 찌야)
# 사용: python3 thumb_c.py spec.json
# spec.json 예:
# {"photo": "photo.jpg", "out": "thumb.jpg",
#  "keyword": "오사카 항공권", "line2": "하루 차이로", "hook": "6.5만 원 더 내요",
#  "pose": "c17", "note": "12/27 조회 · Trip.com",
#  "chars_dir": "찌야캐릭터 폴더", "font": "GmarketSansMedium.ttf"}
import json, sys, os
import brand as BR
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

S = 1080
BAND_Y = 700
NAVY = (12, 34, 70)
YEL = (255, 222, 40)
DARK = (25, 22, 20)
WHITE = (255, 255, 255)
NOTE = (190, 200, 215)

HERE = os.path.dirname(os.path.abspath(__file__))

def load_font(path, size):
    return ImageFont.truetype(path, size)

class T:
    """G마켓 산스 Medium + 굵기 보정. 공백 글리프가 없는 웹폰트도 되도록 단어 단위로 그림."""
    def __init__(self, path):
        self.path = path
    def f(self, size):
        return load_font(self.path, size)
    def bold(self, size):
        return max(0, min(3, round(size / 50)))
    def width(self, d, t, size):
        f = self.f(size); sp = size * 0.28
        ws = t.split(' ')
        return sum(d.textlength(w, font=f) for w in ws) + sp * (len(ws) - 1) + 2 * self.bold(size)
    def draw(self, d, xy, t, size, fill, stroke=0, sfill=WHITE):
        f = self.f(size); e = self.bold(size); sp = size * 0.28
        x, y = xy
        for layer in (0, 1):
            cx = x
            for w in t.split(' '):
                if layer == 0 and stroke:
                    d.text((cx, y), w, font=f, fill=sfill, stroke_width=stroke + e, stroke_fill=sfill)
                if layer == 1:
                    d.text((cx, y), w, font=f, fill=fill, stroke_width=e, stroke_fill=fill)
                cx += d.textlength(w, font=f) + sp
    def fit(self, d, t, maxw, start, minimum=30):
        s = start
        while self.width(d, t, s) > maxw and s > minimum:
            s -= 2
        return s

def apply_brand(spec):
    global NAVY, YEL, DARK, WHITE, NOTE, BAND_TXT, PCOL, PCON, CHARS, BAND_A
    b = BR.load(spec)
    BAND_A = b.get('thumb_band_alpha', 1.0)
    NAVY = b['thumb_band']; BAND_TXT = b['thumb_band_text']; YEL = b['accent']; DARK = b['on_accent']
    WHITE = b['light']; NOTE = b['note_on_light'] if b['thumb_band'] == b['light'] else b['note_on_dark']
    PCOL = b.get('photo_color', 1.0); PCON = b.get('photo_contrast', 1.0); CHARS = b.get('chars_dir')

def photo(path):
    im = Image.open(path).convert('RGB')
    w, h = im.size; m = min(w, h)
    im = im.crop(((w - m) // 2, (h - m) // 2, (w - m) // 2 + m, (h - m) // 2 + m)).resize((S, S), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(PCOL)
    im = ImageEnhance.Contrast(im).enhance(PCON)
    return im.convert('RGBA')

def char(path, h):
    c = Image.open(path).convert('RGBA'); c = c.crop(c.getbbox())
    r = h / c.height
    return c.resize((int(c.width * r), h), Image.LANCZOS)

def make(spec):
    apply_brand(spec)
    font = T(spec.get('font') or os.path.join(HERE, 'GmarketSansMedium.ttf'))
    im = photo(spec['photo'])
    d = ImageDraw.Draw(im)
    # 띠
    # 띠: 반투명 + 띠 뒤 사진만 살짝 흐리게 (은지 님 2026-12-27 "배경이 잘려서 답답하지 않되 가독성은 좋게")
    ba = spec.get('band_alpha', BAND_A)
    if ba < 1:
        reg = im.crop((0, BAND_Y, S, S)).filter(ImageFilter.GaussianBlur(spec.get('band_blur', 10)))
        im.paste(reg, (0, BAND_Y))
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rectangle((0, BAND_Y, S, S), fill=tuple(NAVY) + (int(255 * ba),))
        im = Image.alpha_composite(im, ov)
        d = ImageDraw.Draw(im)
    else:
        d.rectangle((0, BAND_Y, S, S), fill=NAVY)
    d.rectangle((0, BAND_Y, S, BAND_Y + 12), fill=YEL)
    # 찌야 (왼쪽, 띠 위로 튀어나오게)
    cdir = spec.get('chars_dir') or CHARS or os.path.join(HERE, 'chars')
    pose = spec.get('pose', 'c17')
    cp = os.path.join(cdir, pose + '.png') if not os.path.isfile(pose) else pose
    if os.path.isfile(cp):
        c = char(cp, spec.get('char_h', 400))
    else:  # 캐릭터 파일이 아직 없으면 자리만 표시
        c = Image.new('RGBA', (300, spec.get('char_h', 400)), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
        cd.rounded_rectangle((4, 4, 296, c.height - 4), 24, outline=YEL, width=6)
        cd.text((40, c.height // 2 - 20), '캐릭터 자리', font=load_font(os.path.join(HERE, 'Pretendard-Bold.ttf'), 40), fill=YEL)
    cx, cy = 18, S - c.height - 6
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    a = c.split()[3].point(lambda v: int(v * 0.45))
    blk = Image.new('RGBA', c.size, (0, 0, 0, 255)); blk.putalpha(a)
    sh.paste(blk, (cx + 10, cy + 14), blk)
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12)))
    im.paste(c, (cx, cy), c)
    d = ImageDraw.Draw(im)
    # 글씨 영역
    x0 = cx + c.width + 18
    maxw = S - 40 - x0
    s1 = font.fit(d, spec['keyword'], maxw, 104, 56)
    font.draw(d, (x0, BAND_Y + 40), spec['keyword'], s1, BAND_TXT)
    y = BAND_Y + 40 + s1 + 22
    if spec.get('line2'):
        s2 = font.fit(d, spec['line2'], maxw, 60, 36)
        font.draw(d, (x0, y), spec['line2'], s2, BAND_TXT)
        y += s2 + 22
    hook = spec['hook']
    padx, pady = 18, 8
    s3 = font.fit(d, hook, maxw - 2 * padx, 92, 44)
    f3 = font.f(s3); bb = d.textbbox((0, 0), hook.replace(' ', ''), font=f3)
    hw = font.width(d, hook, s3); hh = bb[3] - bb[1]
    if y + hh + 2 * pady > S - 58:
        y = S - 58 - hh - 2 * pady
    d.rounded_rectangle((x0, y, x0 + hw + 2 * padx, y + hh + 2 * pady), 14, fill=YEL)
    font.draw(d, (x0 + padx, y + pady - bb[1]), hook, s3, DARK)
    # 조회 기준
    if spec.get('note'):
        nf = load_font(spec.get('note_font') or os.path.join(HERE, 'Pretendard-Bold.ttf'), 22)
        w = d.textlength(spec['note'], font=nf)
        d.text((S - 30 - w, S - 34), spec['note'], font=nf, fill=NOTE)
    out = spec.get('out', 'thumb.jpg')
    im.convert('RGB').save(out, quality=92)
    return out

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    print(make(spec))
