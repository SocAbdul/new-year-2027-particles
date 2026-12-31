#!/usr/bin/env python3
"""2026 -> fireworks over Barcelona -> 2027, made only of data points.
Real physics: gravity + air drag on every firework particle.
Usage: python3 render.py personal|kinetic
"""
import subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

VARIANT = sys.argv[1] if len(sys.argv) > 1 else "personal"
W, H = (1080, 1350) if VARIANT == "personal" else (1080, 1920)
FPS, DUR = 30, 12
N = 2600
rng = np.random.default_rng(2027)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

def text_points(text, size, cy, n):
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, size)
    box = d.textbbox((0, 0), text, font=f)
    d.text(((W - (box[2]-box[0]))/2 - box[0], cy - (box[3]-box[1])/2 - box[1]), text, font=f, fill=255)
    ys, xs = np.nonzero(np.array(img) > 128)
    idx = rng.choice(len(xs), size=n, replace=len(xs) < n)
    return np.stack([xs[idx], ys[idx]], axis=1).astype(float)

CY = int(H * 0.40)
p2026 = text_points("2026", int(W*0.34), CY, N)
p2027 = text_points("2027", int(W*0.34), CY, N)

# fireworks: each particle gets a burst centre, launch time, velocity
bursts = [(0.22,0.30),(0.78,0.26),(0.50,0.20),(0.30,0.42),(0.72,0.44),(0.50,0.34)]
burst_of = rng.integers(0, len(bursts), N)
centres = np.array([[bursts[b][0]*W, bursts[b][1]*H] for b in burst_of], float)
launch = 2.2 + burst_of * 0.45 + rng.normal(0, 0.05, N)
ang = rng.uniform(0, 2*math.pi, N)
speed = rng.uniform(60, 430, N) * (H/1350)
vel = np.stack([np.cos(ang)*speed, np.sin(ang)*speed - 60], axis=1)
PALETTE = np.array([[255,209,102],[255,107,107],[118,255,203],[116,185,255],[255,159,243],[255,255,255]], float)
fw_color = PALETTE[rng.integers(0, len(PALETTE), N)]
cool = np.tile(np.array([190.,215,255]), (N,1)) + rng.normal(0, 18, (N,3))
gold = np.stack([np.full(N,255.), rng.uniform(180,220,N), rng.uniform(70,130,N)], axis=1)

stars = np.stack([rng.uniform(0,W,420), rng.uniform(0,H*0.75,420)], axis=1)
star_b = rng.uniform(40, 170, 420)

def background():
    top = np.array([5.,10,32]); bot = np.array([16.,24,64])
    grad = np.linspace(0,1,H)[:,None,None]
    img = (top*(1-grad) + bot*grad).repeat(W, axis=1).astype(np.uint8)
    im = Image.fromarray(img); d = ImageDraw.Draw(im, "RGBA")
    for (x,y),b in zip(stars, star_b):
        d.ellipse([x-1.4,y-1.4,x+1.4,y+1.4], fill=(255,255,255,int(b)))
    # Barcelona skyline silhouette with Sagrada Familia-like spires (abstract)
    base = H
    d.rectangle([0, H*0.90, W, base], fill=(3,6,18,255))
    for x, w, h in [(0.02,0.16,0.07),(0.80,0.18,0.08),(0.16,0.10,0.05),(0.72,0.09,0.05)]:
        d.rectangle([W*x, H*(0.90-h), W*(x+w), base], fill=(3,6,18,255))
    for cx, h, w in [(0.40,0.20,0.045),(0.465,0.26,0.05),(0.535,0.23,0.05),(0.60,0.17,0.045)]:
        x0, x1 = W*(cx-w/2), W*(cx+w/2); top_y = H*(0.90-h)
        d.polygon([(x0,base),(x0,top_y+H*0.05),(W*cx,top_y),(x1,top_y+H*0.05),(x1,base)], fill=(3,6,18,255))
        d.ellipse([W*cx-5, top_y-12, W*cx+5, top_y-2], fill=(255,209,102,220))
    for _ in range(140):  # lit windows
        x, y = rng.uniform(0,W), rng.uniform(H*0.885, H*0.985)
        d.rectangle([x,y,x+3,y+4], fill=(255,214,140,int(rng.uniform(60,190))))
    return im

BG = background()

def ease(t): return 1 - (1-t)**3
def clamp01(x): return min(1.0, max(0.0, x))

def positions(t):
    """Return particle positions + colours at time t (seconds)."""
    if t < 2.2:  # 2026 shimmering
        jitter = rng.normal(0, 1.1, (N,2))
        fade = clamp01(t/0.6)
        return p2026 + jitter, cool * (0.35 + 0.65*fade)
    if t < 6.8:  # fireworks with gravity + drag, analytic integration
        dt = np.maximum(t - launch, 0)
        # drag k=0.55/s: x = x0 + v/k*(1-e^-kt); y adds gravity term
        k, g = 0.55, 300.0*(H/1350)
        e = np.exp(-k*dt)
        pos = centres.copy()
        pos[:,0] += vel[:,0]/k*(1-e)
        pos[:,1] += (vel[:,1]+g/k)/k*(1-e) - (g/k)*dt
        before = t < launch  # still travelling up as a rocket dot
        pos[before] = np.stack([centres[before,0],
                                H*0.90 - (H*0.90-centres[before,1])*clamp01((t-1.9)/max(0.01,(launch[before]-1.9).mean()))], axis=1) if before.any() else pos[before]
        life = np.exp(-np.maximum(dt-1.1,0)*1.5)
        return pos, fw_color * np.clip(life,0,1)[:,None]
    # regroup into 2027
    # start point = where each particle ended its firework flight
    dt = np.maximum(6.8 - launch, 0); k, g = 0.55, 300.0*(H/1350); e = np.exp(-k*dt)
    start = centres.copy()
    start[:,0] += vel[:,0]/k*(1-e)
    start[:,1] += (vel[:,1]+g/k)/k*(1-e) - (g/k)*dt
    u = ease(clamp01((t-6.8)/2.0))
    pos = start*(1-u) + p2027*u
    col = fw_color*(1-u) + gold*u
    if t > 8.8:
        pos = pos + rng.normal(0, 0.8, (N,2))
    return pos, col

def draw_text(d, text, cy, size, alpha, color=(255,255,255)):
    if alpha <= 0: return
    f = ImageFont.truetype(FONT_R, size)
    box = d.textbbox((0,0), text, font=f)
    d.text(((W-(box[2]-box[0]))/2-box[0], cy), text, font=f, fill=color+(int(255*alpha),))

def frame(t):
    im = BG.copy()
    pos, col = positions(t)
    glow = Image.new("RGB", (W//3, H//3), (0,0,0))
    gd = ImageDraw.Draw(glow)
    for (x,y), c in zip(pos[::2]/3, col[::2]):
        gd.ellipse([x-2,y-2,x+2,y+2], fill=tuple(np.clip(c,0,255).astype(int)))
    im = Image.blend(im, Image.blend(im, glow.resize((W,H)).filter(ImageFilter.GaussianBlur(6)), 0.55), 0.75)
    d = ImageDraw.Draw(im, "RGBA")
    for (x,y), c in zip(pos, col):
        r = 2.6
        d.ellipse([x-r,y-r,x+r,y+r], fill=tuple(np.clip(c,0,255).astype(int))+(255,))
    # proper demonstration: live terminal showing the code that makes it
    ta = clamp01(t/0.5) * (1 - clamp01((t-6.2)/0.6))
    if ta > 0:
        lines = ["$ python render.py", "2600 partículas = 2600 datos",
                 "fuegos: gravedad + resistencia del aire",
                 "2026 -> explosión -> 2027"]
        mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", int(W*0.030))
        bw, bh = int(W*0.86), int(H*0.028)*4 + 36
        d.rounded_rectangle([W*0.07, H*0.045, W*0.07+bw, H*0.045+bh], 18,
                            fill=(8,14,34,int(215*ta)), outline=(90,140,255,int(160*ta)), width=2)
        for i, ln in enumerate(lines):
            shown = ln[:max(0, int((t - i*0.55) * 34))] if t > i*0.55 else ""
            d.text((W*0.07+24, H*0.045+18+i*int(H*0.028)), shown, font=mono,
                   fill=(140,255,190,int(255*ta)) if i == 0 else (215,230,255,int(255*ta)))
    top = "2026, en datos" if VARIANT=="personal" else "Gràcies per aquest 2026"
    draw_text(d, top, int(H*0.205), int(W*0.045), clamp01(t/0.8)*(1-clamp01((t-2.0)/0.5)), (170,200,255))
    a = clamp01((t-9.0)/0.8)
    if VARIANT == "personal":
        draw_text(d, "Feliz 2027", int(H*0.60), int(W*0.075), a, (255,209,102))
        draw_text(d, "¿Qué nombre pongo en el tuyo?", int(H*0.70), int(W*0.047), clamp01((t-9.6)/0.8))
        draw_text(d, "Coméntalo y te lo hago  ·  Abdullah Fasih · Barcelona", int(H*0.755), int(W*0.036), clamp01((t-10.1)/0.8), (190,205,240))
    else:
        draw_text(d, "Feliç 2027 · Feliz 2027", int(H*0.585), int(W*0.068), a, (255,209,102))
        draw_text(d, "Kinetic Mobiles · Sagrada Família", int(H*0.665), int(W*0.048), clamp01((t-9.6)/0.8))
        draw_text(d, "Comenta tu nombre y te hacemos el tuyo", int(H*0.72), int(W*0.042), clamp01((t-10.1)/0.8), (190,205,240))
    return im

out = f"assets/new-year-2027-{VARIANT}.mp4"
proc = subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
                         "-r",str(FPS),"-i","-","-c:v","libx264","-pix_fmt","yuv420p",
                         "-crf","19","-movflags","+faststart", out], stdin=subprocess.PIPE,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for i in range(FPS*DUR):
    im = frame(i/FPS)
    if i == FPS*11:
        im.save(f"assets/poster-{VARIANT}.png")
    proc.stdin.write(np.array(im).tobytes())
proc.stdin.close(); proc.wait()
print("OK", out)
