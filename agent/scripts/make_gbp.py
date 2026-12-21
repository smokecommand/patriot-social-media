import os, shutil
from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageStat

D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, "make_five.py")).read().split("# ---------- 1. Freeze")[0]
exec(compile(src, "helpers", "exec"), globals())
PAST = os.path.join(D, "past"); keep = open(os.path.join(PAST, "keep.txt")).read().split()
OUTG = "/home/user/patriot-social/google_business"; os.makedirs(OUTG, exist_ok=True)

def load(ref):
    p = os.path.join(PAST, keep[ref]) if isinstance(ref, int) else os.path.join(M, ref)
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    im = ImageOps.autocontrast(im, cutoff=1)
    mean = ImageStat.Stat(im.convert("L")).mean[0]
    if mean < 115: im = ImageEnhance.Brightness(im).enhance(min(1.35, 120 / max(mean, 1)))
    im = ImageEnhance.Color(im).enhance(1.1)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=3))

def cover2(img, w, h, dy=0.5):
    iw, ih = img.size; sc = max(w / iw, h / ih)
    im = img.resize((int(iw * sc), int(ih * sc)), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * dy)
    return im.crop((x, y, x + w, y + h))

def card(n, slug, ref, kicker, title, dy=0.5, W=1200, H=900):
    im = cover2(load(ref), W, H, dy)
    # bottom gradient only, so the photo stays the hero
    ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov)
    for y in range(int(H * 0.4), H):
        a = int(240 * ((y - H * 0.4) / (H * 0.6)) ** 1.1)
        d.line([(0, y), (W, y)], fill=NAVY + (a,))
    im = Image.alpha_composite(im.convert("RGBA"), ov); d = ImageDraw.Draw(im)
    lines = title.split("\n"); ts = 64
    y = H - 70 - len(lines) * int(ts * 1.1)
    kf = F(FBOLD, 30); kw = d.textlength(kicker, font=kf)
    d.rounded_rectangle([50, y - 72, 50 + kw + 28, y - 22], radius=8, fill=NAVY + (235,))
    d.text((64, y - 66), kicker, font=kf, fill=GOLD)
    for line in lines:
        d.text((60, y), line, font=F(FB, ts), fill=WHITE); y += int(ts * 1.1)
    lg = logo(190); im.alpha_composite(lg, (W - lg.width - 45, H - lg.height - 45))
    path = f"{OUTG}/{n:02d}_{slug}.jpg"; im.convert("RGB").save(path, quality=90)
    return path

posts = [
    (1, "emergency-water-extraction-houston", 30, "EMERGENCY WATER EXTRACTION", "Standing water?\nGet it out fast."),
    (2, "structural-drying-houston", 28, "STRUCTURAL DRYING", "Dried to IICRC\nstandards."),
    (3, "thermal-imaging-moisture-mapping", "p9.jpg", "MOISTURE MAPPING", "We find water\nyou can't see.", 0.95),
    (4, "mold-prevention-after-water-damage", 14, "MOLD PREVENTION", "Dry fast.\nStop mold first."),
    (5, "sewage-cleanup-category-3", 20, "SEWAGE CLEANUP", "Category 3 water,\nhandled safely."),
    (6, "storm-roof-leak-tarping", 35, "STORM & ROOF LEAKS", "Water from above?\nWe stop it."),
    (7, "commercial-water-damage-houston", 41, "COMMERCIAL WATER DAMAGE", "Equipped for\nlarge losses."),
    (8, "water-damage-insurance-claims", 25, "INSURANCE CLAIMS", "Documented the way\nadjusters need it."),
    (9, "burst-pipe-what-to-do", 18, "BURST PIPE?", "What to do in\nthe first 15 minutes."),
    (10, "water-damage-restoration-greater-houston", 23, "MANVEL · PEARLAND · SUGAR LAND", "On-site in 60 minutes\nacross Greater Houston."),
]
paths = [card(*p) for p in posts]
sheet = Image.new("RGB", (5 * 400, 2 * 300), WHITE)
for k, p in enumerate(paths): sheet.paste(Image.open(p).resize((400, 300)), ((k % 5) * 400, (k // 5) * 300))
sheet.save(os.path.join(D, "gbp_sheet.jpg"), quality=88)
print("\n".join(paths))
