"""Build PWMS reels to Dustin's Dec 20 and Dec 22 2026 rules.

Usage: python3 reels_v9.py PHOTO_DIR OUT_DIR [reel-name ...]
PHOTO_DIR holds <code>.jpg files (codes are listed in photo_log.md).
Layout: 2.8 s per photo, 0.4 s crossfade, 300 px corner logo, 700 px end-card logo.
Everything stays inside the area the Facebook and Instagram apps leave clear (see SAFE_*),
measured on Dustin's phone Dec 22: the app crops about 55 px off each side, covers the top
with the clock and buttons, the right edge with like/share icons, and the bottom with the
page name and caption.
Sound: reels-v2/03-first-48-hours.mp4, 0-10.4 s then the 4.4-10.4 s phrase repeated.
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
LOGO = Image.open(os.path.join(REPO, "agent/assets/logo.png")).convert("RGBA")
SOUND = os.path.join(REPO, "reels-v2/03-first-48-hours.mp4")
FONTS = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
W, H, PHOTO_H = 1080, 1920, 1440
NAVY, GOLD, WHITE, SOFT = (27, 41, 71), (230, 162, 26), (255, 255, 255), (226, 232, 242)
SLIDE, FADE, END, BED = 2.8, 0.4, 4.2, 30
SAFE_LEFT, SAFE_TOP, BOTTOM = 95, 268, 1590  # BOTTOM = lowest edge of the wording
TEXT_W = 810  # from SAFE_LEFT up to the like/share icons (x 905)
TEXT = {"title": 92, "body": 46, "kicker": 40}
# reels first approved with larger wording keep that size
TEXT_BY_REEL = {name: {"title": 104, "body": 50, "kicker": 46}
                for name in ("11-water-on-hardwood", "12-tile-and-block-walls", "03-first-48-hours",
                             "04-midnight-call-24-7", "05-storm-ready", "07-hidden-water", "08-small-leak-big-spread")}

# blur = boxes (in 1080x1440 photo pixels) over papers, labels or anything private.
# crop = (left, top, right, bottom) as fractions of the photo; keep it 3:4.
REELS = {
    "10-flood-cuts-bedroom": (("FLOODED HOME?", "CUT IT. DRY IT.", "Then we rebuild it · 24/7"), [
        dict(c="B14", kicker="FLOODED BEDROOM", title="WET\nDRYWALL", body="Water wicks up the walls fast."),
        dict(c="B13", kicker="SO WE", title="FLOOD\nCUT", body="Wet drywall cut out."),
        dict(c="B15", kicker="NOTHING HIDDEN", title="OPEN TO\nTHE STUDS", body="Now the walls can dry.")]),
    "11-water-on-hardwood": (("WATER ON HARDWOOD?", "DON'T WAIT ON IT.", "Fast drying protects your floors · 24/7"), [
        dict(c="B02", kicker="SEE THAT DARK SPOT?", title="WATER IN\nTHE WOOD", body="Hardwood soaks it up."),
        dict(c="B07", kicker="DOORS OFF", title="WALLS\nOPENED", body="Moisture can't hide behind drywall."),
        dict(c="B03", crop=(0, 0.08, 0.86, 0.94), kicker="EVERY ROOM", title="CHECKED", body="We meter the floors and walls.")]),
    "12-tile-and-block-walls": (("WATER IN THE WALLS?", "OPEN IT. DRY IT.", "Then we put it back together · 24/7"), [
        dict(c="D00", kicker="TILE FLOORS, BLOCK WALLS", title="WATER STILL\nGETS IN", body="Drywall and baseboards soak it up."),
        dict(c="D04", kicker="FLOOD CUT", title="ALL THE WAY\nAROUND", body="Wet drywall out, wall by wall."),
        dict(c="D05", kicker="VANITY PULLED", title="READY\nTO DRY", body="Next step: rebuild.")]),
    "13-contents-covered": (("FLOODED HOME?", "WE COVER YOUR STUFF.", "Then we dry the house · 24/7"), [
        dict(c="A01", blur=[(238, 868, 428, 956)], kicker="FURNITURE", title="UP OFF\nTHE FLOOR", body="Moved before the walls come open."),
        dict(c="A02", crop=(0.33, 0.13, 1.0, 0.80), blur=[(542, 966, 768, 1092)], kicker="WRAPPED IN", title="PLASTIC", body="Kept clean from the dust."),
        dict(c="A04", blur=[(332, 846, 484, 906)], kicker="THEN", title="FLOOD\nCUTS", body="Wet drywall out, walls drying.")]),
    # Reels 03-08 use photos/reel-rebuild-2026-12 as PHOTO_DIR.
    "03-first-48-hours": (("ON-SITE IN", "60 MINUTES", "Greater Houston · 24/7 · No voicemail"), [
        dict(c="past12", kicker="WATER DAMAGE TIMELINE", title="THE FIRST\n48 HOURS", body=""),
        dict(c="past2", kicker="HOUR 1", title="WATER\nSPREADS", body="Into carpet, pad and baseboards."),
        dict(c="past13", kicker="HOURS 1–24", title="MATERIALS\nSOAK IT UP", body="Drywall wicks. Wood floors swell."),
        dict(c="past16", kicker="24–48 HOURS", title="MOLD RISK\nBEGINS", body="This is the window that matters."),
        dict(c="past5", kicker="THE FIX", title="CALL EARLY", body="We answer 24/7 and start drying fast.")]),
    "04-midnight-call-24-7": (("ON-SITE IN", "60 MINUTES", "Greater Houston · 24/7 · No voicemail"), [
        dict(c="past8", kicker="2 A.M. CALL?", title="WATER\nDOESN'T WAIT", body=""),
        dict(c="past21", kicker="24/7 LIVE DISPATCH", title="A REAL PERSON\nANSWERS", body="No voicemail. Ever."),
        dict(c="past26", kicker="ON-SITE IN 60 MINUTES", title="CREW AND\nGEAR, READY", body="No second trip for equipment."),
        dict(c="past29", kicker="RIGHT AWAY", title="DRYING\nSTARTS", body="Extraction, air movers and dehumidifiers set up that night.")]),
    "05-storm-ready": (("ON-SITE IN", "60 MINUTES", "Greater Houston · 24/7 · No voicemail"), [
        dict(c="web_flooded_street", kicker="STORM SEASON", title="IS YOUR HOME\nREADY?", body=""),
        dict(c="p2", kicker="CHECK", title="CLEAR YOUR\nGUTTERS", body="Overflow finds its way inside."),
        dict(c="p6", kicker="CHECK", title="TEST YOUR\nSUMP PUMP", body="Before the rain, not during."),
        dict(c="p5", blur=[(95, 95, 260, 215), (0, 280, 98, 550)], kicker="CHECK", title="FIND YOUR\nSHUTOFF", body="Every adult in the house should know where it is."),
        dict(c="past37", kicker="CHECK", title="SAVE OUR\nNUMBER", body="346.688.9124\n24/7, no voicemail.")]),
    "07-hidden-water": (("ON-SITE IN", "60 MINUTES", "Greater Houston · 24/7 · No voicemail"), [
        dict(c="d10", crop=(0.1, 0.2, 0.9, 1.0), kicker="WHAT YOU CAN'T SEE", title="HIDDEN\nWATER", body="Thermal shows what's behind the wall."),
        dict(c="d13", kicker="BEHIND THE DRYWALL", title="WET WALL\nCAVITIES", body="Open it up, or it molds."),
        dict(c="d14", kicker="UNDER THE FLOORING", title="SOAKED\nSUBFLOOR", body="Dry it. Don't trap it.")]),
    "08-small-leak-big-spread": (("ON-SITE IN", "60 MINUTES", "Greater Houston · 24/7 · No voicemail"), [
        dict(c="d08", kicker="IT STARTS SMALL", title="ONE LEAK", body="A supply line, a dishwasher,\na water heater."),
        dict(c="d04", kicker="THEN IT TRAVELS", title="UNDER CABINETS\nAND CARPET", body="Further than the wet spot shows."),
        dict(c="d11", kicker="WE STOP IT", title="DRIED TO\nSTANDARD", body="IICRC S500. Readings every day.")]),
    "14-high-flood-cuts": (("HIGH WATER?", "CUT HIGH. DRY RIGHT.", "Then we rebuild it · 24/7"), [
        dict(c="C08", kicker="CUT ABOVE", title="THE WATER\nLINE", body="Four feet up in this house."),
        dict(c="C03", kicker="EVERY WALL", title="OPENED", body="Room after room."),
        dict(c="C02", kicker="AROUND EVERY", title="DOOR", body="Trim off, studs open to dry.")]),
}


def font(weight, size):
    return ImageFont.truetype(FONTS % weight, size)


def logo(width):
    return LOGO.resize((width, round(LOGO.height * width / LOGO.width)), Image.LANCZOS)


def fit(draw, text, weight, size, width):
    while draw.textlength(text, font=font(weight, size)) > width:
        size -= 2
    return font(weight, size)


def wrap(draw, text, f, width):
    """One line if it fits, otherwise two lines of about the same length."""
    if "\n" in text:
        return text.split("\n")
    if draw.textlength(text, font=f) <= width:
        return [text]
    words = text.split()
    splits = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
    return list(min(splits, key=lambda pair: max(draw.textlength(t, font=f) for t in pair)))


def center(draw, y, text, f, fill):
    draw.text(((W - draw.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def slide(photo_dir, s, size):
    im = ImageOps.exif_transpose(Image.open(os.path.join(photo_dir, s["c"] + ".jpg"))).convert("RGB")
    if "crop" in s:
        l, t, r, b = s["crop"]
        im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
    im = ImageOps.autocontrast(ImageOps.fit(im, (W, PHOTO_H), Image.LANCZOS), cutoff=0.3)
    for box in s.get("blur", []):
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rectangle(box, fill=255)
        im.paste(im.filter(ImageFilter.GaussianBlur(12)), (0, 0), mask.filter(ImageFilter.GaussianBlur(4)))
    fr = Image.new("RGB", (W, H), NAVY)
    fr.paste(im, (0, 0))
    d = ImageDraw.Draw(fr)
    # stack the wording upward from BOTTOM
    body_font = font("SemiBold", size["body"])
    body = wrap(d, s["body"], body_font, TEXT_W) if s["body"] else []
    lines = s["title"].split("\n")
    step, body_step = round(size["title"] * 1.1), round(size["body"] * 1.25)
    body_y = BOTTOM - body_step * len(body)
    title_y = body_y - 10 - step * len(lines)
    rule_y = title_y - 8
    kicker_y = rule_y - 12 - round(size["kicker"] * 1.15)
    # solid navy behind the wording, with only a short soft edge above it
    edge = kicker_y - 20
    fade = Image.new("L", (1, H), 255)
    for y in range(edge):
        fade.putpixel((0, y), max(0, min(255, int(255 * (y - edge + 55) / 55))))
    fr.paste(NAVY, (0, 0), fade.resize((W, H)))
    d.text((SAFE_LEFT, kicker_y), s["kicker"], font=font("Bold", size["kicker"]), fill=GOLD)
    d.rectangle([SAFE_LEFT, rule_y, SAFE_LEFT + 90, rule_y + 6], fill=GOLD)
    title_font = min((fit(d, line, "ExtraBold", size["title"], TEXT_W) for line in lines), key=lambda f: f.size)
    for i, line in enumerate(lines):
        d.text((SAFE_LEFT, title_y + step * i), line, font=title_font, fill=WHITE)
    for i, line in enumerate(body):
        d.text((SAFE_LEFT, body_y + body_step * i), line, font=body_font, fill=SOFT)
    # tight shadow so the white logo reads on pale walls without hazing the photo
    lg = logo(300)
    shadow = Image.new("L", (W, H), 0)
    shadow.paste(lg.getchannel("A"), (SAFE_LEFT, SAFE_TOP + 3))
    shadow = shadow.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(225, v * 2))
    fr.paste((8, 14, 28), (0, 0), shadow)
    fr.paste(lg, (SAFE_LEFT, SAFE_TOP), lg)
    return fr


def end_card(question, big, sub):
    fr = Image.new("RGB", (W, H), NAVY)
    lg = logo(700)
    fr.paste(lg, ((W - 700) // 2, 262), lg)
    d = ImageDraw.Draw(fr)
    center(d, 932, question, fit(d, question, "Bold", 72, 880), WHITE)
    center(d, 1020, big, fit(d, big, "ExtraBold", 82, 880), GOLD)
    # from here down the like/share icons take the right side, so lines stay under 730 px
    center(d, 1138, sub, fit(d, sub, "Medium", 44, 730), SOFT)
    center(d, 1210, "346.688.9124", fit(d, "346.688.9124", "Bold", 116, 730), WHITE)
    center(d, 1352, "www.patriotwms.com", font("SemiBold", 48), WHITE)
    center(d, 1440, "Licensed & IICRC Certified", font("SemiBold", 44), GOLD)
    center(d, 1508, "Houston, TX & surrounding areas", font("Medium", 40), SOFT)
    return fr


def build(name, photo_dir, out_dir):
    end, slides = REELS[name]
    frames = [slide(photo_dir, s, TEXT_BY_REEL.get(name, TEXT)) for s in slides] + [end_card(*end)]
    total = SLIDE * len(slides) + END
    if total > BED:
        sys.exit(f"{name}: reel is longer than the {BED} s sound bed")
    out = os.path.join(out_dir, name + ".mp4")
    with tempfile.TemporaryDirectory() as tmp:
        cmd, chain, last = ["ffmpeg", "-y", "-v", "error"], [], "0:v"
        for i, fr in enumerate(frames):
            path = os.path.join(tmp, f"{i}.png")
            fr.save(path)
            secs = END if i == len(slides) else SLIDE + FADE
            cmd += ["-loop", "1", "-framerate", "30", "-t", f"{secs:.3f}", "-i", path]
        for i in range(1, len(frames)):
            chain.append(f"[{last}][{i}:v]xfade=transition=fade:duration={FADE}:offset={SLIDE * i:.3f}[v{i}]")
            last = f"v{i}"
        n = len(frames)
        cmd += ["-i", SOUND]
        repeats = 4  # 10.4 s + 4 x 6.0 s covers the 30 s bed
        chain.append(f"[{last}]format=yuv420p[v]")
        chain.append(f"[{n}:a]asplit={repeats + 1}" + "".join(f"[s{i}]" for i in range(repeats + 1)))
        chain.append("[s0]atrim=0:10.4,asetpts=PTS-STARTPTS[p0]")
        chain += [f"[s{i}]atrim=4.4:10.4,asetpts=PTS-STARTPTS[p{i}]" for i in range(1, repeats + 1)]
        chain.append("".join(f"[p{i}]" for i in range(repeats + 1))
                     + f"concat=n={repeats + 1}:v=0:a=1,atrim=0:{total:.3f},afade=t=out:st={total - 1.5:.3f}:d=1.5[a]")
        cmd += ["-filter_complex", ";".join(chain), "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                "-map_metadata", "-1", "-movflags", "+faststart", out]
        subprocess.run(cmd, check=True)
    print(out, total)


if __name__ == "__main__":
    photos, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    for reel in sys.argv[3:] or REELS:
        build(reel, photos, out)
