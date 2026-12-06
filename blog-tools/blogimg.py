"""새로운뷰티 블로그 이미지 생성기 (1080x1080, 브랜드 색)"""
from PIL import Image, ImageDraw, ImageFont
import sys, os

BG = (250, 250, 247); INK = (36, 36, 36); GRAY = (232, 232, 229); YEL = (242, 203, 69)
BLACK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
import json
CHAR = os.environ.get('CHAR_DIR', '/mnt/user-data/uploads/비포에프터/치비캐릭터/')
S = 1080


def font(p, size):
    return ImageFont.truetype(p, size, index=1)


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


def thumb(out, title_lines, banner, char, char_h=560):
    img = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(img)
    f1 = font(BLACK, 92); f2 = font(BLACK, 88)
    y = 90
    for t in title_lines:
        y = plain_line(d, S / 2, y, t, f1) + 22
    y = banner_line(d, S / 2, y + 10, banner, f2)
    d.line((300, y + 34, 780, y + 34), fill=GRAY, width=6)
    paste_char(img, char, char_h, S / 2, S)
    img.save(out, quality=92)


def checklist(out, title_hi, title_rest, items, char, char_h=520):
    img = Image.new('RGB', (S, S), BG); d = ImageDraw.Draw(img)
    fT = font(BLACK, 84); fI = font(BLACK, 50); fN = font(BLACK, 44)
    # 제목: 노란 배너 단어 + 나머지
    w1, h1, o1 = text_w(d, title_hi, fT); w2, _, _ = text_w(d, ' ' + title_rest, fT)
    x = S / 2 - (w1 + 56 + w2) / 2; y = 70
    d.rounded_rectangle((x, y, x + w1 + 56, y + h1 + 28), radius=18, fill=YEL)
    d.text((x + 28, y + 14 - o1), title_hi, font=fT, fill=INK)
    d.text((x + w1 + 56, y + 14 - o1), ' ' + title_rest, font=fT, fill=INK)
    y = y + h1 + 130
    cw = 640; cx0 = 70
    for i, t in enumerate(items, 1):
        d.rounded_rectangle((cx0, y, cx0 + cw, y + 170), radius=28, fill=GRAY)
        d.ellipse((cx0 + 26, y + 49, cx0 + 98, y + 121), fill=INK)
        nw, nh, no = text_w(d, str(i), fN)
        d.text((cx0 + 62 - nw / 2, y + 85 - nh / 2 - no), str(i), font=fN, fill=YEL)
        tw, th, to = text_w(d, t, fI)
        d.text((cx0 + 126, y + 85 - th / 2 - to), t, font=fI, fill=INK)
        y += 215
    paste_char(img, char, char_h, 880, S - 30)
    img.save(out, quality=92)


if __name__ == '__main__':
    # 사용법: python3 blogimg.py spec.json
    # spec = [{"type":"thumb","out":"a.jpg","title":["줄1","줄2"],"banner":"키워드","char":"파일.png"},
    #         {"type":"checklist","out":"b.jpg","hi":"1분","rest":"자가진단","items":["..","..",".."],"char":"파일.png"}]
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    for s in spec:
        if s['type'] == 'thumb':
            thumb(s['out'], s['title'], s['banner'], s['char'], s.get('char_h', 560))
        elif s['type'] == 'checklist':
            checklist(s['out'], s['hi'], s['rest'], s['items'], s['char'], s.get('char_h', 520))
        print('made', s['out'])
