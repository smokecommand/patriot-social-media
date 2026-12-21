import os, glob
from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageStat

D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, "make_five.py")).read().split("# ---------- 1. Freeze")[0]
exec(compile(src, "make_five_helpers", "exec"), globals())
EM = os.path.join(D, "media_enh"); os.makedirs(EM, exist_ok=True)

def enhance(name):
    """Photo-editing only (exposure, contrast, color, sharpness). Nothing added or removed."""
    out = os.path.join(EM, name)
    if os.path.exists(out): return out
    im = ImageOps.exif_transpose(Image.open(os.path.join(M, name))).convert("RGB")
    im = ImageOps.autocontrast(im, cutoff=1)
    mean = sum(ImageStat.Stat(im.convert("L")).mean) / 1
    if mean < 115: im = ImageEnhance.Brightness(im).enhance(min(1.35, 120 / max(mean, 1)))
    im = ImageEnhance.Color(im).enhance(1.12)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=3))
    im.save(out, quality=95); return out

def end_card(W=1080, H=1920, bgname="p2.jpg"):
    bg = cover(Image.open(enhance(bgname)), W, H).filter(ImageFilter.GaussianBlur(14))
    fr = shade(bg, 0.82, 0.92); d = ImageDraw.Draw(fr)
    lg = logo(620); fr.alpha_composite(lg, ((W - lg.width) // 2, 230))
    ctext(d, 870, "ON-SITE IN", F(FB, 70), WHITE, W); ctext(d, 955, "60 MINUTES", F(FB, 120), GOLD, W)
    ctext(d, 1130, "Greater Houston · 24/7 · No voicemail", F(FMED, 42), WHITE, W)
    ctext(d, 1290, "346.688.9124", F(FB, 110), WHITE, W)
    ctext(d, 1460, "Father & son owned · Manvel, TX", F(FMED, 38), WHITE, W)
    return fr.convert("RGB")

def render_reel(name, slides, FPS=30, outdir=OUT):
    W, H = 1080, 1920
    small = logo(220)
    fd = os.path.join(D, "frames_" + name); os.makedirs(fd, exist_ok=True)
    for f_ in os.listdir(fd): os.remove(os.path.join(fd, f_))
    n = 0
    for s in slides:
        img = Image.open(enhance(s["bg"]))
        N = int(s.get("secs", 3) * FPS)
        for i in range(N):
            p = i / N
            fr = shade(cover(img, W, H, 1.0 + 0.08 * p), 0.12, 0.85)
            a = min(1, i / 8); c = lambda col: col + (int(255 * a),)
            t = Image.new("RGBA", (W, H)); td = ImageDraw.Draw(t)
            y = s.get("y", 1080)
            if s.get("kicker"): td.text((90, y - 90), s["kicker"], font=F(FBOLD, 46), fill=c(GOLD))
            td.rectangle([90, y - 25, 250, y - 13], fill=c(GOLD))
            yy = y; ts = s.get("tsize", 104)
            for line in s["title"].split("\n"):
                td.text((90, yy), line, font=F(FB, ts), fill=c(WHITE)); yy += int(ts * 1.1)
            yy += 30
            for line in s.get("body", "").split("\n"):
                if line: td.text((90, yy), line, font=F(FBOLD, 50), fill=c(WHITE)); yy += 68
            fr = Image.alpha_composite(fr, t); fr.alpha_composite(small, (70, 90))
            fr.convert("RGB").save(f"{fd}/{n:05d}.jpg", quality=88); n += 1
    ec = end_card()
    for i in range(int(3 * FPS)):
        ec.save(f"{fd}/{n:05d}.jpg", quality=88); n += 1
    out = f"{outdir}/{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{fd}/%05d.jpg",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "21", "-c:a", "aac", "-movflags", "+faststart", out], check=True)
    picks = [int((sum(x.get("secs", 3) for x in slides[:k]) + slides[k].get("secs", 3) * 0.8) * FPS) for k in range(len(slides))] + [n - 1]
    strip = Image.new("RGB", (len(picks) * 270, 480), WHITE)
    for k, fi in enumerate(picks): strip.paste(Image.open(f"{fd}/{fi:05d}.jpg").resize((270, 480)), (k * 270, 0))
    strip.save(os.path.join(D, f"prev_{name}.jpg"), quality=85)

R = "/home/user/patriot-social"
render_reel("1_freeze_alert_reel", [
    dict(bg="web_frozen_pipes.jpg", kicker="HOUSTON FREEZE ALERT", title="PROTECT\nYOUR PIPES\nTONIGHT", secs=3),
    dict(bg="web_frozen_pipeline.jpg", kicker="STEP 1", title="DRIP YOUR\nFAUCETS", body="Especially on outside walls.", secs=2.6),
    dict(bg="p4.jpg", kicker="STEP 2", title="OPEN SINK\nCABINETS", body="Let warm air reach the pipes.", secs=2.6),
    dict(bg="web_frozen_outlet.jpg", kicker="STEP 3", title="COVER OUTDOOR\nPIPES", tsize=92, body="Disconnect hoses.\nWrap hose bibs.", secs=2.6),
    dict(bg="p1.jpg", kicker="STEP 4", title="KNOW YOUR\nSHUTOFF", body="If a pipe bursts, shut the\nmain first. Then call us.", secs=3),
])
render_reel("3_first_48_hours_reel", [
    dict(bg="p1.jpg", kicker="WATER DAMAGE TIMELINE", title="THE FIRST\n48 HOURS", secs=2.8),
    dict(bg="p4.jpg", kicker="HOUR 1", title="WATER\nSPREADS", body="Into carpet, pad and baseboards.", secs=2.8),
    dict(bg="p6.jpg", kicker="HOURS 1–24", title="MATERIALS\nSOAK IT UP", body="Drywall wicks. Wood floors swell.", secs=2.8),
    dict(bg="p2.jpg", kicker="24–48 HOURS", title="MOLD RISK\nBEGINS", body="This is the window that matters.", secs=2.8),
    dict(bg="p9.jpg", kicker="THE FIX", title="CALL EARLY", body="We find hidden water with thermal\nimaging and start drying fast.", secs=3),
])
render_reel("4_storm_ready_reel", [
    dict(bg="web_flooded_street.jpg", kicker="STORM SEASON", title="IS YOUR\nHOME\nREADY?", secs=3),
    dict(bg="p2.jpg", kicker="CHECK", title="CLEAR YOUR\nGUTTERS", body="Overflow finds its way inside.", secs=2.4),
    dict(bg="p6.jpg", kicker="CHECK", title="TEST YOUR\nSUMP PUMP", body="Before the rain, not during.", secs=2.4),
    dict(bg="p5.jpg", kicker="CHECK", title="FIND YOUR\nSHUTOFF", body="Every adult in the house\nshould know where it is.", secs=2.4),
    dict(bg="p1.jpg", kicker="CHECK", title="SAVE OUR\nNUMBER", body="346.688.9124\n24/7, no voicemail.", secs=3),
])
render_reel("6_web_freeze_or_flood_reel", [
    dict(bg="web_frozen_pipes.jpg", kicker="HOUSTON WINTER", title="HARD\nFREEZE?", body="Water in your pipes\nexpands as it freezes.", secs=3),
    dict(bg="web_frozen_outlet.jpg", kicker="THE DANGER", title="PIPES CAN\nBURST", body="Often when it thaws.\nKnow your shutoff.", secs=3),
    dict(bg="web_flooded_street.jpg", kicker="OR HEAVY RAIN?", title="WATER FINDS\nA WAY IN", tsize=96, body="Under doors, through roofs,\nup through slabs.", secs=3),
    dict(bg="p5.jpg", kicker="EITHER WAY", title="WE'RE\nREADY 24/7", body="Extraction. Drying. Documentation.\nWe bill your insurance directly.", secs=3.2),
])
render_reel("pipe_burst_reel", [
    dict(bg="p1.jpg", kicker="EVERY MINUTE COUNTS", title="PIPE\nBURST?", secs=3),
    dict(bg="p9.jpg", kicker="STEP 1", title="WE FIND IT", body="Thermal imaging finds hidden water.", secs=3),
    dict(bg="p2.jpg", kicker="STEP 2", title="WE DRY IT", body="IICRC-certified structural drying.", secs=3),
    dict(bg="p4.jpg", kicker="STEP 3", title="WE\nDOCUMENT IT", body="We bill your insurance directly.", secs=3),
], outdir=R)
print("done")
