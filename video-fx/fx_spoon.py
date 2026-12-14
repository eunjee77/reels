"""스푼 보관 꿀팁: 로딩 바(0→100%) + 프리즈 프레임 콜아웃 + 큰 이모지 (720x1280, 2026-12-15)
사용법: SRC=원본.mp4 python3 fx_spoon.py stills 3 7.5 | render 결과.mp4
프리즈는 원본 동작을 유지하고 프레임을 추가(영상이 늘어남), 오디오는 끝에 무음 패딩."""
import os, sys, math, subprocess, numpy as np, cv2, importlib.util
spec = importlib.util.spec_from_file_location("base", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fx_base_720.py"))
B = importlib.util.module_from_spec(spec); sys.argv_backup = sys.argv; sys.argv = ["x"]; spec.loader.exec_module(B); sys.argv = sys.argv_backup
from PIL import Image, ImageDraw
SRC = os.environ.get("SRC", "input.mp4")
W, H, FPS = 720, 1280, 30
Z = 720 / 1080
F, T = False, True
mk, E = B.mk, B.E

FREEZE = {225: ("반만 자르기", (260, 600)), 360: ("X자 칼집", (430, 790)), 585: ("쏙 끼우기", (330, 800))}
HOLD = 18

def bar_sprites():
    w, h = 380, 34
    def rr(col, outline):
        im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], radius=h, fill=col, outline=outline, width=6 if outline else 0)
        return np.array(im.resize((w, h), Image.LANCZOS))
    return rr((255, 255, 255, 170), B.BLACK), rr(B.YEL + (255,), B.BLACK)

def ring(r=95):
    s = r * 2 + 40
    im = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = s
    d.ellipse([c - 2 * r - 8, c - 2 * r - 8, c + 2 * r + 8, c + 2 * r + 8], outline=(0, 0, 0, 200), width=26)
    d.ellipse([c - 2 * r, c - 2 * r, c + 2 * r, c + 2 * r], outline=B.YEL + (255,), width=18)
    return np.array(im.resize((s, s), Image.LANCZOS))

STEPS = [(0.0, 0, None), (3.0, 20, "STEP 1"), (6.0, 40, "STEP 2"), (10.0, 60, "STEP 3"), (12.5, 80, "STEP 4"), (16.0, 100, "완성!")]

def build():
    L = []
    def kin(lines, t0, t1, cy=300, size=120, anim="pop", stagger=0.12):
        sps = [mk(Z, B.otext, ln, size) for ln in lines]
        step = size * 1.05 * Z
        top = cy - step * (len(sps) - 1) / 2
        for i, sp in enumerate(sps):
            L.append(E(sp, t0 + i * stagger, t1, 360, top + i * step, anim=anim))
    def stk(em, t0, t1, x, y, rot=8, size=300):
        L.append(E(mk(Z, B.sticker, em, size, rot), t0, t1, x, y))
    kin([[("통 안에 빠진 스푼", F)], [("이제 그만!", T)]], 0.0, 2.95, cy=300, size=128, anim="none", stagger=0)
    stk("🥄", 0.0, 2.95, 610, 420, -15, 260)
    kin([[("뚜껑 열고", F)], [("은박 확인", T)]], 3.0, 5.95)
    stk("👀", 3.1, 5.95, 590, 470, 8)
    kin([[("가운데 ", F), ("반만", T), (" 자르기", F)]], 6.0, 8.45, cy=275)
    kin([[("한쪽 반 ", F), ("떼어내기", T)]], 8.5, 9.95, cy=275)
    stk("🔪", 6.1, 9.95, 110, 430, -20)
    kin([[("남은 은박에", F)], [("X자 칼집", T)]], 10.0, 12.45)
    stk("❌", 10.1, 12.45, 115, 450, -8, 260)
    kin([[("손잡이 들어갈", F)], [("적당한 크기", T)]], 12.5, 15.95)
    stk("👌", 12.6, 15.95, 600, 470, 10)
    po = mk(Z, B.pill, "포인트!", 60, bg=B.YEL)
    L.append(E(po, 14.0, 15.95, 600, 590))
    kin([[("스푼 ", F), ("쏙", T), (" 끼우면 끝!", F)]], 16.0, 17.45, cy=260, size=128, anim="slam")
    stk("✨", 16.1, 17.45, 600, 450, 0)
    kin([[("스푼 안 빠지고", F)]], 17.5, 99, cy=275)
    kin([[("꺼내 쓰기 ", F), ("편해요", T)]], 20.0, 99, cy=360)
    stk("👍", 20.1, 99, 590, 520, -8, 320)
    sv = mk(Z, B.pill, "저장해 두고 따라 해 보세요", 60, bg=B.YEL, emo="📌")
    L.append(E(sv, 20.6, 99, 360, 1090))
    return L

def main():
    L = build()
    bg, fill = bar_sprites()
    pct = {p: mk(Z, B.otext, [(f"{p}%", p == 100)], 64) for _, p, _ in STEPS}
    lab = {s: mk(Z, B.chip, s, 40) for _, _, s in STEPS if s}
    rg = ring()
    fzlab = {k: mk(Z, B.pill, v[0], 64, bg=B.YEL, emo="👉") for k, v in FREEZE.items()}
    BX, BY = 352, 172

    def overlay(fr, t, fz=None):
        B.draw(fr, t, L)
        # progress bar
        cur, prev_p, tch, lbl = 0, 0, 0, None
        for ts, p, s in STEPS:
            if t >= ts: prev_p, cur, tch, lbl = cur, p, ts, s
        k = min(1, (t - tch) / 0.4) if t >= tch else 1
        frac = (prev_p + (cur - prev_p) * (1 - (1 - k) ** 2)) / 100
        B.comp(fr, bg, BX, BY)
        if frac > 0.01: B.comp(fr, fill, BX, BY, clip=("left", frac))
        sp = pct[cur]; B.comp(fr, sp, 625, BY, scale=1 + 0.25 * max(0, 1 - (t - tch) / 0.25) if tch > 0 else 1)
        if lbl:
            lb = lab[lbl]; B.comp(fr, lb, 18 + lb.shape[1] / 2, BY)
        if fz is not None:
            f0, k_ = fz
            name, (cx, cy) = FREEZE[f0]
            if k_ < 3:
                white = np.full_like(fr, 255); cv2.addWeighted(fr, 0.55, white, 0.45, 0, dst=fr)
            pulse = 1 + 0.06 * math.sin(k_ / HOLD * math.pi * 2)
            B.comp(fr, rg, cx, cy, scale=min(1, 0.6 + k_ * 0.1) * pulse)
            lb = fzlab[f0]
            B.comp(fr, lb, min(max(cx, lb.shape[1] / 2 + 10), W - lb.shape[1] / 2 - 10), cy + rg.shape[0] / 2 + 30, scale=min(1, 0.6 + k_ * 0.12))

    if sys.argv[1] == "stills":
        for a in sys.argv[2:]:
            if a.startswith("f"):
                f0, k_ = map(int, a[1:].split(":"))
                n, fz = f0, (f0, k_)
            else:
                n, fz = int(round(float(a) * FPS)), None
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"select=eq(n\\,{n})", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
            fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
            overlay(fr, n / FPS, fz)
            cv2.imwrite(f"st_{a.replace(':','_')}.jpg", cv2.resize(fr, (360, 640), interpolation=cv2.INTER_AREA))
        return
    out = sys.argv[2]
    extra = HOLD * len(FREEZE)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", SRC, "-map", "0:v", "-map", "1:a", "-af", f"apad=pad_dur={extra / FPS + 0.2}",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                            "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = 0; fs = W * H * 3; outn = 0
    while True:
        b = dec.stdout.read(fs)
        if len(b) < fs: break
        src = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        fr = src.copy(); overlay(fr, n / FPS); enc.stdin.write(fr.tobytes()); outn += 1
        if n in FREEZE:
            for k_ in range(HOLD):
                fr = src.copy(); overlay(fr, n / FPS, (n, k_)); enc.stdin.write(fr.tobytes()); outn += 1
        n += 1
    enc.stdin.close(); enc.wait(); print("done", n, outn)

if __name__ == "__main__":
    main()
