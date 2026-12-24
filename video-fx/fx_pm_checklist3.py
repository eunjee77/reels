"""인스타 릴스 이펙트 오버레이 (PM 영양제 사기 전 체크 3가지 (위쪽 한 줄씩 체크리스트+①②③ 진행 점, ✅, 약 복용자 안내 띠, 식탁 vs 서랍 투표 버튼 탭, 제품 이름표), 2026-12-24)
사용법: SRC=원본.mp4 python3 fx_vitamind_ox.py stills 12 21.3  (확인용 정지 화면)
       SRC=원본.mp4 python3 fx_vitamind_ox.py render 결과.mp4
새 영상은 build() 안의 타임라인(시작·끝 초, 위치)만 영상 내용에 맞게 바꿔서 씀.
"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = os.environ.get("SRC", "input.mp4")  # 원본 영상 경로
W, H, FPS = 1080, 1920, 30
S = 2  # supersample
WHITE = (250, 250, 247); BLACK = (36, 36, 36); GRAY = (232, 232, 229); YEL = (236, 190, 62); RED = (214, 36, 48)
RED = (226, 58, 52)
BLK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
BLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_fc = {}
def font(sz, black=True):
    k = (sz, black)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(BLK if black else BLD, sz * S, index=1)
    return _fc[k]
_emo = ImageFont.truetype(EMO, 109)
def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=_emo, embedded_color=True)
    im = im.crop(im.getbbox())
    r = size * S / max(im.size)
    return im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)

def tw(text, f):
    b = f.getbbox(text); return b[2] - b[0]

def rich_line(d, cx, y, segs, f, color=BLACK, hl=YEL, hlcolor=BLACK):
    """segs: list of (text, highlight). draws centered at cx, top y (in S units)."""
    full = "".join(t for t, _ in segs)
    fb = f.getbbox(full)
    x = cx - (fb[0] + fb[2]) / 2
    asc, desc = f.getmetrics()
    vp = 7 * S
    for t, h in segs:
        b = f.getbbox(t)
        if h:
            pad = 10 * S
            d.rounded_rectangle([x + b[0] - pad, y + fb[1] - vp, x + b[2] + pad, y + fb[3] + vp], radius=8 * S, fill=hl)
        d.text((x, y), t, font=f, fill=hlcolor if h else color)
        x += f.getlength(t)
    return asc + desc

K = 1.0
def finish(im):
    im = im.resize((max(1, int(im.width / S * K)), max(1, int(im.height / S * K))), Image.LANCZOS)
    return np.array(im)

def ctext(d, cx, cy, text, f, fill):
    b = f.getbbox(text)
    band = f.getbbox("가나다라")
    d.text((cx - (b[0] + b[2]) / 2, cy - (band[1] + band[3]) / 2), text, font=f, fill=fill)

def mk(k, fn, *a, **kw):
    global K
    old = K; K = k
    try: return fn(*a, **kw)
    finally: K = old

def canvas(w, h):
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

def shadow_box(d, box, r, fill, outline=None, ow=0, sh=True):
    x0, y0, x1, y1 = box
    if sh:
        d.rounded_rectangle([x0 + 4 * S, y0 + 7 * S, x1 + 4 * S, y1 + 7 * S], radius=r, fill=(0, 0, 0, 60))
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=ow)

# ---------------- sprites ----------------
def title_card():
    w, h = 860, 220
    im, d = canvas(w, h)
    shadow_box(d, [10 * S, 10 * S, (w - 14) * S, (h - 18) * S], 26 * S, WHITE + (240,))
    f = font(64)
    rich_line(d, w * S / 2, 26 * S, [("창가 햇볕이면", False)], f)
    # second line + OX badge
    f2 = font(64)
    segs = [("비타민D", True), (" 될까?", False)]
    total = sum(tw(t, f2) for t, _ in segs) + 120 * S
    x0 = w * S / 2 - total / 2
    rich_line(d, x0 + (total - 120 * S) / 2, 108 * S, segs, f2)
    bx = x0 + total - 104 * S
    d.rounded_rectangle([bx, 124 * S, bx + 104 * S, 184 * S], radius=12 * S, fill=BLACK)
    ctext(d, bx + 52 * S, 154 * S, "OX", font(42), YEL)
    return finish(im)

def q_card(q, l1, l2, hlword=None):
    w, h = 900, 276
    im, d = canvas(w, h)
    shadow_box(d, [10 * S, 40 * S, (w - 14) * S, (h - 22) * S], 24 * S, BLACK + (238,))
    # Q pill
    fq = font(34)
    pw = tw(q, fq) + 44 * S
    d.rounded_rectangle([w * S / 2 - pw / 2, 14 * S, w * S / 2 + pw / 2, 66 * S], radius=26 * S, fill=YEL)
    ctext(d, w * S / 2, 40 * S, q, fq, BLACK)
    f = font(60)
    for i, line in enumerate([l1, l2]):
        segs = []
        if hlword and hlword in line:
            a, b = line.split(hlword, 1); segs = [(a, False), (hlword, True), (b, False)]
        else:
            segs = [(line, False)]
        rich_line(d, w * S / 2, (74 + i * 78) * S, segs, f, color=WHITE, hlcolor=BLACK)
    return finish(im)

def underline():
    im, d = canvas(760, 20)
    d.rounded_rectangle([0, 0, 760 * S, 14 * S], radius=7 * S, fill=YEL)
    return finish(im)

def ox_sticker(ch, size=190, ring=YEL):
    im, d = canvas(size, size)
    m = 8 * S
    d.rounded_rectangle([m + 5 * S, m + 9 * S, size * S - m + 5 * S, size * S - m + 9 * S], radius=26 * S, fill=(0, 0, 0, 70))
    d.rounded_rectangle([m, m, size * S - m, size * S - m], radius=26 * S, fill=WHITE, outline=BLACK, width=8 * S)
    c = size * S / 2; r = size * S * 0.27; lw = int(size * S * 0.1)
    if ch == "O":
        d.ellipse([c - r, c - r, c + r, c + r], outline=ring if ring else BLACK, width=lw)
        d.ellipse([c - r - lw * 0.15, c - r - lw * 0.15, c + r + lw * 0.15, c + r + lw * 0.15], outline=BLACK, width=int(lw * 0.18))
        d.ellipse([c - r + lw * 0.85, c - r + lw * 0.85, c + r - lw * 0.85, c + r - lw * 0.85], outline=BLACK, width=int(lw * 0.18))
    else:
        for a, b in [((c - r, c - r), (c + r, c + r)), ((c + r, c - r), (c - r, c + r))]:
            d.line([a, b], fill=BLACK, width=lw + int(lw * 0.35))
        for a, b in [((c - r, c - r), (c + r, c + r)), ((c + r, c - r), (c - r, c + r))]:
            d.line([a, b], fill=RED if ring == RED else YEL, width=lw)
    return finish(im)

def big_x():
    sz = 640
    im, d = canvas(sz, sz)
    c = sz * S / 2; r = sz * S * 0.36; lw = int(sz * S * 0.15)
    for col, ww in [((0, 0, 0, 120), lw + 40 * S), (BLACK, lw + 26 * S), (RED, lw)]:
        off = 12 * S if col[3:] == (120,) else 0
        for a, b in [((c - r, c - r), (c + r, c + r)), ((c + r, c - r), (c - r, c + r))]:
            d.line([(a[0] + off, a[1] + off), (b[0] + off, b[1] + off)], fill=col, width=ww)
    return finish(im)

def big_o():
    sz = 600
    im, d = canvas(sz, sz)
    c = sz * S / 2; r = sz * S * 0.33; lw = int(sz * S * 0.12)
    d.ellipse([c - r + 12 * S, c - r + 12 * S, c + r + 12 * S, c + r + 12 * S], outline=(0, 0, 0, 110), width=lw + 26 * S)
    d.ellipse([c - r - 13 * S, c - r - 13 * S, c + r + 13 * S, c + r + 13 * S], outline=BLACK, width=lw + 26 * S)
    d.ellipse([c - r, c - r, c + r, c + r], outline=YEL, width=lw)
    return finish(im)

def pill(text, size=40, bg=YEL, fg=BLACK, emo=None, outline=True):
    f = font(size)
    lines = text.split("\n")
    em = emoji(emo, int(size * 1.05)) if emo else None
    ew = em.width + 14 * S if em else 0
    asc_box = f.getbbox("가나다라Ag")
    gh = asc_box[3] - asc_box[1]            # glyph height (S units)
    lh = int(gh * 1.45)
    tw_max = max(tw(l, f) for l in lines)
    padx, pady = int(size * 0.75) * S, int(size * 0.42) * S
    w = (tw_max + ew + 2 * padx) // S + 12
    h = (gh + lh * (len(lines) - 1) + 2 * pady) // S + 14
    im, d = canvas(w, h)
    r = min((h - 14) // 2, 40) if len(lines) > 1 else (h - 14) // 2
    shadow_box(d, [4 * S, 4 * S, (w - 8) * S, (h - 10) * S], r * S, bg, outline=BLACK if outline else None, ow=4 * S)
    cx = (w - 4) * S / 2; cy = (h - 6) * S / 2
    block = gh + lh * (len(lines) - 1)
    top = cy - block / 2
    x0 = cx - (tw_max + ew) / 2
    if em:
        im.alpha_composite(em, (int(x0), int(cy - em.height / 2)))
    for i, l in enumerate(lines):
        lc = top + i * lh + gh / 2
        lx = x0 + ew + tw_max / 2 if not em else x0 + ew + tw(l, f) / 2
        b_ = f.getbbox(l)
        # center horizontally by glyph box, vertically by common glyph band so lines align
        d.text((lx - (b_[0] + b_[2]) / 2, lc - (asc_box[1] + asc_box[3]) / 2), l, font=f, fill=fg)
    return finish(im)

def info_card(title, items, w=900, h=300, title_hl=None, card_bg=WHITE):
    """items: list of (emoji, label, x_center) drawn as tiles; returns card base + tile sprites list"""
    im, d = canvas(w, h)
    shadow_box(d, [10 * S, 10 * S, (w - 14) * S, (h - 18) * S], 24 * S, card_bg + (242,))
    f = font(46)
    if title_hl:
        a, b = title.split(title_hl, 1)
        rich_line(d, w * S / 2, 26 * S, [(a, False), (title_hl, True), (b, False)], f)
    else:
        rich_line(d, w * S / 2, 26 * S, [(title, False)], f)
    return finish(im)

def tile(em, label, tw_=170, th=170, bg=GRAY):
    im, d = canvas(tw_, th)
    d.rounded_rectangle([4 * S, 4 * S, (tw_ - 4) * S, (th - 4) * S], radius=20 * S, fill=bg, outline=BLACK, width=4 * S)
    e = emoji(em, 74)
    im.alpha_composite(e, (int(tw_ * S / 2 - e.width / 2), 20 * S))
    f = font(31)
    ctext(d, tw_ * S / 2, (th - 36) * S, label, f, BLACK)
    return finish(im)

def sun_window_card():
    w, h = 300, 330
    im, d = canvas(w, h)
    shadow_box(d, [8 * S, 8 * S, (w - 12) * S, (h - 16) * S], 22 * S, WHITE)
    # window
    x0, y0, x1, y1 = 40 * S, 40 * S, (w - 52) * S, 230 * S
    d.rectangle([x0, y0, x1, y1], fill=(255, 238, 180), outline=BLACK, width=8 * S)
    d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=BLACK, width=6 * S)
    d.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], fill=BLACK, width=6 * S)
    e = emoji("☀️", 90)
    im.alpha_composite(e, (int(x0 + 20 * S), int(y0 + 14 * S)))
    f = font(30)
    t = "창가 햇볕"
    d.rounded_rectangle([w * S / 2 - tw(t, f) / 2 - 16 * S, 252 * S, w * S / 2 + tw(t, f) / 2 + 16 * S, 300 * S], radius=10 * S, fill=YEL)
    ctext(d, w * S / 2, 276 * S, t, f, BLACK)
    return finish(im)

def uvb_card():
    w, h = 900, 290
    im, d = canvas(w, h)
    shadow_box(d, [10 * S, 10 * S, (w - 14) * S, (h - 18) * S], 24 * S, WHITE + (242,))
    sun = emoji("☀️", 110); im.alpha_composite(sun, (50 * S, 40 * S))
    f = font(28)
    d.rounded_rectangle([40 * S, 170 * S, 190 * S, 214 * S], radius=10 * S, fill=YEL)
    ctext(d, 115 * S, 192 * S, "자외선B", f, BLACK)
    # dashed rays
    for yy in (70, 100, 130):
        for xx in range(190, 440, 34):
            d.line([(xx * S, yy * S), ((xx + 20) * S, yy * S)], fill=(230, 170, 30), width=7 * S)
    # window
    d.rectangle([450 * S, 40 * S, 560 * S, 214 * S], fill=(214, 233, 245), outline=BLACK, width=7 * S)
    d.line([(505 * S, 40 * S), (505 * S, 214 * S)], fill=BLACK, width=5 * S)
    ctext(d, 505 * S, 244 * S, "창유리", f, BLACK)
    # X block
    for a, b in [((590, 80), (650, 140)), ((650, 80), (590, 140))]:
        d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=RED, width=14 * S)
    p = emoji("🧍‍♀️", 140); im.alpha_composite(p, (700 * S, 40 * S))
    f2 = font(30)
    t = "통과 못 해요"
    d.text((580 * S, 160 * S), t, font=f2, fill=BLACK)
    return finish(im)

def d_fat_card():
    w, h = 900, 270
    im, d = canvas(w, h)
    shadow_box(d, [10 * S, 10 * S, (w - 14) * S, (h - 18) * S], 24 * S, WHITE + (242,))
    # D circle
    cx, cy, r = 190 * S, 115 * S, 72 * S
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YEL, outline=BLACK, width=7 * S)
    f = font(80); ctext(d, cx, cy, "D", f, BLACK)
    f2 = font(36)
    ctext(d, cx, 218 * S, "비타민D", f2, BLACK)
    f3 = font(90); d.text((345 * S, 50 * S), "+", font=f3, fill=BLACK)
    x = 470
    for e in ["🥑", "🥜", "🐟"]:
        em = emoji(e, 100); im.alpha_composite(em, (x * S, 60 * S)); x += 120
    d.rounded_rectangle([560 * S, 190 * S, 740 * S, 236 * S], radius=10 * S, fill=YEL)
    ctext(d, 650 * S, 213 * S, "지방 조금", f2, BLACK)
    return finish(im)

def bar_card():
    w, h = 900, 330
    im, d = canvas(w, h)
    shadow_box(d, [10 * S, 10 * S, (w - 14) * S, (h - 18) * S], 24 * S, WHITE + (242,))
    f = font(36)
    rich_line(d, w * S / 2, 20 * S, [("계절별 ", False), ("햇볕 일조량", True)], font(44))
    f2 = font(32)
    labels = ["봄", "여름", "가을", "겨울"]
    xs = [200, 370, 540, 710]
    for x, l in zip(xs, labels):
        ctext(d, x * S, 284 * S, l, f2, BLACK)
    d.line([(120 * S, 256 * S), (790 * S, 256 * S)], fill=BLACK, width=4 * S)
    return finish(im), xs

def bar(hpx, col):
    im, d = canvas(90, hpx)
    d.rounded_rectangle([0, 0, 90 * S, hpx * S + 12 * S], radius=12 * S, fill=col, outline=BLACK, width=4 * S)
    return finish(im)

def ggultip():
    w, h = 470, 230
    im, d = canvas(w, h)
    d.rounded_rectangle([18 * S, 22 * S, (w - 4) * S, (h - 4) * S], radius=28 * S, fill=BLACK)
    d.rounded_rectangle([4 * S, 6 * S, (w - 18) * S, (h - 20) * S], radius=28 * S, fill=YEL, outline=BLACK, width=8 * S)
    f = font(130)
    t = "꿀팁!"
    b = f.getbbox(t)
    d.text(((w - 14) * S / 2 - (b[0] + b[2]) / 2, (h - 14) * S / 2 - (b[1] + b[3]) / 2), t, font=f, fill=BLACK)
    im = im.rotate(-7, resample=Image.BICUBIC, expand=True)
    return finish(im)

def big_word(t, size=150):
    f = font(size)
    lines = t.split("\n")
    band = f.getbbox("가나다라Ag")
    gh = band[3] - band[1]; lh = int(gh * 1.25)
    tw_max = max(tw(l, f) for l in lines)
    block = gh + lh * (len(lines) - 1)
    w = tw_max // S + 90; h = block // S + 80
    im, d = canvas(w, h)
    shadow_box(d, [10 * S, 10 * S, (w - 14) * S, (h - 18) * S], 24 * S, YEL, outline=BLACK, ow=7 * S)
    cx = (w - 4) * S / 2; cy = (h - 8) * S / 2
    top = cy - block / 2
    for i, l in enumerate(lines):
        b_ = f.getbbox(l)
        d.text((cx - (b_[0] + b_[2]) / 2, top + i * lh + gh / 2 - (band[1] + band[3]) / 2), l, font=f, fill=BLACK)
    return finish(im)

def check_row(left, mark, good):
    w, h = 720, 112
    im, d = canvas(w, h)
    bg = YEL if good else GRAY
    shadow_box(d, [6 * S, 6 * S, (w - 10) * S, (h - 14) * S], 18 * S, bg, outline=BLACK, ow=5 * S)
    f = font(56)
    b = f.getbbox(left)
    cy = (h - 8) * S / 2
    d.text((36 * S - b[0], cy - (b[1] + b[3]) / 2), left, font=f, fill=BLACK if good else (120, 120, 118))
    if not good:
        d.line([(30 * S, cy), (36 * S + tw(left, f) + 8 * S, cy)], fill=RED, width=7 * S)
    # mark circle
    mx = (w - 70) * S; r = 32 * S
    d.ellipse([mx - r, cy - r, mx + r, cy + r], fill=BLACK if good else RED)
    if good:
        d.line([(mx - 15 * S, cy), (mx - 3 * S, cy + 13 * S), (mx + 17 * S, cy - 13 * S)], fill=YEL, width=8 * S, joint="curve")
    else:
        for a, bb in [((-13, -13), (13, 13)), ((13, -13), (-13, 13))]:
            d.line([(mx + a[0] * S, cy + a[1] * S), (mx + bb[0] * S, cy + bb[1] * S)], fill=WHITE, width=8 * S)
    return finish(im)

def cta_title():
    w, h = 860, 200
    im, d = canvas(w, h)
    shadow_box(d, [10 * S, 10 * S, (w - 14) * S, (h - 18) * S], 26 * S, WHITE + (240,))
    rich_line(d, w * S / 2, 24 * S, [("건강 ", False), ("맞춤 레시피", True)], font(66))
    rich_line(d, w * S / 2, 118 * S, [("은지에게 편하게 문의하세요", False)], font(34, black=False), color=(90, 90, 88))
    return finish(im)

def think_bubble():
    return pill("생각해 보세요!", 34, bg=WHITE, emo="🤔")

def warn_badge():
    return pill("많이 틀려요!", 30, bg=YEL, emo="⚠️")

# ---------------- timeline ----------------
class E:
    def __init__(s, spr, t0, t1, cx, cy, anim="pop", reveal=None, rdur=0.5, bob=False, wobble=False):
        s.spr, s.t0, s.t1, s.cx, s.cy, s.anim, s.reveal, s.rdur, s.bob, s.wobble = spr, t0, t1, cx, cy, anim, reveal, rdur, bob, wobble

def ease_back(p):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def head_card(l1segs, l2segs, badge=None, size=64, sub=None):
    r = size / 64
    w = 900; h = int((230 if not sub else 270) * r)
    im, d = canvas(w, h)
    shadow_box(d, [10 * S, 10 * S, (w - 14) * S, (h - 18) * S], 26 * S, WHITE + (240,))
    f = font(size)
    rich_line(d, (w - 4) * S / 2, 24 * r * S, l1segs, f)
    y2 = 112 * r * S
    if badge:
        fb = font(int(40 * r))
        bw = tw(badge, fb) + 36 * S
        full = "".join(t for t, _ in l2segs)
        lw = f.getlength(full)
        total = lw + 18 * S + bw
        x0 = (w - 4) * S / 2 - total / 2
        rich_line(d, x0 + lw / 2, y2, l2segs, f)
        bx = x0 + lw + 18 * S
        d.rounded_rectangle([bx, y2 + 16 * r * S, bx + bw, y2 + 74 * r * S], radius=12 * S, fill=BLACK)
        ctext(d, bx + bw / 2, y2 + 45 * r * S, badge, fb, YEL)
    else:
        rich_line(d, (w - 4) * S / 2, y2, l2segs, f)
    if sub:
        rich_line(d, (w - 4) * S / 2, 196 * r * S, [(sub, False)], font(32, black=False), color=(90, 90, 88))
    return finish(im)

def photo_card(path, w=320, h=400, label=None, badge=None):
    im, d = canvas(w, h)
    shadow_box(d, [8 * S, 8 * S, (w - 12) * S, (h - 16) * S], 24 * S, WHITE, outline=BLACK, ow=5 * S)
    ph = Image.open(path).convert("RGBA")
    lh = 64 if label else 0
    bw_, bh_ = (w - 48) * S, (h - 48 - lh) * S
    r = min(bw_ / ph.width, bh_ / ph.height)
    ph = ph.resize((int(ph.width * r), int(ph.height * r)), Image.LANCZOS)
    im.alpha_composite(ph, (int((w - 4) * S / 2 - ph.width / 2), int(22 * S + (bh_ - ph.height) / 2)))
    if label:
        f = font(32)
        lw = tw(label, f) + 40 * S
        d.rounded_rectangle([(w - 4) * S / 2 - lw / 2, (h - 16 - 66) * S, (w - 4) * S / 2 + lw / 2, (h - 16 - 14) * S], radius=12 * S, fill=YEL)
        ctext(d, (w - 4) * S / 2, (h - 16 - 40) * S, label, f, BLACK)
    if badge:
        bim, bd = Image.new("RGBA", (170 * S, 170 * S), (0, 0, 0, 0)), None
        bd = ImageDraw.Draw(bim)
        bd.ellipse([6 * S, 10 * S, 166 * S, 170 * S], fill=(0, 0, 0, 80))
        bd.ellipse([0, 0, 160 * S, 160 * S], fill=YEL, outline=BLACK, width=7 * S)
        ctext(bd, 80 * S, 80 * S, badge, font(58), BLACK)
        bim = bim.rotate(12, resample=Image.BICUBIC, expand=True)
        big = Image.new("RGBA", (im.width + 60 * S, im.height + 60 * S), (0, 0, 0, 0))
        big.alpha_composite(im, (0, 60 * S))
        big.alpha_composite(bim, (big.width - bim.width, 0))
        im = big
    return finish(im)

def emo_card(em, l1, l2=None, w=400, h=430):
    im, d = canvas(w, h)
    shadow_box(d, [8 * S, 8 * S, (w - 12) * S, (h - 16) * S], 24 * S, WHITE, outline=BLACK, ow=5 * S)
    e = emoji(em, 140)
    cx = (w - 4) * S / 2
    im.alpha_composite(e, (int(cx - e.width / 2), 30 * S))
    f = font(50)
    ctext(d, cx, 228 * S, l1, f, BLACK)
    if l2:
        f2 = font(42)
        lw = tw(l2, f2) + 36 * S
        y0, y1 = 280 * S, 352 * S
        d.rounded_rectangle([cx - lw / 2, y0, cx + lw / 2, y1], radius=12 * S, fill=YEL)
        band = f2.getbbox("가나다라")
        b_ = f2.getbbox(l2)
        d.text((cx - (b_[0] + b_[2]) / 2, (y0 + y1) / 2 - (band[1] + band[3]) / 2), l2, font=f2, fill=BLACK)
    return finish(im)

def reason_pop(n, label):
    a = big_word(f"이유 {n}", 150)
    b = pill(label, 46, bg=BLACK, fg=YEL, outline=False)
    w = max(a.shape[1], b.shape[1]); h = a.shape[0] + b.shape[0] - 10
    out = np.zeros((h, w, 4), np.uint8)
    def paste(src, x, y):
        sub = out[y:y + src.shape[0], x:x + src.shape[1]]
        al = src[:, :, 3:4].astype(np.float32) / 255
        sub[:, :, :3] = (src[:, :, :3] * al + sub[:, :, :3] * (1 - al)).astype(np.uint8)
        sub[:, :, 3] = np.maximum(sub[:, :, 3], src[:, :, 3])
    paste(a, (w - a.shape[1]) // 2, 0)
    paste(b, (w - b.shape[1]) // 2, a.shape[0] - 10)
    return out

def small_text(t, size=26):
    f = font(size, black=False)
    b = f.getbbox(t)
    w = (b[2] - b[0]) // S + 16; h = (b[3] - b[1]) // S + 16
    im, d = canvas(w, h)
    for dx, dy in ((2, 2), (1, 1)):
        d.text((8 * S - b[0] + dx * S, 8 * S - b[1] + dy * S), t, font=f, fill=(0, 0, 0, 150))
    d.text((8 * S - b[0], 8 * S - b[1]), t, font=f, fill=(255, 255, 255))
    return finish(im)


def otext(line, size=84):
    """outlined kinetic text. line: list of (text, accent)"""
    f = font(size)
    full = "".join(t for t, _ in line)
    band = f.getbbox("가나다라Ag")
    sw = max(3, int(size * 0.11)) * S
    tw_ = f.getlength(full)
    w = int(tw_ / S) + 2 * sw // S + 40; h = (band[3] - band[1]) // S + 2 * sw // S + 40
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    x0 = (w * S - tw_) / 2; y0 = (h * S) / 2 - (band[1] + band[3]) / 2
    ds = ImageDraw.Draw(sh); d = ImageDraw.Draw(im)
    x = x0
    for t, acc in line:
        ds.text((x + 6 * S, y0 + 8 * S), t, font=f, fill=(0, 0, 0, 140), stroke_width=sw, stroke_fill=(0, 0, 0, 140))
        x += f.getlength(t)
    sh = sh.filter(ImageFilter.GaussianBlur(6 * S))
    x = x0
    for t, acc in line:
        d.text((x, y0), t, font=f, fill=YEL if acc else (255, 255, 255), stroke_width=sw, stroke_fill=BLACK)
        x += f.getlength(t)
    sh.alpha_composite(im)
    return finish(sh)

def sticker(em, size=170, rot=0):
    e = emoji(em, size)
    pad = 24 * S
    base = Image.new("RGBA", (e.width + 2 * pad, e.height + 2 * pad), (0, 0, 0, 0))
    base.alpha_composite(e, (pad, pad))
    a = base.getchannel("A").filter(ImageFilter.MaxFilter(2 * (9 * S // 2) + 1))
    white = Image.new("RGBA", base.size, (255, 255, 255, 0)); white.putalpha(a)
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0)); shadow.putalpha(a.point(lambda v: v * 90 // 255))
    shadow = shadow.filter(ImageFilter.GaussianBlur(5 * S))
    out = Image.new("RGBA", (base.width + 12 * S, base.height + 12 * S), (0, 0, 0, 0))
    out.alpha_composite(shadow, (10 * S, 12 * S)); out.alpha_composite(white, (0, 0)); out.alpha_composite(base, (0, 0))
    out = out.rotate(rot, resample=Image.BICUBIC, expand=True)
    return finish(out)

def polaroid(path, w=380, cap=None, rot=-6):
    ph = Image.open(path).convert("RGBA")
    pw = (w - 40) * S
    r = pw / ph.width; ph = ph.resize((int(pw), int(ph.height * r)), Image.LANCZOS)
    capH = 90 * S if cap else 20 * S
    W_, H_ = w * S, ph.height + 20 * S + capH
    card = Image.new("RGBA", (W_, H_), (255, 255, 255, 255))
    card.alpha_composite(ph, (20 * S, 20 * S))
    d = ImageDraw.Draw(card)
    if cap:
        ctext(d, W_ / 2, ph.height + 20 * S + capH / 2, cap, font(40), BLACK)
    sh = Image.new("RGBA", (W_ + 40 * S, H_ + 40 * S), (0, 0, 0, 0))
    m = Image.new("L", (W_, H_), 120)
    sh.paste((0, 0, 0, 255), (16 * S, 22 * S), m)
    sh = sh.filter(ImageFilter.GaussianBlur(10 * S))
    sh.alpha_composite(card, (0, 0))
    sh = sh.rotate(rot, resample=Image.BICUBIC, expand=True)
    return finish(sh)

def chip(t, size=34):
    return pill(t, size, bg=BLACK, fg=YEL, outline=False)

ZOOMS = []
NIGHT_T = 9999.0
SHAKE = (-1, -1)
_VIG = None
STARS = []

def night_fx(frame, t):
    global _VIG
    if t < NIGHT_T: return
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2)
        m = np.clip(1.0 - 0.55 * np.clip(d - 0.35, 0, 1) ** 1.4, 0.4, 1.0) * 0.9
        _VIG = np.dstack([m * 0.92, m * 0.97, m]).astype(np.float32)  # BGR: slightly warm
        _VIG = (_VIG * 255).astype(np.uint8)
    k = min(1.0, (t - NIGHT_T) / 0.6)
    dark = cv2.multiply(frame, _VIG, scale=1 / 255)
    cv2.addWeighted(dark, k, frame, 1 - k, 0, dst=frame)
    for (x, y, ph, sp) in STARS:
        a = 0.5 + 0.5 * math.sin(t * 3.2 + ph)
        if a > 0.15: comp(frame, sp, x, y, alpha=a, scale=0.8 + 0.3 * a)

def bubble(text, size=58, bg=WHITE, fg=BLACK, tail="R", dots=None):
    f = font(size)
    band = f.getbbox("가나다라")
    tw_ = f.getlength(text) if text else size * 3.2
    padx, pady = 44 * S, 30 * S
    bw = int(tw_ + 2 * padx); bh = int(band[3] - band[1] + 2 * pady)
    m = 30 * S
    im = Image.new("RGBA", (bw + 2 * m, bh + 2 * m + 26 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = m, m, m + bw, m + bh
    tx = x1 - 50 * S if tail == "R" else x0 + 50 * S
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.rounded_rectangle([x0 + 6 * S, y0 + 10 * S, x1 + 6 * S, y1 + 10 * S], radius=bh // 2, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(8 * S))
    d.rounded_rectangle([x0, y0, x1, y1], radius=bh // 2, fill=bg)
    d.polygon([(tx - 22 * S, y1 - 10 * S), (tx + 22 * S, y1 - 10 * S), (tx + (30 if tail == "R" else -30) * S, y1 + 24 * S)], fill=bg)
    if text:
        ctext(d, (x0 + x1) / 2, (y0 + y1) / 2, text, f, fg)
    else:
        cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
        for i in range(3):
            r = 13 * S
            c = (60, 60, 60) if i == dots else (175, 175, 172)
            d.ellipse([cx + (i - 1) * 44 * S - r, cy - r, cx + (i - 1) * 44 * S + r, cy + r], fill=c)
    sh.alpha_composite(im)
    return finish(sh)

def q_card2(l1, l2segs, w=1000):
    h = 300
    im, d = canvas(w, h)
    shadow_box(d, [8 * S, 8 * S, (w - 12) * S, (h - 14) * S], 40 * S, WHITE + (245,))
    f1 = font(64, black=False); f2 = font(84)
    band = f1.getbbox("가나다라"); ctext(d, w * S / 2, 92 * S, l1, f1, BLACK)
    b2 = f2.getbbox("가나다라")
    rich_line(d, w * S / 2, 196 * S - (b2[1] + b2[3]) / 2, l2segs, f2)
    q = emoji("❓", 74); im.alpha_composite(q, (int((w - 70) * S), 0))
    return finish(im)

def follow_btn(on):
    t = "팔로잉" if on else "+ 팔로우"
    return pill(t, 70, bg=(GRAY if on else BLACK), fg=(BLACK if on else YEL), outline=False)

def product_sticker(path, height=None, width=None, ow=16):
    ph = Image.open(path).convert("RGBA")
    r = (height / ph.height) if height else (width / ph.width)
    ph = ph.resize((int(ph.width * r * S), int(ph.height * r * S)), Image.LANCZOS)
    pad = (ow + 30) * S
    base = Image.new("RGBA", (ph.width + 2 * pad, ph.height + 2 * pad), (0, 0, 0, 0))
    base.alpha_composite(ph, (pad, pad))
    a = base.getchannel("A").point(lambda v: 255 if v > 60 else 0)
    a = a.filter(ImageFilter.MaxFilter(2 * (ow * S // 2) + 1)).filter(ImageFilter.GaussianBlur(1.2 * S))
    white = Image.new("RGBA", base.size, (255, 255, 255, 0)); white.putalpha(a)
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0)); shadow.putalpha(a.point(lambda v: v * 110 // 255))
    shadow = shadow.filter(ImageFilter.GaussianBlur(8 * S))
    out = Image.new("RGBA", (base.width + 16 * S, base.height + 16 * S), (0, 0, 0, 0))
    out.alpha_composite(shadow, (12 * S, 14 * S)); out.alpha_composite(white, (0, 0)); out.alpha_composite(base, (0, 0))
    return finish(out)

class Peek:
    """제품 스티커가 화면 끄트머리에서 사선으로 빼꼼 나와 흔들거림"""
    def __init__(s, spr, t0, t1, side, cy, ang=18, show=0.62, ph=0.0):
        h, w = spr.shape[:2]; D = int(math.hypot(w, h)) + 4
        pad = np.zeros((D, D, 4), np.uint8)
        pad[(D - h) // 2:(D - h) // 2 + h, (D - w) // 2:(D - w) // 2 + w] = spr
        s.spr, s.w, s.D = pad, w, D
        s.t0, s.t1, s.side, s.cy, s.ang, s.show, s.ph = t0, t1, side, cy, ang, show, ph
    def draw(s, frame, t):
        if not (s.t0 <= t < s.t1): return
        dt = t - s.t0; left = s.t1 - t
        sign = 1 if s.side == "R" else -1
        p = min(1, dt / 0.35); e = ease_back(p)
        q = 1.0
        if s.t1 < 900 and left < 0.25: q = max(0, left / 0.25)
        vis = s.show * e * q
        edge = W if s.side == "R" else 0
        cx = edge + sign * (s.w / 2 - vis * s.w)
        ang = sign * s.ang + 6 * math.sin(dt * 4.2 + s.ph)
        cy = s.cy + 10 * math.sin(dt * 3.1 + s.ph)
        M = cv2.getRotationMatrix2D((s.D / 2, s.D / 2), ang, 1.0)
        r = cv2.warpAffine(s.spr, M, (s.D, s.D), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        comp(frame, r, cx, cy)

PEEKS = []

def strike(w, h=16):
    im = Image.new("RGBA", (w * S, (h + 10) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 5 * S, w * S, (h + 5) * S], radius=h * S // 2, fill=RED + (255,))
    return finish(im)

def stamp(text, size=96, rot=-12):
    f = font(size)
    tw_ = f.getlength(text); band = f.getbbox("PASS")
    pad = 34 * S; bw = int(tw_ + 2 * pad); bh = int(band[3] - band[1] + 2 * pad * 0.8)
    m = 40 * S
    im = Image.new("RGBA", (bw + 2 * m, bh + 2 * m), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([m, m, m + bw, m + bh], radius=22 * S, fill=(255, 255, 255, 220), outline=RED + (255,), width=12 * S)
    ctext(d, m + bw / 2, m + bh / 2, text, f, RED)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    return finish(im)

def cross(w, h, th=22):
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(10 * S, 10 * S), ((w - 10) * S, (h - 10) * S)], fill=RED + (255,), width=th * S)
    d.line([((w - 10) * S, 10 * S), (10 * S, (h - 10) * S)], fill=RED + (255,), width=th * S)
    return finish(im)

def dots(nf, r=38, gap=30):
    w = 3 * 2 * r + 2 * gap + 20; h = 2 * r + 20
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font(int(r * 1.1))
    for i in range(3):
        cx = 10 + r + i * (2 * r + gap); cy = 10 + r
        box = [(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S]
        if i < nf:
            d.ellipse(box, fill=YEL + (255,), outline=BLACK + (255,), width=4 * S); col = BLACK
        else:
            d.ellipse(box, fill=(36, 36, 36, 170), outline=(255, 255, 255, 230), width=4 * S); col = (255, 255, 255)
        ctext(d, cx * S, cy * S, str(i + 1), f, col)
    return finish(im)

def build():
    L = []
    def kin(lines, t0, t1, cy=380, size=112, stagger=0.15, anim="pop"):
        sz = size
        while True:
            sps = [mk(1.0, otext, ln, sz) for ln in lines]
            if max(sp.shape[1] for sp in sps) <= 1000 or sz < 70: break
            sz -= 6
        step = sz * 1.05
        top = cy - step * (len(sps) - 1) / 2
        for i, sp in enumerate(sps):
            L.append(E(sp, t0 + i * stagger, t1, 540, top + i * step, anim=anim))
    def stk(em, t0, t1, x=905, y=720, rot=8, size=280):
        L.append(E(mk(1.0, sticker, em, size, rot), t0, t1, x, y))
    def chip(text, t0, t1, x, y, size=58, bg=BLACK, fg=YEL, emo=None, anim="pop"):
        L.append(E(mk(1.0, pill, text, size, bg=bg, fg=fg, emo=emo, outline=False), t0, t1, x, y, anim=anim))
    F, T = False, True
    kin([[("영양제,", F)], [("서랍에 모셔뒀죠?", T)]], 0.0, 3.55, size=118, stagger=0, anim="none")
    stk("🗄️", 0.0, 3.55, 905, 720, 10, 290)
    kin([[("저도 그랬어요", T)]], 3.6, 5.15, size=124)
    stk("🙋‍♀️", 3.7, 5.15, 175, 720, -8, 290)
    kin([[("비싼 거 사면", F)], [("챙겨 먹겠지?", T)]], 5.2, 7.55)
    kin([[("근데 ", F), ("아니더라고요", T)]], 7.6, 8.35, size=118, anim="slam")
    L.append(E(mk(1.0, cross, 210, 210, 26), 7.75, 8.35, 905, 720, anim="slam"))
    kin([[("사기 전", F)], [("딱 3가지", T)]], 8.4, 12.35, anim="slam", stagger=0.12)
    kin([[("① 먹는 시간", T)], [("정할 수 있나?", F)]], 12.4, 17.95)
    stk("⏰", 12.5, 17.95, 905, 720, 10)
    stk("✅", 14.4, 17.95, 175, 720, -8, 220)
    kin([[("② 맛·형태", T)], [("부담 없나?", F)]], 18.0, 23.55)
    stk("😋", 18.1, 23.55, 905, 720, 10)
    chip("싫으면 결국 → 서랍행", 20.4, 23.55, 540, 1250, 56, emo="🗄️")
    kin([[("③ 하루 양", T)], [("지킬 수 있나?", F)]], 23.6, 25.15)
    stk("📏", 23.7, 25.15, 905, 720, 10)
    stk("✅", 24.3, 25.15, 175, 720, -8, 220)
    chip("약 드시는 분은", 25.2, 29.95, 540, 330, 64, bg=YEL, fg=BLACK, emo="💊")
    chip("담당 선생님께 먼저 확인", 25.5, 29.95, 540, 450, 64, bg=YEL, fg=BLACK)
    for k, (t0, t1) in enumerate([(8.6, 14.4), (14.4, 20.4), (20.4, 24.3), (24.3, 29.95)]):
        L.append(E(mk(1.0, dots, k), t0, t1, 540, 545 if t0 < 25.2 else 560, anim="pop" if k == 0 else "none"))
    kin([[("비싼 것보다", F)], [("매일 먹을 수 있는 것", T)]], 30.0, 33.95, anim="slam", stagger=0.12)
    kin([[("영양제 지금", F)], [("어디 있어요?", T)]], 34.0, 36.35)
    chip("식탁 위", 36.4, 37.55, 290, 380, 70, bg=WHITE, fg=BLACK, emo="🍽️")
    chip("식탁 위", 37.55, 999, 290, 380, 70, bg=YEL, fg=BLACK, emo="✅", anim="slam")
    chip("서랍 속", 36.5, 999, 790, 380, 70, bg=WHITE, fg=BLACK, emo="🗄️")
    hand = mk(1.0, sticker, "👆", 200, 0)
    L.append(E(hand, 36.9, 37.35, 330, 570, anim="slide"))
    L.append(E(hand, 37.35, 37.7, 330, 520, anim="none"))
    L.append(E(hand, 37.7, 38.3, 330, 570, anim="none"))
    chip("액티바이즈", 38.0, 999, 830, 800, 58, emo="🥤")
    dis = mk(1.0, small_text, "※ PM 사업자로서 직접 먹고 경험을 나눠요. 소비가 연결되면 시스템소득을 받아요.", 26)
    L.append(E(dis, 0.0, 999, 540, 200, anim="none"))
    return L

REDS = []

def comp(frame, spr, cx, cy, alpha=1.0, scale=1.0, clip=None):
    s = spr
    if clip is not None:
        mode, p = clip
        if mode == "left":
            w = max(1, int(s.shape[1] * p)); s = s[:, :w]; cx = cx - spr.shape[1] / 2 + w / 2
        else:
            hh = max(1, int(s.shape[0] * p)); s = s[-hh:]; cy = cy + spr.shape[0] / 2 - hh / 2
    if abs(scale - 1) > 0.01:
        s = cv2.resize(s, (max(1, int(s.shape[1] * scale)), max(1, int(s.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = s.shape[:2]
    x0 = int(round(cx - w / 2)); y0 = int(round(cy - h / 2))
    fx0, fy0 = max(0, x0), max(0, y0); fx1, fy1 = min(W, x0 + w), min(H, y0 + h)
    if fx1 <= fx0 or fy1 <= fy0: return
    sub = s[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    a = sub[:, :, 3:4].astype(np.float32) * (alpha / 255.0)
    roi = frame[fy0:fy1, fx0:fx1]
    rgb = sub[:, :, 2::-1].astype(np.float32)  # RGBA->BGR
    roi[:] = (roi * (1 - a) + rgb * a).astype(np.uint8)

def draw(frame, t, L):
    if SHAKE[0] <= t < SHAKE[1]:
        dx = 7 * math.sin(t * 38); dy = 4 * math.cos(t * 31)
        M = np.float32([[1.02, 0, -W * 0.01 + dx], [0, 1.02, -H * 0.01 + dy]])
        frame[:] = cv2.warpAffine(frame, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    night_fx(frame, t)
    for z0, z1 in ZOOMS:
        if z0 <= t < z1:
            p = min(1, (t - z0) / 0.15)
            zs = 1 + 0.12 * (1 - (1 - p) ** 2)
            cw, ch = int(W / zs), int(H / zs)
            ax, ay = 540, 800
            x0 = int(min(max(ax - cw / 2, 0), W - cw)); y0 = int(min(max(ay - ch / 2, 0), H - ch))
            frame[:] = cv2.resize(frame[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)
    for r0, r1 in REDS:
        if r0 <= t < r1:
            p = (t - r0) / (r1 - r0)
            k = 0.42 * (1 - p) ** 1.5
            red = np.empty_like(frame); red[:] = (52, 58, 226)
            cv2.addWeighted(frame, 1 - k, red, k, 0, dst=frame)
    for pk in PEEKS: pk.draw(frame, t)
    for e in L:
        if not (e.t0 <= t < e.t1): continue
        dt = t - e.t0; left = e.t1 - t
        alpha, scale, cy, cx = 1.0, 1.0, e.cy, e.cx
        if e.anim == "slide":
            p = min(1, dt / 0.28); cx += (1 - (1 - (1 - p) ** 3)) * 420; alpha = min(1, dt / 0.1)
        if e.anim == "pop":
            p = min(1, dt / 0.22); scale = 0.55 + 0.45 * ease_back(p); alpha = min(1, dt / 0.08)
        elif e.anim == "slam":
            p = min(1, dt / 0.18); scale = 1.9 - 0.9 * (p ** 0.6) if p < 1 else 1.0
            if p >= 1 and dt < 0.32: scale = 1 + 0.05 * math.sin((dt - 0.18) / 0.14 * math.pi)
            alpha = min(1, dt / 0.06)
        if e.t1 < 900 and left < 0.12 and e.anim != "none": alpha *= max(0, left / 0.12)
        if e.wobble: cx += 0; scale *= 1 + 0.035 * math.sin(dt * 7)
        if e.bob: cy += -14 * abs(math.sin(dt * 4.5))
        clip = None
        if e.reveal: clip = (e.reveal, min(1, max(0.01, dt / e.rdur)))
        if scale <= 0.02 or alpha <= 0: continue
        comp(frame, e.spr, cx, cy, alpha, scale, clip)

if __name__ == "__main__":
    L = build()
    if sys.argv[1] == "stills":
        for t in map(float, sys.argv[2:]):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
            fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
            draw(fr, t, L)
            cv2.imwrite(f"st_{t:06.2f}.jpg", cv2.resize(fr, (360, 640), interpolation=cv2.INTER_AREA))
    else:
        out = sys.argv[2]
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                                "-i", SRC, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                                "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
        n = 0; fs = W * H * 3
        while True:
            b = dec.stdout.read(fs)
            if len(b) < fs: break
            fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
            draw(fr, n / FPS, L)
            enc.stdin.write(fr.tobytes()); n += 1
            if n % 600 == 0: print(n, flush=True)
        enc.stdin.close(); enc.wait(); print("done", n)
