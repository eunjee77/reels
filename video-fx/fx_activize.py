"""인스타 릴스 이펙트 오버레이 (PM 액티바이즈 이유 3가지 영상, 2026-12-12)
사용법: SRC=원본.mp4 python3 fx_vitamind_ox.py stills 12 21.3  (확인용 정지 화면)
       SRC=원본.mp4 python3 fx_vitamind_ox.py render 결과.mp4
새 영상은 build() 안의 타임라인(시작·끝 초, 위치)만 영상 내용에 맞게 바꿔서 씀.
"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SRC = os.environ.get("SRC", "input.mp4")  # 원본 영상 경로
W, H, FPS = 1080, 1920, 30
S = 2  # supersample
WHITE = (250, 250, 247); BLACK = (36, 36, 36); GRAY = (232, 232, 229); YEL = (242, 203, 69)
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
    d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), text, font=f, fill=fill)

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
    ew = 0
    em = emoji(emo, int(size * 1.05)) if emo else None
    if em: ew = em.width + 12 * S
    w = (tw(text, f) + ew) // S + 56; h = int(size * 1.7) + 14
    im, d = canvas(w, h)
    shadow_box(d, [4 * S, 4 * S, (w - 8) * S, (h - 10) * S], ((h - 14) // 2) * S, bg, outline=BLACK if outline else None, ow=4 * S)
    cx = (w - 4) * S / 2; cy = (h - 6) * S / 2
    content = tw(text, f) + ew
    x = cx - content / 2
    if em:
        im.alpha_composite(em, (int(x), int(cy - em.height / 2)))
        x += ew
    ctext(d, x + tw(text, f) / 2, cy, text, f, fg)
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
    b = f.getbbox(t)
    w = (b[2] - b[0]) // S + 80; h = (b[3] - b[1]) // S + 70
    im, d = canvas(w, h)
    shadow_box(d, [10 * S, 10 * S, (w - 14) * S, (h - 18) * S], 24 * S, YEL, outline=BLACK, ow=7 * S)
    d.text(((w - 4) * S / 2 - (b[0] + b[2]) / 2, (h - 8) * S / 2 - (b[1] + b[3]) / 2), t, font=f, fill=BLACK)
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

def emo_card(em, l1, l2=None, w=320, h=340):
    im, d = canvas(w, h)
    shadow_box(d, [8 * S, 8 * S, (w - 12) * S, (h - 16) * S], 24 * S, WHITE, outline=BLACK, ow=5 * S)
    e = emoji(em, 130)
    im.alpha_composite(e, (int((w - 4) * S / 2 - e.width / 2), 34 * S))
    f = font(36)
    if l2:
        ctext(d, (w - 4) * S / 2, 214 * S, l1, f, BLACK)
        f2 = font(30)
        lw = tw(l2, f2) + 28 * S
        d.rounded_rectangle([(w - 4) * S / 2 - lw / 2, 248 * S, (w - 4) * S / 2 + lw / 2, 298 * S], radius=10 * S, fill=YEL)
        ctext(d, (w - 4) * S / 2, 273 * S, l2, f2, BLACK)
    else:
        rich_line(d, (w - 4) * S / 2, 200 * S, [(l1, True)], f)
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

def build():
    L = []
    TOP = 248
    def tp(spr): return TOP + spr.shape[0] / 2
    P = 1.5
    hook = mk(1.15, head_card, [("커피로 버티는 오후", False)], [("진짜 필요한 건 ", False), ("따로 있어요", True)])
    L.append(E(hook, 0.0, 5.7, 540, tp(hook), anim="none"))
    TOP2 = 150
    def tp2(spr): return TOP2 + spr.shape[0] / 2
    ttl = mk(1.15, head_card, [("액티바이즈가", False)], [("도움 되는 이유 ", False), ("3가지", True)], size=76)
    L.append(E(ttl, 5.7, 74.7, 540, tp2(ttl)))
    CY = TOP2 + ttl.shape[0] + 50
    # checklist (left)
    items = [("에너지 대사", 10.9), ("수분 보충", 27.1), ("활력·집중", 38.3)]
    for i, (lb, ta) in enumerate(items):
        y = CY + i * 100
        g = mk(1.35, pill, f"이유{i + 1}", 30, bg=GRAY, fg=(120, 120, 118))
        yv = mk(1.35, pill, f"이유{i + 1}  {lb}", 30, bg=YEL)
        L.append(E(g, 10.75, ta, 22 + g.shape[1] / 2, y, anim="none" if i else "pop"))
        L.append(E(yv, ta, 74.7, 22 + yv.shape[1] / 2, y))
    # right-side cards (x ~ 890)
    RX, RY = 880, 880
    L.append(E(mk(1.15, emo_card, "🥱", "오후만 되면", "나른 · 집중력 ↓"), 5.8, 10.7, RX, RY))
    L.append(E(mk(1.0, reason_pop, 1, "에너지 대사"), 10.8, 12.6, 540, 820, anim="slam"))
    act = mk(1.15, photo_card, "prod_activize.png", 320, 420, "액티바이즈")
    L.append(E(act, 14.5, 18.2, RX, RY))
    L.append(E(mk(1.35, pill, "탄수화물 · 지방 · 단백질", 36, bg=WHITE), 18.4, 26.0, 540, 1175))
    L.append(E(mk(1.35, pill, "탄수화물 · 지방 · 단백질 → 에너지", 36, bg=YEL, emo="⚡"), 22.8, 26.0, 540, 1175, anim="pop"))
    L.append(E(mk(1.0, reason_pop, 2, "수분 보충"), 27.05, 28.7, 540, 820, anim="slam"))
    L.append(E(mk(1.15, emo_card, "💧", "물만 잘 챙겨도", "건강에 도움"), 29.3, 37.2, RX, RY))
    L.append(E(mk(1.1, big_word, "1석 2조!", 110), 33.8, 37.2, 540, 1150, anim="slam"))
    L.append(E(mk(1.0, reason_pop, 3, "활력·집중"), 38.3, 40.7, 540, 820, anim="slam"))
    L.append(E(mk(1.15, emo_card, "🌿", "과라나", "천연 결합형 카페인"), 41.5, 54.0, RX, RY))
    L.append(E(mk(1.35, pill, "비결합형 카페인과 달라요", 36, bg=WHITE), 50.1, 54.0, 540, 1175))
    L.append(E(mk(1.35, pill, "스트레스 많은 날", 36, bg=WHITE, emo="😮‍💨"), 54.8, 56.2, 540, 1175))
    L.append(E(mk(1.35, pill, "판토텐산", 36, bg=YEL), 56.4, 60.7, 540, 1175))
    L.append(E(mk(1.35, pill, "판토텐산 · 비타민C 소모 ↑", 36, bg=YEL), 60.8, 63.7, 540, 1175, anim="none"))
    L.append(E(act, 63.8, 68.2, RX, RY))
    L.append(E(mk(1.35, pill, "쓴 만큼 보충하기", 36, bg=YEL, emo="🔋"), 64.0, 68.2, 540, 1175))
    _c = mk(1.15, check_row, "커피만", "x", False)
    L.append(E(_c, 69.3, 74.7, 540, 1035))
    L.append(E(mk(1.15, check_row, "영양 + 수분 함께", "o", True), 70.3, 74.7, 540, 1035 + _c.shape[0] + 6))
    pt = mk(1.15, head_card, [("겨울 한정", False)], [("뱅쇼 맛 ", False), ("액티 펀치", True)], badge="NEW")
    L.append(E(pt, 74.75, 85.7, 540, tp2(pt)))
    pc = mk(1.25, photo_card, "prod_punch.jpg", 330, 450, "액티 펀치", badge="5+1")
    L.append(E(pc, 75.0, 85.7, 845, 870))
    L.append(E(mk(1.35, pill, "5+1 프로모션 놓치지 마세요", 36, bg=YEL), 82.3, 85.7, 540, 1175))
    cta = mk(1.15, head_card, [("궁금한 점은", False)], [("편하게 ", True), ("물어보세요", False)], sub="은지에게 문의하세요")
    L.append(E(cta, 85.75, 999, 540, tp2(cta)))
    L.append(E(mk(1.25, pill, "010-6660-5750", 40, bg=WHITE, emo="📞"), 86.0, 999, 540, 1525))
    L.append(E(mk(1.25, pill, "은지에게 편하게 문의주세요", 40, bg=YEL, emo="💬"), 86.6, 999, 540, 1627))
    hand = mk(1.5, lambda: finish(emoji("👆", 100)))
    L.append(E(hand, 87.0, 999, 965, 1610, bob=True))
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
    for r0, r1 in REDS:
        if r0 <= t < r1:
            p = (t - r0) / (r1 - r0)
            k = 0.42 * (1 - p) ** 1.5
            red = np.empty_like(frame); red[:] = (52, 58, 226)
            cv2.addWeighted(frame, 1 - k, red, k, 0, dst=frame)
    for e in L:
        if not (e.t0 <= t < e.t1): continue
        dt = t - e.t0; left = e.t1 - t
        alpha, scale, cy, cx = 1.0, 1.0, e.cy, e.cx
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
