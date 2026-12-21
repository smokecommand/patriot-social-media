import os, subprocess, textwrap, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

D = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(D, "media")
OUT = "/home/user/patriot-social/ideas"; os.makedirs(OUT, exist_ok=True)
NAVY = (11, 31, 58); GOLD = (212, 146, 10); RED = (178, 34, 34); WHITE = (255, 255, 255); ICE = (120, 190, 235)
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FBOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FMED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def F(p, s): return ImageFont.truetype(p, s)
LOGO = Image.open(os.path.join(M, "logo.png")).convert("RGBA")
def logo(w):
    return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)

def cover(img, w, h, zoom=1.0):
    iw, ih = img.size; s = max(w / iw, h / ih) * zoom
    im = img.resize((int(iw * s), int(ih * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def shade(im, top, bottom, color=NAVY):
    w, h = im.size; ov = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(ov)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=color + (int(255 * (top + (bottom - top) * y / h)),))
    return Image.alpha_composite(im.convert("RGBA"), ov)

def ctext(d, y, t, f, fill, W):
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)

def wrap(d, x, y, t, f, fill, width, lh):
    for line in textwrap.wrap(t, width):
        d.text((x, y), line, font=f, fill=fill); y += lh
    return y

def bar(d, W, H, h=150, im=None):
    d.rectangle([0, H - h, W, H], fill=NAVY); d.rectangle([0, H - h, W, H - h + 8], fill=GOLD)
    lg = logo(140); im.alpha_composite(lg, (40, H - h + 8 + (h - 8 - lg.height) // 2))
    d.text((215, H - h + 30), "24/7 Emergency Response", font=F(FBOLD, 36), fill=WHITE)
    d.text((215, H - h + 80), "346.688.9124  ·  www.patriotwms.com", font=F(FMED, 34), fill=GOLD)

def end_card(W=1080, H=1920):
    fr = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(fr)
    pass
    lg = logo(620); fr.paste(lg, ((W - lg.width) // 2, 230), lg)
    ctext(d, 870, "ON-SITE IN", F(FB, 70), WHITE, W); ctext(d, 955, "60 MINUTES", F(FB, 120), GOLD, W)
    ctext(d, 1130, "Greater Houston · 24/7 · No voicemail", F(FMED, 42), WHITE, W)
    ctext(d, 1290, "346.688.9124", F(FB, 110), WHITE, W)
    ctext(d, 1460, "Father & son owned · Manvel, TX", F(FMED, 38), WHITE, W)
    return fr

def render_reel(name, slides, FPS=30):
    """slides: list of dicts {bg: photo filename or color tuple, kicker, title, body, secs}"""
    W, H = 1080, 1920
    global SMALL; SMALL = logo(220)
    fd = os.path.join(D, "frames_" + name); os.makedirs(fd, exist_ok=True)
    for f_ in os.listdir(fd): os.remove(os.path.join(fd, f_))
    n = 0
    for s in slides:
        N = int(s.get("secs", 3) * FPS)
        src = Image.open(f"{M}/{s['bg']}") if isinstance(s["bg"], str) else None
        for i in range(N):
            p = i / N
            if src:
                fr = shade(cover(src, W, H, 1.0 + 0.08 * p), 0.15, 0.85)
            else:
                fr = Image.new("RGBA", (W, H), s["bg"] + (255,))
                dd = ImageDraw.Draw(fr)
                for k in range(14):  # drifting ice/rain specks
                    x = (k * 173 + int(p * 300)) % W; y = (k * 311 + int(p * 900 * (1 + k % 3))) % H
                    dd.ellipse([x, y, x + 10, y + 10], fill=s.get("speck", ICE) + (90,))
            a = min(1, i / 8)
            t = Image.new("RGBA", (W, H)); td = ImageDraw.Draw(t); c = lambda col: col + (int(255 * a),)
            y = s.get("y", 1080)
            if s.get("kicker"):
                td.text((90, y - 90), s["kicker"], font=F(FBOLD, 46), fill=c(s.get("kcol", GOLD)))
            td.rectangle([90, y - 25, 250, y - 13], fill=c(GOLD))
            yy = y
            for line in s["title"].split("\n"):
                td.text((90, yy), line, font=F(FB, s.get("tsize", 104)), fill=c(WHITE)); yy += int(s.get("tsize", 104) * 1.1)
            yy += 30
            for line in s.get("body", "").split("\n"):
                if line: td.text((90, yy), line, font=F(FBOLD, 50), fill=c(WHITE)); yy += 68
            fr = Image.alpha_composite(fr, t); fr.alpha_composite(SMALL, (70, 90))
            fr.convert("RGB").save(f"{fd}/{n:05d}.jpg", quality=88); n += 1
    ec = end_card()
    for i in range(int(3 * FPS)):
        ec.save(f"{fd}/{n:05d}.jpg", quality=88); n += 1
    out = f"{OUT}/{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{fd}/%05d.jpg",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "21", "-c:a", "aac", "-movflags", "+faststart", out], check=True)
    # contact strip of key frames for preview
    picks = [int((sum(x.get("secs", 3) for x in slides[:k]) + slides[k].get("secs", 3) * 0.8) * FPS) for k in range(len(slides))] + [n - 1]
    strip = Image.new("RGB", (len(picks) * 270, 480), WHITE)
    for k, fi in enumerate(picks):
        strip.paste(Image.open(f"{fd}/{fi:05d}.jpg").resize((270, 480)), (k * 270, 0))
    strip.save(f"{OUT}/{name}_preview.jpg", quality=88)

# ---------- 1. Freeze alert reel (graphic only) ----------
ICEBG = (14, 42, 74)
render_reel("1_freeze_alert_reel", [
    dict(bg=ICEBG, kicker="HOUSTON FREEZE ALERT", kcol=ICE, title="PROTECT\nYOUR PIPES\nTONIGHT", secs=3),
    dict(bg=ICEBG, kicker="STEP 1", title="DRIP YOUR\nFAUCETS", body="Especially on outside walls.", secs=2.6),
    dict(bg=ICEBG, kicker="STEP 2", title="OPEN SINK\nCABINETS", body="Let warm air reach the pipes.", secs=2.6),
    dict(bg=ICEBG, kicker="STEP 3", title="COVER OUTDOOR\nPIPES", tsize=92, body="Disconnect hoses. Wrap hose bibs.", secs=2.6),
    dict(bg=ICEBG, kicker="STEP 4", title="KNOW YOUR\nSHUTOFF", body="If a pipe bursts, shut the main first.\nThen call us.", secs=3),
])

# ---------- 3. First 48 hours reel (real job photos) ----------
render_reel("3_first_48_hours_reel", [
    dict(bg="p1.jpg", kicker="WATER DAMAGE TIMELINE", title="THE FIRST\n48 HOURS", secs=2.8),
    dict(bg="p4.jpg", kicker="HOUR 1", title="WATER\nSPREADS", body="Into carpet, pad and baseboards.", secs=2.8),
    dict(bg="p6.jpg", kicker="HOURS 1–24", title="MATERIALS\nSOAK IT UP", body="Drywall wicks. Wood floors swell.", secs=2.8),
    dict(bg="p2.jpg", kicker="24–48 HOURS", title="MOLD RISK\nBEGINS", body="This is the window that matters.", secs=2.8),
    dict(bg="p9.jpg", kicker="THE FIX", title="CALL EARLY", body="We find hidden water with thermal\nimaging and start drying fast.", secs=3),
])

# ---------- 4. Storm ready reel (graphic only) ----------
STORM = (20, 30, 45)
render_reel("4_storm_ready_reel", [
    dict(bg=STORM, kicker="STORM SEASON", kcol=ICE, title="IS YOUR\nHOME\nREADY?", secs=3),
    dict(bg=STORM, kicker="✓ CHECK", title="CLEAR YOUR\nGUTTERS", body="Overflow finds its way inside.", secs=2.4),
    dict(bg=STORM, kicker="✓ CHECK", title="TEST YOUR\nSUMP PUMP", body="Before the rain, not during.", secs=2.4),
    dict(bg=STORM, kicker="✓ CHECK", title="FIND YOUR\nSHUTOFF", body="Every adult in the house should know.", secs=2.4),
    dict(bg=STORM, kicker="✓ CHECK", title="SAVE OUR\nNUMBER", body="346.688.9124 — 24/7, no voicemail.", secs=3),
])

# ---------- 2. 5 signs carousel (1080x1350 slides) ----------
def carousel():
    W, H = 1080, 1350
    slides = [
        (None, "5 SIGNS OF A\nHIDDEN LEAK", "Swipe → before it becomes\na big repair"),
        ("p2.jpg", "1. CEILING STAINS", "Yellow or brown rings mean water is\ngetting in from above."),
        ("p5.jpg", "2. WARPED FLOORS", "Cupping, buckling or soft spots\nmean moisture underneath."),
        ("p6.jpg", "3. MUSTY SMELL", "That damp odor usually means\nwet materials you can't see."),
        ("p1.jpg", "4. PEELING PAINT\nOR BASEBOARDS", "Water behind the wall pushes\npaint and trim loose."),
        ("p9.jpg", "5. A HIGHER\nWATER BILL", "Usage up with no reason?\nSomething is leaking."),
        (None, "SEE A SIGN?", "We find hidden water with thermal\nimaging. Call 346.688.9124"),
    ]
    paths = []
    for k, (ph, title, body) in enumerate(slides, 1):
        if ph:
            im = shade(cover(Image.open(f"{M}/{ph}"), W, H), 0.1, 0.9)
        else:
            im = Image.new("RGBA", (W, H), NAVY + (255,))
        d = ImageDraw.Draw(im)
        if not ph:
            lg = logo(300); im.alpha_composite(lg, ((W - lg.width) // 2, 70))
        y = 640 if ph else 430
        d.rectangle([80, y - 30, 240, y - 18], fill=GOLD)
        for line in title.split("\n"):
            d.text((80, y), line, font=F(FB, 88), fill=WHITE); y += 100
        y += 20
        for line in body.split("\n"):
            d.text((80, y), line, font=F(FBOLD, 46), fill=GOLD if not ph else WHITE); y += 62
        d.text((W - 150, 60), f"{k}/{len(slides)}", font=F(FBOLD, 38), fill=WHITE)
        bar(d, W, H, im=im)
        p = f"{OUT}/2_hidden_leak_carousel_{k}.jpg"; im.convert("RGB").save(p, quality=92); paths.append(p)
    strip = Image.new("RGB", (len(paths) * 240, 300), WHITE)
    for k, p in enumerate(paths): strip.paste(Image.open(p).resize((240, 300)), (k * 240, 0))
    strip.save(f"{OUT}/2_hidden_leak_carousel_preview.jpg", quality=88)

# ---------- 5. Insurance post ----------
def insurance():
    W, H = 1080, 1350
    im = shade(cover(Image.open(f"{M}/p4.jpg"), W, H), 0.6, 0.93); d = ImageDraw.Draw(im)
    d.text((80, 110), "DOES INSURANCE", font=F(FB, 84), fill=WHITE)
    d.text((80, 205), "COVER WATER DAMAGE?", font=F(FB, 72), fill=GOLD)
    rows = [("✓", "Sudden burst pipe or appliance failure", "Usually covered", (90, 200, 120)),
            ("✗", "Slow leak over weeks or months", "Often denied", (225, 80, 80)),
            ("✗", "Outside flooding (rising water)", "Needs flood insurance", (225, 80, 80))]
    y = 390
    for sym, a, b, col in rows:
        d.text((80, y), sym, font=F(SYM, 64), fill=col)
        d.text((170, y), a, font=F(FBOLD, 44), fill=WHITE)
        d.text((170, y + 60), b, font=F(FMED, 40), fill=col); y += 160
    y += 20
    d.rectangle([80, y, W - 80, y + 230], fill=NAVY + (235,), outline=GOLD, width=4)
    d.text((115, y + 30), "We bill your insurance directly.", font=F(FBOLD, 44), fill=WHITE)
    d.text((115, y + 95), "Every job documented the way", font=F(FMED, 38), fill=WHITE)
    d.text((115, y + 145), "adjusters need it.", font=F(FMED, 38), fill=WHITE)
    d.text((80, H - 200), "Every policy is different. Check yours.", font=F(FMED, 30), fill=(200, 205, 215))
    bar(d, W, H, im=im)
    im.convert("RGB").save(f"{OUT}/5_insurance_post.jpg", quality=92)

carousel(); insurance(); print("done")
